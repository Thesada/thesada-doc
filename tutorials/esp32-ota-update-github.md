---
title: ESP32 OTA update from a GitHub release
parent: Tutorials
nav_order: 2
description: "ESP32 OTA update from a GitHub release URL with Arduino-ESP32: follow the redirect over TLS, check the SHA256 before the image is activated, and make rollback actually work."
---

# ESP32 OTA update from a GitHub release, with SHA256 check and rollback

You build a `firmware.bin`, attach it to a GitHub release, and want the ESP32 to pull it over HTTPS, refuse a damaged download, and fall back to the old firmware when the new one does not come up. This page covers the general mechanism on Arduino-ESP32 first, with one sketch that compiles, then how Thesada does the same thing.

The short version:

| Step | What does it | The trap |
|---|---|---|
| Find the file | a release asset URL | it answers with a redirect to another host |
| Trust the server | a root CA for every host in the chain | one pinned root is not enough |
| Trust the file | SHA256 over the bytes as they are written | compare before `Update.end()`, not after |
| Switch over | `Update.end()` sets the boot slot | needs two OTA slots and `otadata` |
| Fall back | bootloader rollback | Arduino-ESP32 confirms the new image before `setup()` |

## 1. The partition table

OTA needs a partition table with at least two OTA app slots, `ota_0` and `ota_1`, and an OTA data partition (`otadata`). The update is written to whichever slot is not selected for booting, and `otadata` records which slot boots next. A table with a single `factory` app and no OTA slots cannot do any of this.

A table that works on a 4 MB module:

```text
# Name,   Type, SubType, Offset,   Size
nvs,      data, nvs,     0x9000,   0x5000
otadata,  data, ota,     0xe000,   0x2000
app0,     app,  ota_0,   0x10000,  0x1E0000
app1,     app,  ota_1,   0x1F0000, 0x1E0000
spiffs,   data, spiffs,  0x3D0000, 0x30000
```

Your binary has to fit one slot, not the whole flash.

## 2. The release URL redirects

GitHub gives every uploaded release asset two stable URLs:

| URL | Points at |
|---|---|
| `https://github.com/OWNER/REPO/releases/download/TAG/firmware.bin` | the asset of one tag |
| `https://github.com/OWNER/REPO/releases/latest/download/firmware.bin` | the same file name on the latest release |

Neither serves the file. Both answer `302` with a `Location` header, and the bytes come from a separate asset host. Look at it yourself:

```bash
curl -sIL https://github.com/OWNER/REPO/releases/latest/download/firmware.bin | grep -iE '^(HTTP|location)'
```

Two things follow for the ESP32:

- `HTTPClient` does not follow redirects by default. Turn it on with `setFollowRedirects()`, or the request ends with status 302 and no body.
- The TLS client needs a root CA for `github.com` and one for the asset host. They are different hosts and their certificates can come from different CAs. Load the roots as one PEM string, one certificate after the other. Check which roots you need with `openssl s_client -connect HOST:443 -showcerts` for each host in the chain, and check again when an update starts failing with a certificate error.

`setInsecure()` makes the error go away and lets anyone on the path hand you a firmware image.

## 3. Check the SHA256 before the image is activated

`Update.write()` only puts bytes into the spare slot. Nothing changes for the next boot until `Update.end()` succeeds. So hash the stream while writing, compare at the end, and call `Update.abort()` on a mismatch. The running firmware stays the boot image.

Know what the hash proves. A SHA256 you publish next to the binary proves the download is complete and unchanged. It does not prove who built it: whoever can replace the binary on the server can replace the hash too. The TLS check in step 2 is what ties both to the server you meant. Signed images are a separate ESP-IDF feature and not covered here.

## 4. Rollback, and why it does nothing by default

With rollback support in the bootloader, a freshly installed image boots in state `ESP_OTA_IMG_PENDING_VERIFY`. The app then has to say it works:

| Call | Result |
|---|---|
| `esp_ota_mark_app_valid_cancel_rollback()` | image is confirmed and stays |
| `esp_ota_mark_app_invalid_rollback_and_reboot()` | image is marked invalid, the previous one boots |
| neither, then any reset | the bootloader marks the image aborted and boots the previous one |

The prebuilt Arduino-ESP32 bootloader has this enabled. The catch is in the core: `initArduino()` runs before your `setup()` and, when the image is pending, calls `esp_ota_mark_app_valid_cancel_rollback()` right there. A firmware that crashes in `setup()` is already confirmed by then and boot-loops forever.

The core has a hook for it. Define `verifyRollbackLater()` and return `true`, and the core leaves the image pending. From then on the confirm is your job:

- Confirm only after something that proves the firmware works, for example WiFi is up and your server answered.
- A firmware that hangs without resetting is never rolled back. Give the self-test a timeout and call `esp_ota_mark_app_invalid_rollback_and_reboot()` when it runs out.
- A power cut before the confirm also rolls back. Keep the self-test short.

Rollback only exists between OTA slots. A serial upload from the Arduino IDE or PlatformIO also rewrites `otadata`, so that image is never pending and there is nothing to roll back to.

