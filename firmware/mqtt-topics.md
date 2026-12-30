---
title: MQTT Topics
parent: Firmware
nav_order: 4
description: "Every MQTT topic the firmware publishes or subscribes to, payload shapes, retained vs live, QoS, and Home Assistant discovery layout."
---

# MQTT Topics

Reference for every topic a thesada-fw device touches. Use this when wiring up dashboards, building integrations, or auditing what the device sends.

## Topic prefix

Each device has a configured **topic prefix** that anchors every topic it owns. The prefix lives at `mqtt.topic_prefix` in `config.json`. Default is `thesada/node`.

Two shapes are common in deployments:

| Shape | Example prefix | When to use |
|---|---|---|
| 3-tier legacy | `thesada/owb` | Single-tenant deployments. Older firmware defaults. |
| 4-tier | `thesada/<tenant>/<device>` | Multi-tenant deployments. Tenant slug is the second segment, device name third. |

The firmware does not care which shape you pick - the prefix is opaque to it. The wider Thesada platform parses 4-tier prefixes to route by tenant. Standalone deployments work fine with 3-tier.

In every section below, `<prefix>` stands for whatever this device's prefix is.

## At a glance

| Topic | Direction | Retained | QoS | When |
|---|---|---|---|---|
| `<prefix>/status` | publish | yes | 0 | LWT `offline`. `online` on connect |
| `<prefix>/info` | publish | yes | 0 | Once per connect |
| `<prefix>/info/retained_topics` | publish | yes | 0 | Once per connect, debounced re-emit on late additions |
| `<prefix>/sensor/<kind>/<name>` | publish | no | 0 | Per sensor read interval |
| `<prefix>/alert` | publish | no | 0 | Per fired alert |
| `<prefix>/status/ota` | publish | no | 0 | OTA progress / outcome |
| `<prefix>/status/telegram` | publish | yes | 0 | After each Telegram send, from 26.12.4 |
| `<prefix>/cellular/active` | publish | no | 0 | Cellular fallback toggled on |
| `<prefix>/cellular/rssi` | publish | no | 0 | Periodic during cellular session |
| `<prefix>/cli/<command>` | subscribe | no | 0 | Operator CLI invocation |
| `<prefix>/cli_response` | publish | no | 0 | Reply to a CLI invocation |
| `<prefix>/cmd/lua/reload` | subscribe | no | 0 | Hot-reload Lua scripts |
| `homeassistant/<component>/<dev>/<uid>/config` | publish | yes | 0 | HA autodiscovery, once per connect |

QoS 0 throughout: the Thesada device fleet trades guaranteed delivery for connection liveness. The firmware uses retained for state-of-the-world topics so a fresh subscriber catches up, and uses LWT for offline detection.

## Lifecycle topics

### `<prefix>/status`

Online / offline marker. The firmware sets the broker's Last Will and Testament to publish `offline` (retained) on disconnect, then publishes `online` (retained) on every successful connect. Subscribers see one of two payloads at any moment:

```text
online
offline
```

### `<prefix>/info`

Retained JSON blob describing the device. Published once per successful connect, and re-emitted after any operation that mutates the configuration (`config.reload`, `cert.apply`, etc) so subscribers see the new state in the same round trip.

```json
{
  "firmware_version": "x.y.z",
  "hardware_type": "esp32-s3",
  "board": "s3-bare",
  "chip_model": "esp32-s3",
  "chip_revision": 0,
  "chip_cores": 2,
  "mac": "<mac address>",
  "psram": true,
  "build_time": "<build timestamp>",
  "config_hash": "a3b1...e2",
  "scripts_main_hash": "c4d2...8f",
  "scripts_rules_hash": "0000...00"
}
```

The three hash fields are SHA-256 of the on-disk file bytes - `config_hash` over `/config.json`, `scripts_main_hash` over `/scripts/main.lua`, `scripts_rules_hash` over `/scripts/rules.lua`. Use them for drift detection: if the hash you see on the broker disagrees with what your management database expects, the device is running a different config or script set than you think.

