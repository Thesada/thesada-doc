---
title: CLI Reference
parent: Firmware
nav_order: 3
description: "Complete reference for every thesada-fw shell command, available across serial, WebSocket, and MQTT transports."
---

# CLI Reference

Every shell command registered by the firmware. The same handler runs on every transport, so the syntax below works on serial, the `/ws/serial` WebSocket terminal, and the MQTT CLI bridge alike.

## How to invoke a command

**Serial** (115200 baud, USB or UART):

```text
> sensors all
[temp.boiler] 21.4 C
[battery.percent] 86 %
[wifi.rssi] -54 dBm
```

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-mod-httpserver/src/HttpServer.cpp match="Clients pass it as /ws/serial\?token=<hex>" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/ws_grant_policy.h match="WS_GRANT_TTL_MS = 30000UL;" -->
**WebSocket** at `ws://<device-ip>/ws/serial?token=<token>`. Same line-based protocol. Get the token first from `GET /api/ws/token` with Basic or Bearer auth, then connect from the same IP within 30 s. The token works once, and an upgrade without a valid one answers `401`. See [Config & Web UI]({{ site.baseurl }}/firmware/architecture/config-web.html).

**MQTT** via the device's `cli/` bridge. Publish the command to `<topic_prefix>/cli/<command>`. Payload is the argument string (empty for argless commands). The response lands on `<topic_prefix>/cli_response` as a JSON object.

```bash
# argless command
mosquitto_pub -t 'thesada/owb/cli/chip.info' -m ''

# command with arguments
mosquitto_pub -t 'thesada/owb/cli/ota.check' -m '--force'

# subscribe to the response before publishing
mosquitto_sub -t 'thesada/owb/cli_response' -v
```

Response shape:

```json
{
  "cmd": "chip.info",
  "ok": true,
  "output": [
    "ESP32-S3 rev 0  cores=2  flash=8 MB",
    "PSRAM: 8 MB octal SPI"
  ]
}
```

`ok` is `false` on `cli_response` and in the `/api/cmd` reply when the line is refused, the command is unknown, or the handler failed: `config.set`, `config.del`, `config.save`, `secret.set` and `lua.exec` report a failed write or run this way. Other commands report their own errors in `output` with `ok: true`. A reply paged over several messages carries `ok: false` on the last page (`more: false`) only.

| Shell limit | Value |
|---|---|
| Line | 1023 bytes, 16 words. Past either, the line is refused and nothing runs |
| Nesting | 2 levels: the outer command plus one console line typed while it blocks (OTA, `net.http`, cellular waits). A third is refused with `Shell busy (nested command) - not run` |

`config.set` and `secret.set` (from the second argument), `fs.write` and `fs.append` (from the second argument), and `cell.at`, `lora.send` and `lua.exec` (from the first argument) take their value as the rest of the line. Inner spaces and tabs are kept, trailing ones cut. A value that must end in whitespace is quoted. `config.set` and `secret.set` strip one pair of quotes, the other commands keep them (`fs.write` writes them to the file). File content that must end in whitespace goes through the [chunked write]({{ site.baseurl }}/firmware/chunked-io/) instead.

Over MQTT the command surface depends on how the broker session authenticated. An mTLS session reaches every command on this page. A session on the shared password credential reaches only what pairing and recovery need:

| Session auth | Command surface |
|---|---|
| Client certificate | every command below |
| Password | `cert.set`, `cert.apply`, `cert.info`, `secret.set` (provisioning fields only), `restart`, `version`, `chip.info`, `heap`, and `config.set mqtt.port <1-65535>` |
| Password, stored cert broken | also `cert.clear` |

Anything else on a password session answers `ok: false` with `Denied: not permitted on this connection`. `config.set mqtt.port` is also value-checked on both session types: a value that is not a bare decimal port in 1-65535 is refused rather than stored, because `config.set` writes what it is handed and a junk port strands the device at its next reload. Serial and the WebSocket terminal are not gated.