## 5. A complete sketch

This compiles against Arduino-ESP32 3.3 for an ESP32-S3. It has not been run against a device for this page. Press `u` on the serial console to start the update.

```cpp
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <Update.h>
#include <esp_ota_ops.h>
#include <mbedtls/sha256.h>

const char* WIFI_SSID = "your-ssid";
const char* WIFI_PASS = "your-password";

// A release asset pinned to one tag, and the SHA256 of that exact file.
const char* FW_URL    = "https://github.com/OWNER/REPO/releases/download/1.2.0/firmware.bin";
const char* FW_SHA256 = "paste-the-64-hex-characters-here";

// Root CAs for every host in the redirect chain, PEM, one after the other.
const char* ROOT_CAS = R"PEM(
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
)PEM";

// Arduino-ESP32 confirms a new image before setup() unless this returns true.
extern "C" bool verifyRollbackLater() { return true; }

bool otaUpdate() {
  WiFiClientSecure tls;
  tls.setCACert(ROOT_CAS);
  HTTPClient http;
  http.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS);
  if (!http.begin(tls, FW_URL)) return false;
  if (http.GET() != HTTP_CODE_OK) { http.end(); return false; }

  // -1 without Content-Length, which includes a chunked body. The raw stream
  // would carry the chunk framing into the slot, so refuse it.
  int total = http.getSize();
  if (total <= 0) {
    Serial.println("ota: no Content-Length, refusing the download");
    http.end();
    return false;
  }
  WiFiClient* stream = http.getStreamPtr();  // nullptr once the server has hung up
  if (!stream) { http.end(); return false; }
  if (!Update.begin(total)) { http.end(); return false; }

  mbedtls_sha256_context sha;
  mbedtls_sha256_init(&sha);
  mbedtls_sha256_starts(&sha, 0);  // 0 = SHA-256

  uint8_t buf[1024];
  int got = 0;
  uint32_t lastData = millis();
  while (got < total && millis() - lastData < 10000) {
    int n = stream->available();
    if (n <= 0) {
      if (!http.connected()) break;
      delay(10);
      continue;
    }
    n = stream->readBytes(buf, min(n, (int)sizeof(buf)));
    if (Update.write(buf, n) != (size_t)n) break;
    mbedtls_sha256_update(&sha, buf, n);
    got += n;
    lastData = millis();
  }
  http.end();

  uint8_t digest[32];
  mbedtls_sha256_finish(&sha, digest);
  mbedtls_sha256_free(&sha);
  char hex[65];
  for (int i = 0; i < 32; i++) snprintf(hex + 2 * i, 3, "%02x", digest[i]);

  if (got != total || strcasecmp(hex, FW_SHA256) != 0) {
    Update.abort();  // short stream or wrong hash: the boot slot stays as it was
    return false;
  }
  return Update.end(true);  // makes the new slot the one to boot
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 30000) delay(250);
  bool healthy = WiFi.status() == WL_CONNECTED;  // your self-test goes here

  esp_ota_img_states_t state;
  if (esp_ota_get_state_partition(esp_ota_get_running_partition(), &state) == ESP_OK &&
      state == ESP_OTA_IMG_PENDING_VERIFY) {
    if (healthy) esp_ota_mark_app_valid_cancel_rollback();
    else esp_ota_mark_app_invalid_rollback_and_reboot();
  }
}

void loop() {
  if (Serial.read() == 'u' && otaUpdate()) ESP.restart();
}
```

The sketch only accepts a response with a `Content-Length`. `getStreamPtr()` hands over the raw connection, so a chunked body would put the chunk sizes between the firmware bytes and the hash would fail. GitHub release assets come with a length, so this costs nothing there. The stream pointer is checked before `Update.begin()`, so a server that hangs up after the headers ends the update before anything is written. A stream that stops early leaves `got` short of `total`, and `Update.abort()` drops the partial image.

Get the hash on the build machine with `sha256sum firmware.bin` (`shasum -a 256` on macOS).

A hard-coded URL and hash only update once. The usual next step is a small JSON manifest at a fixed URL that names the version, the binary URL and the hash, so the device can ask "is there something newer" on a timer. That is what the next section does.

## Sources

| Topic | Source |
|---|---|
| OTA slots, `otadata`, app states, rollback | [ESP-IDF: Over The Air Updates](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/ota.html) |
| `verifyRollbackLater()`, the confirm in `initArduino()` | [arduino-esp32: cores/esp32/esp32-hal-misc.c](https://github.com/espressif/arduino-esp32/blob/master/cores/esp32/esp32-hal-misc.c) |
| Rollback enabled in the prebuilt bootloader | [esp32-arduino-lib-builder: configs/defconfig.common](https://github.com/espressif/esp32-arduino-lib-builder/blob/master/configs/defconfig.common) |
| `Update`, `HTTPClient` redirect modes | [arduino-esp32: libraries](https://github.com/espressif/arduino-esp32/tree/master/libraries) |
| Release asset URLs | [GitHub Docs: Linking to releases](https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases) |