Hashing the on-disk file (not the re-serialised in-memory object) keeps the value byte-for-byte comparable with what a `fs.cat` of the same path would return. A management process can pull the file, sha256 it locally, and compare without worrying about whitespace, key ordering, or numeric formatting drift.

### `<prefix>/info/retained_topics`

Retained JSON array listing every topic this device currently retains on the broker. Built fresh on each connect and debounce-republished if a module retains a new topic after the initial connect.

```json
[
  "thesada/sht31/status",
  "thesada/sht31/info",
  "thesada/sht31/info/retained_topics",
  "homeassistant/sensor/thesada-dcb4d91acd28/thesada-dcb4d91acd28_sht31_temp/config",
  "homeassistant/sensor/thesada-dcb4d91acd28/thesada-dcb4d91acd28_sht31_humidity/config"
]
```

The point: when a device is decommissioned, the retained payloads it owns persist on the broker forever (that is what retained means). A management process can read this manifest, then publish empty retained payloads on each listed topic to clean up.

## Sensor topics

`<prefix>/sensor/<kind>/<name>` for per-sensor live readings. Payload is the bare value as a string. Subscribers parse it as a number when they expect one.

| Topic shape | Example | Payload |
|---|---|---|
| `<prefix>/sensor/temperature/<name>` | `<prefix>/sensor/temperature/boiler` | `21.4` |
| `<prefix>/sensor/humidity/<name>` | `<prefix>/sensor/humidity/sht31` | `54.2` |
| `<prefix>/sensor/current/<name>` | `<prefix>/sensor/current/house_pump` | `2.31` |
| `<prefix>/sensor/power/<name>` | `<prefix>/sensor/power/house_pump` | `277.2` |
| `<prefix>/sensor/battery/percent` | (singleton) | `87` |
| `<prefix>/sensor/battery/voltage` | (singleton) | `4.012` |
| `<prefix>/sensor/battery/charging` | (singleton) | `Charging` / `Discharging` |
| `<prefix>/sensor/wifi/rssi` | (singleton) | `-54` |
| `<prefix>/sensor/wifi/ssid` | (singleton) | `MyWiFi` |
| `<prefix>/sensor/wifi/ip` | (singleton) | `<ip>` |
| `<prefix>/sensor/heap/free` | (singleton) | `123456` |
| `<prefix>/sensor/heap/min_free` | (singleton) | `89012` |
| `<prefix>/sensor/heap/max_alloc_block` | (singleton) | `38400` |
| `<prefix>/sensor/heap/psram_free` | (singleton, PSRAM boards) | `4194304` |
| `<prefix>/sensor/heap/main_free` | (singleton) | `112168` |
| `<prefix>/sensor/heap/main_max_block` | (singleton) | `65524` |
| `<prefix>/sensor/heap/psram_max_block` | (singleton, PSRAM boards) | `8257524` |
| `<prefix>/sensor/heap/psram_min_free` | (singleton, PSRAM boards) | `8256396` |
| `<prefix>/sensor/heap/alloc_fail_count` | (singleton) | `0` |
| `<prefix>/sensor/heap/tls_psram` | (singleton) | `1` |
| `<prefix>/sensor/uptime` | (singleton) | `12345` |
| `<prefix>/sensor/pwm` | (singleton, PWM boards) | `45` |
| `<prefix>/cellular/rssi` | (singleton, cellular boards) | `-83` |

Sensors are not retained: the value at any moment is the most recent publish, and a subscriber that joined late reads the next interval. Heap stats publish every 5 minutes. Sensor reads follow each module's configured interval (`sensors[].interval_s`, `sht31.interval_s`, etc).

The `current/<name>` and `power/<name>` topics from the ADS1115 module also publish a roll-up payload on `<prefix>/sensor/current` and `<prefix>/sensor/power` for boards that aggregate.