A command line longer than the MQTT 256-char buffer should be sent over the WebSocket terminal instead. The chunked file I/O commands (`fs.cat` with offset, `fs.write`) have their own MQTT contract so the wire payload stays small. See [Chunked I/O](#chunked-file-io) below.

### Request correlation

Multiple in-flight CLI commands share the single `cli_response` topic. To match a response to the request that issued it, wrap the published payload in a JSON envelope with a caller-supplied `req_id`:

```json
{"req_id": "abc-123", "args": "/sd/log042.csv 0 256"}
```

The firmware unwraps `args` and dispatches the command with that as the raw payload, then echoes `req_id` back on every response message:

```json
{
  "cmd": "fs.cat",
  "req_id": "abc-123",
  "ok": true,
  "total": 22,
  "offset": 0,
  "length": 22,
  "done": true,
  "data": "timestamp,sensor,data\n"
}
```

Envelope rules:

- `req_id` may be a string or a number.
- `args` may be omitted, an empty string, or a string. With no `args` (or `args=""`), the command runs as if invoked argless.
- Any other top-level field is ignored.
- A payload that is not JSON, or JSON without `req_id`/`args`, is treated as the literal command argument. Plain-payload clients keep working unchanged.

Binary protocols (`fs.write`, `fs.append`, `cert.set`) read the raw payload directly and do not accept the JSON envelope. Use them without wrapping. Correlation in those cases relies on per-device serialization at the client.

## Command groups

- [Core](#core) - help, version, restart, heap, uptime, sensors, selftest, sleep, console.mode
- [Filesystem](#filesystem) - fs.ls, fs.cat, fs.rm, fs.write, fs.append, fs.mv, fs.df, fs.format
- [Config](#config) - config.get, config.set, config.del, config.save, config.reload, config.dump
- [Secrets](#secrets) - secret.set, secret.info, secret.clear
- [Network](#network) - net.ip, net.ping, net.ntp, net.mqtt, net.http
- [OTA](#ota) - ota.check, ota.status
- [Certificates](#certificates) - cert.set, cert.info, cert.apply, cert.clear
- [Cellular](#cellular) - cell.at, cell.reset
- [Boot and system](#boot-and-system) - boot.info, partitions, chip.info, identity.info, identity.reset, sdkconfig
- [Modules](#modules) - module.list, module.status
- [Temperature](#temperature) - temp.discover
- [LoRa](#lora) - lora.send, lora.status, lora.listen, lora.rssi
- [Telegram](#telegram) - telegram.test, telegram.last
- [Lua](#lua) - lua.exec, lua.load, lua.reload

## Core

### help

Show all registered commands with one-line help text. The output is the same data this reference is generated from.

### version

Print the firmware version, build timestamp, and the SHA of the bundled CA cert. Useful for confirming an OTA actually rolled forward.

### restart

Reboot the device. No confirmation - issued from MQTT, the response publishes before the actual restart so the operator sees a clean acknowledgement.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="out\(\"Restarting...\"\);\n.*\n  MQTTClient::scheduleReboot\(\"restart\"\);" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/MQTTClient.cpp match="mqtt.deferred_reboot reason=%s\", s_reboot.reason\);\n  delay\(100\);\n  OTAUpdate::plannedRestart\(\);" -->
On a confirmed image this restart does not count toward the OTA crash streak, and the next boot logs `ota.crash_streak_held reason=planned_restart`. On a pending image it counts. See [Rollback and the crash streak]({{ site.baseurl }}/firmware/architecture/connectivity.html#rollback-and-the-crash-streak).

### heap

Print free heap, minimum free since boot, largest free contiguous block, and free PSRAM (where present). Reads the same numbers the periodic 5-minute heap telemetry publishes.

It also prints the internal pool on its own (`Main: free ... largest ...`), where TLS allocates (`TLS alloc: psram` or `internal`) and how many heap allocations failed since boot, with the caps and size of the last one. `heap --fail-test` asks for 64 MB, which always fails, to show the counter works.

```
Main: free 112168 B  largest 65524 B
TLS alloc: psram  failed allocs: 0 (last caps 0x0 size 0 B)
```

### uptime

Seconds since boot, plus a human-readable form (`6d 3h 12m`).

### sensors

Lists every sensor registered through `SensorRegistry`. Each entry has a name, a one-line description, and an enabled flag.

```text
sensors            # list
sensors <name>     # read one sensor
sensors all        # read every enabled sensor
```

Each module that exposes a sensor calls `SensorRegistry::add()` in its `begin()`, so the list reflects the modules compiled into the running firmware.

### selftest

Runs each module's `selftest` hook in registration order. Modules report their internal state (probe success, last sensor read, communication health). Used by post-flash bring-up.

### sleep

Inspect the SleepManager state: configured deep-sleep schedule, boot count since last hard reset, wake reason of the most recent boot. Read-only. Sleep behavior is configured via `config.set sleep.*`.

### console.mode

Get or set the serial console mode. Resets to `normal` on reboot.

```text
console.mode             # report the current mode
console.mode normal      # logs mirror to the serial console (default)
console.mode command     # logs suppressed from serial; framed command output
```

In `command` mode the firmware stops mirroring async log lines to the serial console (the ring buffer and the WebSocket terminal still receive every line) and terminates each command response with a frame marker carrying a sequence number. A program driving the serial console - the bench test harness, for example - then reads clean, self-delimiting command output instead of racing interleaved log lines. The mode only affects the serial console. The MQTT and WebSocket command transports are unchanged.

## Filesystem

Filesystem commands resolve the backing filesystem from a path prefix. The default backing is LittleFS. The SD module registers `/sd` at boot so paths starting with `/sd/` (or the bare prefix `/sd`) route to the SD card.

```text
fs.ls /             # LittleFS root
fs.ls /sd           # SD card root
fs.cat /config.json
fs.cat /sd/log042.csv
```

Path validation runs before resolution. Any path containing `..` or `//` is rejected on every transport, so `/sd/../config.json` is refused before the prefix is even considered. The same policy is enforced for the MQTT binary handlers (`fs.write`, `fs.cat` chunked).

### fs.ls

List a directory.

```text
fs.ls                # list /
fs.ls /scripts       # list a subdirectory
fs.ls /sd            # SD card root
```

### fs.cat

Print a text file. Two modes:

- **Line-by-line** (serial / WebSocket): `fs.cat <path>` prints the whole file, one line per output frame.
- **Chunked** (MQTT only): `fs.cat <path> <offset> <length>` returns a JSON envelope with `offset`, `length`, `total`, `done`, and `data` fields. Use this from any client that needs to read a file larger than the MQTT response buffer. Loop until `done=true`. Works against both `/` (LittleFS) and `/sd/` (SD card) paths.

### fs.rm

Remove a file. No globs, no recursion. `fs.rm <path>`.

### fs.write

Truncate-and-write a file with content from the command payload.

- **Serial / WebSocket**: `fs.write <path> <content>` (content is the rest of the line with inner whitespace kept, single-line only).
- **MQTT**: payload format is `<path>\n<content>`. The first newline separates path from body. Multi-line content is preserved.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/MQTTClient.cpp match="Write failed: %u of %u bytes landed in %s \(filesystem full\?\)" -->
The reply counts the bytes read back from the file after close, not the bytes handed to it. `fs.write` replaces the file, so it counts from zero, and `fs.append` counts from the size before the append. It is a size check, not a content check: bytes that land changed but at full length still read as a success. When the file is short of the full payload (a full filesystem), the reply is `Write failed: <landed> of <sent> bytes landed in <path> (filesystem full?)` and, over MQTT, `ok: false` with a `bytes` field holding what landed.

### fs.append

Same shape as `fs.write` but appends instead of truncating. The same read-back rule applies.

### fs.mv

Rename or move a file. `fs.mv <src> <dst>`. Both paths must resolve to the same filesystem. A move between LittleFS and `/sd` is refused with `Cannot move between filesystems`.

### fs.df

Print used / total bytes and the free share for LittleFS and, when a card is mounted, for `/sd` on its own line.

### fs.format

Reformats the LittleFS partition. Confirmation gate: requires `--yes` argument. `fs.format` alone prints a warning and exits without doing anything. `fs.format --yes` actually wipes.

## Config

`config.json` lives on LittleFS. The Config module loads it at boot, exposes a JSON API to readers, and reloads from flash on `config.reload`.

### config.get

Read one key with dot-notation path. `config.get mqtt.broker` prints the value as JSON.

### config.set

Write one key, save to flash, reload in-place.

```text
config.set mqtt.broker "mqtt.example.com"
config.set sleep.sleep_s 900
config.set telegram.enabled false
```

The value is parsed as JSON: bare strings need to be quoted, booleans and numbers do not. The save + reload happens atomically. A write that fails to parse leaves the live config untouched.

`config.set` both creates and updates: a missing intermediate object is materialised on the fly, so `config.set newsection.nested.key "v"` works without seeding the parents first.

Numeric path segments target array indices, never object keys. If the parent is missing, `config.set` refuses with an instruction to initialise it as an array first:

```text
config.set wifi.networks []
config.set wifi.networks.0 '{"ssid":"home","password":"..."}'
```

The previous walker silently created an object keyed `"0"` when the parent did not exist, producing config that read back as `wifi.networks: {"0": ...}` instead of an array.

### config.del

```text
config.del lora.mode
config.del test
```

Delete a config key, persisted immediately. A dotted key removes that
member. An array slot is set to `null` instead of removed so sibling
indices stay stable. A bare section name deletes the whole top-level
section. Main use is residue cleanup: a key whose type changed between
releases (bool to object, say) blocks `config.set` on its subkeys until
the stale node is deleted, after which `config.set` recreates it with the
new shape.

### config.save

Save the in-memory config to flash without changing it. Used after a sequence of `config.set` calls if you batched edits or after a programmatic mutation from Lua.

### config.reload

Re-read `config.json` from flash and replace the in-memory copy. Use after editing the file directly via `fs.write` if you skipped the `config.set` path.

### config.dump

Print the entire config as pretty-formatted JSON. Useful for a one-shot snapshot from MQTT. Values provisioned into NVS via `secret.set` are not part of `config.json`, so they never appear here - but a credential still sitting in `config.json` prints as-is. Move it to NVS and clear the config field if that matters for your transport.

## Secrets

Device credentials can live in NVS instead of `config.json`. The store is write-only: no command prints a stored value back. Resolution order at every use site is NVS first, then the matching `config.json` field, then empty - so a plain-config setup keeps working unchanged, and a provisioned secret wins over whatever the config file says.

Supported fields:

| Field | Fallback config key |
|---|---|
| `mqtt.password` | `mqtt.password` |
| `telegram.bot_token` | `telegram.bot_token` |
| `web.password` | `web.password` |
| `wifi.ap_password` | `wifi.ap_password` |
| `wifi.password:<ssid>` | `wifi.networks[n].password` for that SSID |

WiFi station passwords are stored per network, keyed by SSID - provision one entry per SSID the device should join.

`wifi.ap_password` is load-bearing rather than optional: the fallback AP refuses to start without it. It is normally seeded at flash time by `scripts/flash-provision.sh`, which drives `secret.set` over the serial shell - see [Provisioning]({{ site.baseurl }}/firmware/provisioning.html#seed-the-fallback-ap-passphrase-at-flash-time).

### secret.set

```text
secret.set mqtt.password s3cret-value
secret.set wifi.password:HomeNet "pass with spaces"
```

Stores the value in NVS and reports `secret stored in NVS`. Values with spaces can be double-quoted. The quotes are stripped. Takes effect on the next use of the credential (next MQTT reconnect, next WiFi join) - no restart needed for MQTT since credentials are resolved per connect attempt. Unknown field names are rejected.

Use a serial console or the web app's device secrets page for this command - the web app's raw MQTT console cannot send it (the shell needs a newline-terminated payload the console does not produce). Publishing to `cli/secret.set` with a raw MQTT client works if the payload ends in a newline.

### secret.info

```text
secret.info
mqtt.password          nvs
telegram.bot_token     config/none
web.password           nvs
wifi.ap_password       config/none
wifi.password:HomeNet  nvs
```

Presence report only - shows which fields are NVS-backed and which fall back to `config.json` (or nothing). Never prints a value. The WiFi list covers every network currently in `wifi.networks`.

### secret.clear

```text
secret.clear mqtt.password
```

Erases the NVS entry. The field falls back to its `config.json` value, or empty if the config has none.

## Network

The `net.*` commands route by active transport. With WiFi up they use the WiFi stack. With WiFi down and cellular up they fall back to the modem so they keep working on the cellular leg.

### net.ip

Print every active transport. The WiFi block shows SSID, IP, gateway, DNS, RSSI, and MAC. When cellular is connected a separate block shows operator, modem IP, signal quality, and IMEI. Both blocks appear when both transports are up - no claim is made about which one the OS routes through.

### net.scan

List every visible 2.4 GHz AP: SSID, RSSI, channel, and auth mode. The
diagnostic for "the device says not-in-range but the network should be
there" - a 5 GHz-only, hidden, or renamed SSID never appears in this list,
which is the answer. Blocks the shell for the scan duration (about 3 s).

### net.ping

Resolve a hostname and report its IP. Pure DNS check. Does not actually ICMP-ping (LittleFS firmware does not ship a raw socket layer). With WiFi up the resolve goes through the WiFi DNS stack. With WiFi down it uses the cellular modem DNS instead. The output notes which transport carried the resolve.

```text
net.ping mqtt.example.com
```

### net.ntp

Without arguments, prints NTP server pool, last sync time, and clock skew at last sync.

```text
net.ntp                                 # status
net.ntp set 1730000000                  # set clock from epoch (test override)
net.ntp set 2026-04-30T20:00:00Z        # set clock from ISO 8601
net.ntp sync                            # force a sync now
```

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cell_ntp_policy.h match="CELL_NTP_FIRST_MS = 30000UL;\nstatic const uint32_t CELL_NTP_RETRY_MS = 60000UL;\nstatic const uint32_t CELL_NTP_MAX_MS   = 1800000UL;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cell_ntp_policy.h match="const char\* src\[3\] = \{server, server2, CELL_NTP_DEFAULT\};" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cell_ntp_policy.h match="CELL_NTP_PER_TRY = 2;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cell_ntp_policy.h match="zero IPv4 literal, or an mDNS .local name" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cell_ntp_policy.h match="CELL_NTP_WAIT_MAX_MS = 15000UL;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-mod-cellular/src/CellularModule.cpp match="if \(!WiFiManager::ntpSynced\(\) && cellNtpDue\(now, _ntpAt\)\) syncClock\(\);" -->
Manual sets are intended for bench setup before the network is up. The regular NTP pull overwrites them once the device gets connectivity. Over WiFi the background SNTP client syncs on its own. Over cellular the firmware asks the modem 30 s after the bearer comes up, then retries at 60 s, doubling to at most 30 min, until the clock has synced this boot. Each try asks up to two servers, the first usable and distinct ones of `ntp.server`, `ntp.server2` and `pool.ntp.org`. A host a carrier cannot reach is skipped: a private, loopback or link-local IPv4 literal, or a `.local` name. `net.ntp sync` asks the modem right away over the same servers. The modem wait is `ntp.cell_timeout_s` (default 60), capped at 15 s for the scheduled sync.

### net.mqtt

Print the live MQTT state: broker, port, connection state, the transport currently carrying the session (WiFi or cellular), last publish timestamp, queue depth, and every active subscription (topic + ring-buffer latest received).

### net.http

HTTPS GET against a URL, routed by active transport: WiFi up uses `HTTPClient` over `WiFiClientSecure` with the CA loaded from `/ca.crt`. WiFi down with cellular up runs the same TLS on the ESP32 over a plain modem TCP socket. Prints the status code, body length, and the first 1 KB of the body as a preview.

```text
net.http https://ota.example.com/latest/firmware.json
net.http --insecure http://192.0.2.10/healthz   # plain HTTP / skip cert check
```

HTTPS only by default - plain HTTP is refused unless `--insecure` is passed. With `/ca.crt` on flash the WiFi fetch verifies against that file even with `--insecure`, so a host whose root is not in it fails the handshake. The cellular path is HTTPS only. This replaces the need to walk an OTA manifest fetch by hand to test an HTTPS endpoint, and is the single HTTPS-GET command - there is no separate cellular variant, `net.http` auto-routes. The WiFi fetch runs on a dedicated task - the TLS handshake needs more stack than the shell's main-loop call path has.

## OTA

### ota.check

Triggers an OTA check against the configured manifest URL.

```text
ota.check                       # standard check, only updates if version differs
ota.check --force               # force re-flash even if version matches
ota.check https://...firmware.json   # one-shot check against a different URL
ota.check --force https://...firmware.json
```

The actual download + flash + reboot sequence runs from the OTA module's loop on the main task, so this command returns immediately ("download started"). Watch `boot.info` after the device comes back to confirm.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="ota.force_reflash version=fled" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="ota.install_recorded version=%s" -->
A plain check refuses the release a crash-loop slot switch fled, or a build it installed that never confirmed, with `status/ota` reason `fled-release`, for as long as the [fled-release skip]({{ site.baseurl }}/firmware/architecture/connectivity.html#the-fled-release-skip) runs. `--force` installs it and logs `ota.force_reflash version=fled`.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="publishOtaRefusal\(\"insecure-url\"\)" -->
Use `https://` for the manifest URL, configured or given, and for the binary `url` in the manifest. An `http://` one is refused with `status/ota` reason `insecure-url` unless `ota.allow_insecure` is set, `--force` or not. See [URL scheme]({{ site.baseurl }}/firmware/architecture/connectivity.html#ota-update-otaupdate).

### ota.status

Prints partition layout (running slot vs target slot), rollback state, last OTA result, and the SHA of the running image.

## Certificates

Per-device mTLS client certificate stored in NVS, separate from `config.json` so a factory reset of config does not wipe the cert. PEM-encoded. ECDSA P-256 keys + certs fit comfortably in the 4000-byte NVS blob limit.

### cert.set

MQTT only, binary protocol: no JSON envelope, no `req_id`. The payload is the type, a newline, then the PEM:

```text
<type>\n<PEM>      type: client_cert | client_key
```

<!-- claim: repo=thesada-fw file=lib/thesada-core/src/MQTTClient.cpp match="type: client_cert\|client_key" -->
Push the two halves as two publishes. Each is stored in NVS on its own and answered with `Client cert stored in NVS` or `Client key stored in NVS`. A payload without the newline, a type longer than 31 bytes, or a PEM of 4000 bytes or more is refused with the reason in `output`. `cert.set` does not check that the two halves belong together. `cert.apply` checks the pair, and so does the next session that loads them, so a key that is not the private half of the cert never reaches the TLS stack. `cert.info` shows which half is still missing. Nothing reconnects until `cert.apply`.

### cert.info

Show stored cert metadata: CN, serial number (hex), notBefore, notAfter, issuer CN, and live status (inactive / active / about to expire).

### cert.apply

When both halves are stored and the key is the private half of the cert, schedules a reboot ~3 s out so the reply can publish. Post-reboot, the firmware connects with mTLS and uses the cert CN as the MQTT username.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="Stored cert \+ key do not validate as a pair - not applied" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="Low heap - stored pair not checked, retry cert.apply" -->
A missing half or a pair that does not validate replies `ok:false` (`No cert + key in NVS ...` / `Stored cert + key do not validate as a pair - not applied`) and does not reboot. A refused pair counts as a broken stored cert, so `cert.clear` then runs on the same password session. When the heap cannot hold the check, the reply is `Low heap - stored pair not checked, retry cert.apply`, nothing reboots and the stored cert's broken state does not change.

### cert.clear

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="rebooting in 3s" deployed=26.09.3 why="reboot after a cert was stored; the gate holds until the fleet OTA offers it" -->
Erase the stored cert and key from NVS. When a cert was stored, the unit reboots about 3 seconds later so the reply can publish first, and the next boot starts enrollment if it is configured. With no cert stored, nothing is cleared and there is no reboot.

## Cellular

Available only when the firmware was built with the cellular module enabled (`-DENABLE_CELLULAR`). The cell module talks AT to a SIM7080G modem over UART. The modem only carries TCP: MQTT and HTTPS run their TLS on the ESP32, the same stack as on WiFi. Commands here are operator-facing diagnostics, not the runtime publish path.

### cell.at

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-mod-cellular/src/CellularModule.cpp match="usage: cell.at <command-without-AT-prefix>" -->
Send a raw AT command to the modem and capture the response lines. Leave out the `AT` prefix, the command adds it.

```text
cell.at +CSQ          # signal quality
cell.at +COPS?        # current operator
cell.at +CGNSPWR=1    # enable GNSS power
```

Each invocation holds the modem AT bus mutex for up to 5 s (180 s for `+COPS=?`), so it briefly blocks runtime telemetry. A reply that arrives after the timeout shows up in the next command's output.

### cell.reset

Hardware-reset the modem: DC3 and BLDO2 off for 1 s, back on, PWRKEY pulse, then wait for AT. Bring-up re-runs on the next loop. Use after a failed PDP activation or when the modem stops answering AT.

### Checking TLS over cellular

There is no cellular-only TLS probe: the modem does no TLS. To check what a host presents over the modem link, run [net.http](#nethttp) with WiFi down. A refused certificate logs `tls.handshake_failed` with the mbedTLS error and the verify cause, for example `verify=0x00000004` for a name the certificate does not cover. The MQTT session logs the same line when its broker is refused.

There is no `cell.http` command - HTTPS GET over the modem is reached through [net.http](#nethttp), which auto-routes WiFi vs cellular. `Cellular::httpsGet` backs it and the OTA cellular fallback.

## Boot and system

### boot.info

Last reset reason (raw + decoded), boot count, time since last hard reset, wake reason if the previous reset came out of sleep.

Every cold boot also writes a one-line summary near the top of `setup()`, before WiFi / OTA / MQTT come up:

```
[INF][Boot] reset=sw (3) rtc_core0=12 rtc_core1=12 brownout_total=0
```

Fields:

- `reset=<name> (<n>)` - `esp_reset_reason()` mapped to a short string (`power_on`, `external_pin`, `sw`, `panic`, `int_wdt`, `task_wdt`, `wdt`, `deep_sleep_wake`, `brownout`, `sdio`, `unknown`) plus its numeric value.
- `rtc_core0` / `rtc_core1` - the legacy ROM-level `rtc_get_reset_reason()` per CPU core. Survives some fault paths the unified API folds into `ESP_RST_PANIC`. Useful for distinguishing TWDT vs panic vs RTCWDT post-mortem.
- `brownout_total` - monotonic counter persisted in NVS (`boot` namespace, `brownout_n` key). Only increments when `reset_reason == ESP_RST_BROWNOUT`. Never resets - rolling baseline for field units.

### partitions

Full partition table dump - same data the bootloader sees. Useful for confirming the OTA layout matches what the firmware expects.

### chip.info

Chip family + revision, core count, flash size, PSRAM presence and size, security e-fuses set. Also prints the device id, the identity public key, and whether the device holds a client certificate, so one command tells a factory-fresh unit from a provisioned one.

### identity.info

The device's own identity, minted on first boot and stored in the `thesada-ident` NVS namespace.

```text
identity.info
device_id: thesada-0123456789ab
pubkey: 3d40f1...c7
node_name: thesada-0123456789ab
factory-provisioned: false
ap_password: set
ap_ssid: thesada-0123456789ab-setup
```

- `device_id` - `thesada-` plus 12 lowercase hex digits of the factory MAC. Stable across reboots and config resets.
- `pubkey` - the Ed25519 public key as lowercase hex. The private half is never printed by any command.
- `node_name` - the name used for the MQTT clientId: `device.name` from `config.json` when set, otherwise `device_id`. Home Assistant discovery does not read it. That is keyed on `device_id` alone.
- `factory-provisioned` - `true` once the device holds an mTLS client certificate.
- `ap_password` - the fallback AP passphrase state, one of `set`, `default`, `too-short`, `absent`. Never the value. Anything but `set` means the AP refuses to start.
- `ap_ssid` - the SSID the fallback AP would broadcast.

Both `device_id` and `pubkey` read `(none)` on a device with no identity in NVS. On a rescue build the command still reports what NVS holds and adds `minting: off (rescue build, read-only)` - rescue images drop the keypair generator to save flash, but they read the stored identity so they keep the same node name on the recovery path.

### identity.reset

```text
identity.reset --yes
identity erased - rebooting to regenerate
```

Wipes the keypair and the device id from NVS, then reboots so the next boot mints a fresh pair. The `--yes` argument is required. Without it the command prints its usage line and does nothing.

Destructive: the new public key is a new identity, so anything that trusted the old one has to be re-paired. A rescue build refuses the command outright (`identity: this build cannot mint - reset would leave no identity`), because erasing on an image that cannot mint would leave the unit with no identity at all.

### sdkconfig

A curated subset of the IDF `CONFIG_*` keys that affect boot behavior, OTA, mbedtls record size, and partition layout. Not the full sdkconfig - just what is operationally relevant.

## Modules

### module.list

List every module compiled into the firmware, with an enabled flag (`[x]` enabled, `[ ]` compiled but disabled at runtime). Disabled modules cost no flash beyond the symbol table. The `#ifdef ENABLE_*` guards in each module compile to empty translation units when their flag is off.

### module.status

Each module reports a one-line health string. Format is module-specific. Common entries cover last successful operation, error counter, and any retry / cooldown state.

## Temperature

### temp.discover

Re-scan the 1-Wire bus(es) for DS18B20 probes without a reboot. Until this lands, the bus is only walked once in `begin()`, so a probe attached after boot stays invisible until a restart. `temp.discover` re-walks every bus configured in `temperature.buses` (or the single `temperature.pin`), adds any new probe to the live list, persists it to `config.json` with an auto-assigned name, and refreshes `/api/state`.

```text
temp.discover            # add newly attached probes
temp.discover --prune    # also drop probes that no longer respond
```

`--prune` removes any probe that fails to answer on its bus from both the live list and `config.json`, and clears it from `/api/state`. Use it after physically removing a probe to clear a lingering `disconnected` entry. A probe moved between buses is re-tagged to its new bus on the next `temp.discover`.

## LoRa

SX1262 radio (poll-mode, DIO1 not wired). Configured under `lora` (`freq_mhz`, `bw_khz`, `sf`, `cr`, `tx_power_dbm`, `sync_word`). Received packets publish to `<prefix>/lora/rx` and the `lora` EventBus event.

### lora.send

Transmit a text packet, blocking until TX_DONE (or a 4 s timeout). `lora.send <text>`. Resumes RX afterward if the radio was listening.

### lora.status

Print the radio config and last-RX stats: `freq`, `sf`, `bw`, `power`, whether it is listening, the RX count, and the last packet's RSSI/SNR.

### lora.listen

Toggle continuous receive. `lora.listen on` arms RX. `lora.listen off` drops to standby. With no argument it reports the current state.

### lora.rssi

Instantaneous RSSI in dBm - the band noise floor / activity. Useful on the bench to confirm the RX path is live without a second peer.

## Telegram

From 26.12.4, on builds with the Telegram module.

### telegram.test

Runs one `getMe` to the Telegram API on the same TLS client and path a send uses. Sends no message. Like a send, it closes the MQTT session first when no free internal block of 40 KB is left, unless `tls.psram` is on and PSRAM has a free block of 40 KB, so read the result after the reconnect. `--no-yield` keeps the MQTT session up, to see whether the handshake fits beside it.

```text
telegram.test
telegram.test --no-yield
```

Replies `queued id=<n> yield=<0|1>`. Refused on a password-only MQTT session.

### telegram.last

Prints the result of the last `telegram.test`: `http`, `tls_err` (`-1` TCP connect failed or the handshake ran past 8 s, `-32512` handshake out of memory), the largest internal heap block and free heap before, the lowest free heap during the handshake, PSRAM free and the loop stack high-water mark.

| `http` | Meaning |
|---|---|
| `200` | the Telegram API answered, the token is good |
| `401`, `404` | the API answered, the token is wrong |
| `-1` | connect or handshake failed, read `tls_err` |
| `-2` | no status line in time |
| `-3` | the reply was not HTTP |
| `-4` | no bot token |
| `-5` | WiFi down |
| `-6` | DNS failed |

## Lua

### lua.exec

Execute a string of Lua against the live runtime. Multi-line bodies arrive as a single argument. Quote them or use the MQTT path which preserves newlines.

```text
lua.exec print(2 + 2)
lua.exec for i=1,5 do print(i) end
```

### lua.load

Run a Lua file from LittleFS. `lua.load /scripts/test.lua`.

### lua.reload

Re-runs `/scripts/main.lua` then `/scripts/rules.lua`, in that order, after re-creating the Lua state. Any other file needs an explicit `lua.load`. Used after `fs.write` or a config update. No reboot needed.

## Chunked file I/O

Two commands accept large payloads via a chunked MQTT contract so the wire stays under the broker's per-message limit:

- **`fs.cat <path> <offset> <length>`** for reads.
- **`fs.write <path>\n<content>`** and **`fs.append <path>\n<content>`** for writes.

Read example, pulling an 80 KB file in 4 KB chunks:

```bash
prefix=thesada/owb
offset=0
while :; do
  req=$(uuidgen)
  mosquitto_sub -C 1 -W 10 -t "$prefix/cli_response" > resp.json &
  sleep 0.2
  mosquitto_pub -t "$prefix/cli/fs.cat" \
    -m "{\"req_id\":\"$req\",\"args\":\"/scripts/main.lua $offset 4096\"}"
  wait
  # resp.json: check req_id == $req, append data, advance offset by length, stop when done==true
done
```

`mosquitto_pub` returns nothing. The response arrives on `<prefix>/cli_response`, so the subscriber has to be listening before the publish. The `req_id` is what tells this response apart from any other in flight, see [Request correlation](#request-correlation).

The response envelope:

```json
{
  "cmd": "fs.cat",
  "ok": true,
  "total": 81920,
  "offset": 4096,
  "length": 4096,
  "done": false,
  "data": "..."
}
```

Writes are pushed in a single payload (no chunking on the write path). The MQTT broker's max message size sets the upper bound. For larger writes use the WebSocket terminal which has no per-line cap beyond the underlying frame size.

## Adding new commands

Modules register their own commands in `begin()`:

```cpp
Shell::registerCommand("name", "one-line help text",
  [](int argc, char** argv, ShellOutput out) {
    out("response line");
    out("another line");
  });
```

There is no central registry to edit - the module owns its command surface. Register before any caller tries to invoke (boot priority is set in the module's `MODULE_REGISTER(..., PRIORITY_*)` macro).