Names come from the device's `config.json`. A sensor named "House Pump" in config slugifies to `house_pump` for the topic. Renaming a sensor changes the topic, which is intentional - the topic IS the name.

## Alerts

### `<prefix>/alert`

JSON payload, fired when a Lua alert rule matches.

```json
{
  "device": "owb",
  "code": "boiler_overtemp",
  "severity": "crit",
  "message": "Boiler 78.4 C above 75 C threshold",
  "metric": "temperature.boiler",
  "value": 78.4,
  "ts": 1735000000,
  "free_heap": 184320
}
```

<!-- claim: repo=thesada-app file=pkg/mqtt/mqtt_ingest.go match="alert dropped: bad or missing severity" -->
Severity is one of `info`, `warn`, `crit`. The platform reads `severity`, `code` and `message` and stores the raw payload alongside. A payload that is not JSON, or whose `severity` is outside those three values, is dropped at ingest with a warning. The `free_heap` field is the firmware's last sampled free heap at alert-publish time. Useful when triaging whether an alert misfired during a low-heap period.

Cellular boards mirror alerts on the same topic via the cellular module's queue when WiFi is down, so subscribers do not need a separate cellular alert path.

### `<prefix>/status/ota`

JSON state events. Published on every OTA code path so operators can drive dashboards without watching serial. Not retained. The broker only holds rolling status while an OTA is in flight.

```json
{"state":"updating","version":"x.y.z"}
{"state":"up-to-date","version":"x.y.z"}
{"state":"refused","reason":"no-ca","version":"x.y.z"}
{"state":"failed","reason":"sha256-mismatch","version":"x.y.z"}
```

| `state` | Meaning | `reason` field |
|---|---|---|
| `updating` | Manifest fetched and a flash is in progress. | not present |
| `up-to-date` | Manifest matches the running version. Nothing to do. | not present |
| `refused` | OTA aborted before the download started. | one of `no-transport`, `no-manifest-url`, `no-ca`, `heap-low`, `manifest-fetch-failed`, `fled-release`, and `insecure-url` from 26.11.6 |
| `failed` | Download or flash phase failed. | free-form short string |

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="publishOtaRefusal\(\"insecure-url\"\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/ota_verify_policy.h match="return allowInsecure && strncmp\(url, \"http://\", 7\) == 0;" -->
`insecure-url` is in every release from 26.11.6 on. It means the manifest URL or the binary `url` in the manifest does not start with `https://`. `http://` passes only with `ota.allow_insecure` set. A refused manifest URL fetches nothing. A refused binary URL comes after the manifest fetch, so no binary is fetched. Firmware before 26.11.6 has no such check and fetches an `http://` URL. See [OTA Update]({{ site.baseurl }}/firmware/architecture/connectivity.html#ota-update-otaupdate).

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="publishOtaRefusal\(\"fled-release\"\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/OTAUpdate.cpp match="ota.install_recorded version=%s" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/ota_verify_policy.h match="#define OTA_FLED_SKIP_S \(24u \* 60u \* 60u\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/ota_verify_policy.h match="#define OTA_FLED_TRIES 2u" -->
`fled-release` means the manifest offers the release a crash-loop slot switch left, or a build this device installed that never confirmed. `ota.check --force` installs it, and a newer manifest version or a firmware upload installs as usual. The device skips it for 24 hours of skip age, then installs it again, at most twice before another 24 hours start. A power-on does not end the skip. See [The fled-release skip]({{ site.baseurl }}/firmware/architecture/connectivity.html#the-fled-release-skip).

`reason` values are kebab-case stable identifiers. Add new reasons by extending `publishOtaRefusal()` in `OTAUpdate.cpp`.

### `<prefix>/status/telegram`

Retained JSON with the result of the last queued Telegram send, over all chats. The webhook is not counted. Published once MQTT is back after the send. It can be from before the last restart. While the Telegram module is enabled, every session lists the topic in `info/retained_topics`, so a decommission sweep clears it.

```json
{"ok":true,"seq":3,"sent":2,"failed":0,"skipped":0,"status":200,"tls_err":0,"reason":"none","uptime_s":370}
{"ok":false,"seq":1,"sent":0,"failed":2,"skipped":0,"status":-1,"tls_err":-32512,"reason":"tls","uptime_s":72}
```

| Field | Meaning |
|---|---|
| `ok` | every chat got the message |
| `seq` | send number since boot |
| `sent`, `failed`, `skipped` | chats per outcome. `skipped` is a check that stopped the send before it started. A send with no chats configured counts one skip, `reason` `no_chats` |
| `status` | `200` when every chat got it, the last failed POST's status, or `0` when no POST failed but a chat was skipped. `-1` failed connect or handshake, `-2` no status line (deadline or peer closed), `-3` reply not HTTP |
| `tls_err` | code of the last failed connect in this send, kept when a later chat failed for another reason. `-1` TCP connect failed or the handshake ran past 8 s, `-32512` (`-0x7F00`) handshake out of memory, `-9984` (`-0x2700`) chain did not verify, `0` with `reason` `tls` means the name did not resolve inside the connect |
| `reason` | `none`, `wifi_down`, `heap_low`, `no_bot_token`, `bad_chat_id`, `dns`, `no_chats`, `http`, `tls`, `no_reply` |
| `attempts` | attempts the send took, 0 to 5 (0 when WiFi was down on every pass it ran), from the release after 26.12.6. The topic shows the final result only, see [Delivery status]({{ site.baseurl }}/firmware/architecture/alerts.html#delivery-status) |
| `uptime_s` | uptime when the send finished |

## CLI bridge

The firmware subscribes to `<prefix>/cli/#` so any topic under it is treated as a command. Topic suffix is the command name. Payload is the argument string. Responses go to `<prefix>/cli_response`, which deliberately sits outside the `cli/` segment so it cannot match the input wildcard - this matters over cellular, where the broker would otherwise echo every response straight back to the device.

### Inbound: `<prefix>/cli/<command>`

Plain payload form (works on every firmware version):

```bash
mosquitto_pub -t 'thesada/owb/cli/chip.info' -m ''
mosquitto_pub -t 'thesada/owb/cli/ota.check' -m '--force'
mosquitto_pub -t 'thesada/owb/cli/config.set' -m 'sleep.sleep_s 900'
```

Envelope form, useful when multiple CLI commands are in flight against the same device:

```bash
mosquitto_pub -t 'thesada/owb/cli/chip.info' -m '{"req_id":"abc-123"}'
mosquitto_pub -t 'thesada/owb/cli/ota.check' -m '{"req_id":"x42","args":"--force"}'
```

The firmware extracts `req_id` and echoes it back on every response message, and unwraps `args` so downstream handlers see the raw payload as if it had been published directly. A payload without `req_id` / `args` falls through and is treated as the literal command argument, so plain-payload clients keep working unchanged.

Some commands take multi-line payloads (`fs.write`, `fs.append`, `cert.set`) and are not envelope-compatible because the binary protocol reads the raw payload directly. See the [CLI Reference](cli-reference.html) for the per-command wire contracts.

### Outbound: `<prefix>/cli_response`

JSON envelope with the original command, success flag, and one entry per output line.

```json
{
  "cmd": "chip.info",
  "req_id": "abc-123",
  "ok": true,
  "output": [
    "ESP32-S3 rev 0  cores=2  flash=8 MB",
    "PSRAM: 8 MB octal SPI"
  ]
}
```

`req_id` appears in the response only when the inbound payload carried one. Subscribe before publishing to avoid missing the response (it is QoS 0 and not retained).

### `<prefix>/cmd/lua/reload`

The Lua module also subscribes to a fixed reload trigger separate from the CLI bridge. Publishing any payload (empty works) re-runs every script under `/scripts/` in load order. Equivalent to issuing `lua.reload` via the CLI.

## Home Assistant discovery

When `mqtt.ha_discovery: true` in `config.json` (default), the firmware publishes Home Assistant MQTT autodiscovery configs (retained) on connect. Topic shape:

```text
homeassistant/<component>/<device_id>/<unique_id>/config
```

`<component>` is the HA entity component (`sensor`, `binary_sensor`, etc. - currently only `sensor` is used). `<device_id>` is `Identity::deviceId()`, the id minted on first boot - never `device.name`, so renaming a device cannot orphan its entities. `<unique_id>` is per-entity, derived from that same id and a per-sensor suffix. Discovery is skipped entirely when no identity is available.

<!-- claim: repo=thesada-fw file=lib/thesada-core/src/Identity.h match="deviceId" deployed=26.08.1 -->
Firmware before 26.08.1 keyed both on `Identity::nodeName()`, so a device that ran an earlier build has retained configs under its old name still sitting on the broker. They will show as a duplicate device in HA until they are cleared: read `<prefix>/info/retained_topics` from the older firmware, or subscribe `homeassistant/sensor/+/+/config`, then publish an empty retained payload on each stale topic.

Each config payload references the sensor's state topic from the table above and an availability topic of `<prefix>/status`, so HA marks the entity unavailable when the device drops offline.

DS18B20 entities also carry `expire_after` of three `temperature.interval_s` (180 s at the default 60 s). The firmware bounds `interval_s` to 5 s .. 1 day for both the sampler and this expiry. A stale probe skips its per-sensor topic, so HA marks the entity unavailable instead of showing the last value.

Worked-out example for an SHT31 humidity sensor on a device named `sht31`:

```json
{
  "name": "SHT31 Humidity",
  "stat_t": "thesada/sht31/sensor/humidity/sht31",
  "uniq_id": "thesada-dcb4d91acd28_sht31_humidity",
  "avty_t": "thesada/sht31/status",
  "unit_of_meas": "%",
  "dev_cla": "humidity",
  "stat_cla": "measurement",
  "dev": {
    "ids": "thesada-dcb4d91acd28",
    "name": "SHT31 Test Node",
    "mf": "Thesada",
    "sw": "x.y.z"
  }
}
```

The firmware emits one of these per active sensor on connect: temperature, humidity, current, power, battery (percent / voltage / charging), wifi (rssi / ssid / ip), heap (free / min / max_alloc / psram), uptime, cellular (rssi). Disabling a module via build flags removes its discovery configs from the published set.

## Authentication and ACLs

The firmware connects with one of:

- **Username + password** from `config.json` `mqtt.user` / `mqtt.password`. The fallback path used by unpaired devices.
- **mTLS client certificate** stored in NVS. When both halves are present and pair, `cert.apply` reboots the device onto the cert as identity (no username, no password). The broker maps the certificate CN onto the MQTT username via `use_identity_as_username`, so the connection arrives as if the device had logged in with username = CN.

Which auth the session used also decides what the `cli/` bridge will run. A certificate session reaches every command. A password session reaches only what pairing and recovery need, and anything else answers `Denied: not permitted on this connection`. See [CLI Reference](cli-reference.html#how-to-invoke-a-command).

ACLs live on the broker side via the Mosquitto dynamic-security plugin. Per-device pairing creates a role scoped to `<prefix>/#` plus the device's `homeassistant/...` discovery namespace. Operators wire those out of band. The firmware does not configure ACLs.

## Putting it together

A typical subscribe pattern for a single device:

```bash
mosquitto_sub -v -t 'thesada/owb/#'
```

For Home Assistant discovery on a single device:

```bash
mosquitto_sub -v -t 'homeassistant/sensor/thesada-dcb4d91acd28/#'
```

For a tenanted multi-device deployment, the wider `thesada/#` works at the broker layer. Combine with broker-side ACLs to scope by tenant.

To inspect what one device retains right now:

```bash
mosquitto_sub -t 'thesada/owb/info/retained_topics' -W 5 -C 1 | jq .
```
