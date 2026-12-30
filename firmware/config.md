---
title: Config Management
parent: Firmware
nav_order: 7
description: "config.json shape, save/reload workflow, drift detection via the SHA-256 hash trio in <prefix>/info, recovery and rollback."
---

# Config Management

Every Thesada device is configured by a single JSON file at `/config.json` on LittleFS. The Config module loads it at boot, exposes a JSON API to in-firmware readers (and to Lua via `Config.get`), and provides shell commands to read, write, save, and reload values without restarting the device.

## File location and lifecycle

- Path on LittleFS: `/config.json`.
- Loaded once at boot by `Config::begin()`.
- Held in memory as the live tree. Queries hit RAM, not flash.
- Mutations stage in RAM and flush to flash on save.
- A reload re-reads from flash and replaces the in-memory tree atomically (the old tree stays valid until the new one fully parses, then a swap happens).

### Schema version

`config.json` carries `"schema": 1`. A file without it counts as schema 0. At boot an older file is migrated in place: the old file is kept as `/config.json.bak`, the migrated one is written through the normal tmp-and-rename path, and the live config switches only after that write lands. Migration 0 to 1 fixes keys saved with a trailing colon (`"password:"`): a duplicate is dropped, a lone one is renamed.

| Case | Behaviour |
|---|---|
| Older schema, write lands | migrated, `.bak` kept, `config.schema_migrated` logged |
| Backup or write fails | runs on the unmigrated config, logs `config.schema_migrate_failed`, raises app alert `config_schema` |
| Newer schema than the firmware knows | file untouched, `config.schema_newer`, alert `config_schema` |
| `schema` not a whole number | file untouched, `config.schema_invalid`, alert `config_schema` |

A config pushed without `schema` is migrated on the next boot, so its `config_hash` changes once.

If `/config.json` is missing on first boot, the firmware writes a minimal default and continues. If the file exists but fails to parse, the firmware logs an error and falls back to the in-memory default. Recovery requires either pushing a fresh config (chunked write) or reformatting LittleFS (`fs.format --yes`) and starting clean.

## Shape

```json
{
  "device": {
    "name": "owb",
    "friendly_name": "Off-Grid Well Booster",
    "heartbeat_s": 15
  },
  "wifi": {
    "networks": [
      { "ssid": "<ssid>", "password": "<password>" }
    ],
    "timeout_per_ssid_s": 10,
    "wifi_check_interval_s": 900,
    "ap_password": "<passphrase>",
    "ap_timeout_s": 300
  },
  "ntp": {
    "server": "pool.ntp.org",
    "tz_offset_s": 0
  },
  "mqtt": {
    "broker": "<broker-host>",
    "port": 8883,
    "user": "<username>",
    "password": "<password>",
    "topic_prefix": "thesada/owb",
    "ha_discovery": true,
    "buffer_in": 4096,
    "buffer_out": 4096
  },
  "ota": {
    "enabled": true,
    "manifest_url": "https://example.com/firmware/<board>.json",
    "check_interval_s": 21600
  },
  "web": {
    "enabled": true,
    "user": "admin",
    "password": "<password>"
  },
  "telegram": {
    "enabled": true,
    "bot_token": "<token>",
    "chat_ids": ["<id>"],
    "cooldown_s": 300
  },
  "temperature": {
    "enabled": true,
    "unit": "C",
    "buses": [ { "pin": 9 }, { "pin": 10 } ],
    "read_retries": 2,
    "max_delta_c": 40,
    "sensors": [
      { "name": "boiler", "address": "28-3c01a818..." }
    ]
  },
  "ads1115": {
    "enabled": true,
    "i2c_sda": 1,
    "i2c_scl": 2,
    "interval_s": 60,
    "line_voltage": 120,
    "devices": [
      { "address": 72, "channels": [
        { "name": "house_pump", "mux": "A0_A1", "gain": 0.256, "clamp_a_per_v": 30 }
      ] }
    ]
  },
  "battery": { "enabled": true },
  "sht31":   { "enabled": true, "sda": 11, "scl": 12, "address": 68, "interval_s": 30 },
  "sd": { "enabled": true, "pin_clk": 38, "pin_cmd": 39, "pin_data": 40, "max_file_kb": 1024 },
  "pwm": { "enabled": true, "pin": 16, "frequency_hz": 25000, "channel": 0, "resolution": 8 },
  "lora": { "enabled": true, "freq_mhz": 915, "bw_khz": 125, "sf": 9, "cr": 7, "tx_power_dbm": 14 },
  "sleep": { "enabled": false, "sleep_s": 300, "wake_s": 60 }
}
```

Within a section, individual fields are optional and fall back to the firmware's compile-time default. But whether a module runs at all is governed by its `enabled` key - see below.

`wifi.ap_password` is the one field with a hard consequence for being left blank: the fallback AP refuses to start on an absent, short, or placeholder passphrase rather than coming up open. Set it here, or provision it into NVS with `secret.set wifi.ap_password` - see [Provisioning]({{ site.baseurl }}/firmware/provisioning.html#seed-the-fallback-ap-passphrase-at-flash-time).

`wifi.power_save` sets WiFi modem sleep: `min_modem` (default), `none` or `max_modem`. Modem sleep saves power, but the radio wakes only at beacon intervals, so inbound traffic waits and TLS sessions run slower. `none` keeps the radio awake. Mains-powered boards can use it. An unknown value runs `min_modem` and logs a warning. The value applies at the next restart. From 26.12.4.

`tls.psram` (default `true`) puts the TLS record buffers in PSRAM, about 33 KB per session, so a Telegram send or `net.http` runs beside the MQTT session without closing it while PSRAM has a free block of 40 KB. An OTA download still closes it. Boards without PSRAM run internal whatever the value. The value applies at the next restart. If the MQTT TLS session keeps failing with memory errors over two boots, or on a new OTA image, the board moves TLS to internal memory at once, sets `tls.psram` to `false` and logs `tls.heal action=psram_off`.

## What is not in config.json

Three things a device carries are deliberately outside `/config.json`, so a config reset or a LittleFS reformat does not take them with it.

| Item | Where it lives | Notes |
|---|---|---|
| Device identity: `device_id` + Ed25519 keypair | NVS namespace `thesada-ident` | Minted on first boot from the factory MAC. `identity.info` reads the public half, `identity.reset --yes` erases the pair. Nothing reads or writes the private key |
| mTLS client certificate + key | NVS, via `cert.set` | Separate from identity. Erased by `cert.clear`, not by a config reset |
| Secrets provisioned with `secret.set` | NVS namespace `thesada-secrets` | Write-only. Resolution is NVS first, then the matching `config.json` field, then empty |

`device_id` is `thesada-` plus 12 lowercase hex digits of the full six-byte factory MAC - all six bytes, because Espressif assigns them sequentially and a short suffix collides across manufacturer prefixes. It is not settable and does not appear in `config.json`. Read it with `identity.info` or `chip.info`.

`device.name` is a separate thing: an operator label, and the value the firmware prefers for the MQTT clientId. When it is unset the clientId falls back to `device_id`. The fallback AP SSID and the Home Assistant discovery device id always use `device_id`, never the label, because the label is neither unique across units nor stable when an operator edits it. Leave `device.name` empty unless a unit needs its own operator label: two units carrying the same label share one MQTT clientId and evict each other from the broker. With neither a label nor a minted identity the clientId would be the shared literal `thesada-node`, so the firmware keeps every broker path down and leaves only the serial shell up.

## Module activation

Compiling a module into the firmware does not run it. Each module reads its own `enabled` flag at boot and stays completely dark - no hardware probe, no handlers, no log lines - unless activated. Modules fall into two tiers that differ only in what an **absent** `enabled` key means:

- **Core** - `wifi`, `mqtt`, `ota`, `heartbeat`, `cellular`, `power`. Default **on**. An absent key means the module runs. Set `"enabled": false` to turn one off. This is how `"wifi": { "enabled": false }` forces a device onto the cellular transport without removing WiFi credentials.
- **Optional** - `temperature`, `ads1115`, `battery`, `sht31`, `sd`, `pwm`, `telegram`, `web`, `lua`, `gnss`, `lora`. Default **off**. An absent or `false` key means the module never inits. You must set `"enabled": true` to activate it, in addition to any other fields that section needs.

So a minimal config is just `device`, `wifi`, and `mqtt` - and on such a device every optional module is off. To enable an optional sensor or service, add its section with `"enabled": true`.

The shell itself has no `enabled` gate - it is always compiled in and always running, so a bad config can never remove it. What a config can do is close the transports that reach it, with `shell.mode`. Setting `off` closes all of them, which does leave a device you can no longer talk to interactively:

| `shell.mode` | Serial | MQTT `cli/#` | HTTP (`POST /api/cmd`, `/ws/serial`, `POST` and `DELETE /api/file`) |
|---|---|---|---|
| `full` (default, and what an absent key means) | on | on | on |
| `serial-only` | on | off | off |
| `mqtt-only` | off | on | off |
| `off` | off | off | off |

```json
"shell": { "mode": "serial-only" }
```

OTA is deliberately untouched in every mode: it has its own `cmd/ota` subscription, so a device you have hardened too far is still recoverable over the air. `<prefix>/cmd/config` is the same kind of path for a full config document. It stays subscribed when `shell.mode` is `off`.

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cmd_config_policy.h match="CMD_CONFIG_REFUSE_TLS" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cmd_config_policy.h match="is not a verified session" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/cmd_config_policy.h match="CMD_CONFIG_REFUSE_BROKER" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/MQTTClient.cpp match="_dispatchTlsVerified = _tlsVerified && s_tls\.verified\(\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/MQTTClient.cpp match="s_tls\.setTransport\(transportClient\(transport\)\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/MQTTClient.cpp match="reason=connection_keys" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/mqtt_rollback_policy.h match="mqttRollbackShould" -->

Publish one JSON object to that topic. The broker session that delivers it must have verified the server certificate. A password on that TLS session is enough. The push is refused when that session did not check the broker certificate. That covers `mqtt.allow_insecure`, on WiFi and cellular alike, since both run the same ESP32 TLS session. The document has to keep a non-empty `mqtt.broker`, so a push cannot drop the only way back. A change to broker, port, user, or password reconnects, and the existing last-good rollback covers a broker the device then cannot reach. Other keys are written and take effect on the next restart. The push does not reboot the device. A failed write leaves the previous file in place.

Two things to know before setting it:

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="HTTP_SURFACE_FILE_WRITE,   // POST and DELETE /api/file" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="if \(s == HTTP_SURFACE_CONFIG_PUSH \|\| s == HTTP_SURFACE_OTA\) return true;" -->
- **Every narrowing mode also closes the HTTP command surface.** `POST /api/cmd`, the `/ws/serial` terminal and the file writes, `POST` and `DELETE /api/file`, reach the same shell and file commands as the other two transports, and they are the broadest of the three. Only a value that resolves to `full` keeps them, see the next point. A closed route answers `403`. `POST /api/config` and the `/ota` upload stay open in every mode.
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="return shellModeResolve\(present, v\.is<const char\*>\(\) \? v\.as<const char\*>\(\) : nullptr\);" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="\{ present = true; break; \}" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="if \(!keyPresent\) return SHELL_MODE_FULL;\n  if \(!stringValue\) return SHELL_MODE_OFF;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="if \(!s\) return SHELL_MODE_FULL;\n  if \(strcmp\(s, \"full\"\) == 0\)" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/shell_mode_policy.h match="if \(strcmp\(s, \"mqtt-only\"\) == 0\)   return SHELL_MODE_MQTT_ONLY;\n  return SHELL_MODE_OFF;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="shell.mode_not_a_string applied=off" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="shell\.mode_unrecognised value=\\\"%s\\\" applied=off" -->
- **Only a missing key means `full`, and only an exact name narrows.** The value resolves like this:

  | `shell.mode` in the file | Resolves to | Boot warning |
  |---|---|---|
  | key absent | `full` | none |
  | `"full"`, `"serial-only"`, `"mqtt-only"`, `"off"` | that mode | none |
  | `""` (empty string) | `off` | `shell.mode_unrecognised` |
  | any other string, a misspelling like `"of"` | `off` | `shell.mode_unrecognised` |
  | `null` | `off` | `shell.mode_not_a_string` |
  | not a string (`true`, `0`, an object) | `off` | `shell.mode_not_a_string` |

  A missing key is read as a config written before the key existed, so it keeps the whole surface open. A key that is present but blank, `null` or not a mode name closes everything instead, so a misspelt or half-written hardening request never serves the full surface. To keep the full surface, leave the key out or write `"full"`.

With the MQTT CLI closed, the CLI config path goes with it - config changes normally go through `fs.write /config.json` + `config.reload`. What remains depends on the web module:

| | Config push still available via |
|---|---|
| `web.enabled: true` | `POST /api/config` - auth-gated, and deliberately **not** covered by `shell.mode`, because pushing config is not running a command |
| `web.enabled: false` | serial (in `serial-only`), `<prefix>/cmd/config` on a verified TLS session, otherwise a reflash or an OTA |

So a headless device keeps a way in through `cmd/config` even with the web module off, as long as the MQTT session checked the broker certificate. `shell.mode: off` plus `web.enabled: false` plus an unverified MQTT session is the combination that leaves only serial, reflash and the periodic OTA poll. <!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/Shell.cpp match="if \(!Config::onChange\(shellModeRefresh\)\)" -->
The mode is resolved again on every config change, so a `config.set`, a `config.reload` or a `cmd/config` push applies it at once, without a restart. Other keys a `cmd/config` push changes, apart from the connection-critical mqtt ones, still wait for a restart.

> **Upgrading from a firmware build before module gating**: optional modules used to run whenever they were compiled in and their section was present. They now require `"enabled": true`. Before flashing, add the key to every optional section a device actively uses (commonly `web` for the dashboard, plus whatever sensors it carries), or that module will go silent after the update. Core sections need no change.

You can confirm what is actually running on a device with `module.status` over the shell - gated-off modules report `disabled`.

## Reading config

### Shell

```text
config.get device.name
config.get mqtt.broker
config.get temperature.unit
config.get temperature.sensors.0.name   # array index by number
config.dump                              # print the whole tree
```

`config.get` walks dot-notation. Integers in the path are treated as array indices. Returns `null` for missing keys without raising an error.

### From Lua

```lua
local prefix = Config.get("mqtt.topic_prefix")
local unit   = Config.get("temperature.unit") or "C"
```

See [Lua Scripting - Config](lua-scripting.html#config) for the full binding semantics. Lua reads return strings for complex subtrees. Parse with `JSON.decode` if you need a table.

## Writing config

Two modes: scalar update via `config.set`, or whole-file push via `fs.write`.

### Scalar update

```text
config.set mqtt.broker "<broker-host>"
config.set sleep.sleep_s 900
config.set telegram.cooldown_s 600
```

`config.set` parses the value as JSON: bare strings need quotes, booleans and numbers do not. The save + reload sequence is atomic - a value that fails to parse leaves the live config untouched.

This is the right path for small operational changes (tweak a threshold, swap a broker hostname).

### Whole-file push

For larger reconfigurations (rewriting `temperature.sensors`, adding a new module section, or initial provisioning), push the whole file via the chunked-write contract and reload:

```bash
# Build payload: path + newline + content bytes
printf '/config.json\n' > /tmp/payload.bin
cat new-config.json     >> /tmp/payload.bin

mosquitto_pub -t '<prefix>/cli/fs.write' -f /tmp/payload.bin
mosquitto_pub -t '<prefix>/cli/config.reload' -m ''
```

See [Chunked File I/O](chunked-io.html) for the full write contract and the chunk-size math.

### Save and reload

`config.set` saves and reloads automatically. The save and reload commands exist as separate primitives for cases where you want explicit control:

```text
config.save     # flush in-memory tree to /config.json
config.reload   # re-parse /config.json from flash, replace live tree
```

After a `fs.write` that overwrote `/config.json` directly, you must `config.reload` to pick up the new content - the firmware does not watch the file.

## Drift detection

The firmware publishes a JSON blob to `<prefix>/info` (retained) on every successful MQTT connect AND re-emits it after any operation that mutates the live state - `config.reload`, `cert.apply`, or anything else that drives `MQTTClient::publishDeviceInfo`. Three SHA-256 hashes accompany the device metadata:

```json
{
  "firmware_version":   "x.y.z",
  "config_hash":        "a3b1d9...",
  "scripts_main_hash":  "c4d2e8...",
  "scripts_rules_hash": "0000...00"
}
```

Each hash covers the on-disk file bytes:

- `config_hash` over the bytes of `/config.json` as the file lives on LittleFS.
- `scripts_main_hash` over `/scripts/main.lua`.
- `scripts_rules_hash` over `/scripts/rules.lua`.

Hashing the file bytes (rather than re-serialising the in-memory tree) means the value is byte-for-byte comparable with what `fs.cat /config.json` returns. A management process can pull the file, sha256 it locally, and compare without worrying about JSON whitespace, key ordering, or numeric formatting drift.

Files that do not exist hash to a placeholder (zero-length string SHA, then by convention `0000...00`).

This is the simplest possible drift signal: a management process keeps a known-good hash for each device and watches `<prefix>/info`. The retained publish means a fresh subscriber catches up to the latest state on connect without waiting for the next emit. If the hash drifts, either:

- Someone pushed a config or script directly without going through the management process. Investigate.
- The file was corrupted or partially written. Recover by re-pushing the known-good content.
- The known-good hash was updated upstream but the device has not pulled yet.

The hashes are not authentication - a device can publish whatever it computes. Treat the signal as observability, not enforcement.

### Forced republish after a config push

When a management process pushes a new `/config.json` via the chunked-write path and follows up with `config.reload`, the firmware re-emits `<prefix>/info` immediately after the reload completes. Subscribers see the new hash in the same round trip. No need to wait for the next regular publish or to disconnect/reconnect.

A `config.reload` issued without preceding writes also re-emits `/info`. This is the cheapest way to ask a device "what is your current hash" when the retained payload may have gone stale because of a broker restart that lost retained state.

## Recovery patterns

### Reset config to defaults without losing the cert

```text
fs.rm /config.json
restart
```

The mTLS client cert + key live in NVS, separate from `/config.json`, so this preserves pairing. So do the device identity and any `secret.set` values, including `wifi.ap_password` - a device seeded at flash time keeps its fallback AP after a config reset, one that only ever had the passphrase in `config.json` does not. With no `/config.json` the firmware boots on built-in defaults and writes no new file until the next `config.set`. A LittleFS reformat (`fs.format --yes`) wipes scripts too, so prefer the targeted `fs.rm` for config-only resets.

### Roll back to a previous config

The firmware does not keep on-device snapshots of the full `/config.json`. If you need whole-file rollback, a management process needs to keep its own history and re-push the old version via the chunked-write path.

The one exception is the MQTT connection config, which has its own automatic last-good rollback - see below.

### MQTT last-good rollback

A bad `mqtt.broker` / `port` / `user` / `password` edit on a remote device would otherwise cut the very channel used to fix it. The firmware protects that specific mistake automatically:

1. Every successful broker connect snapshots the four connection-critical `mqtt` keys to NVS as "last-good".
2. When connecting fails repeatedly, the device reboots to clear a possibly wedged TLS stack - after `mqtt.reboot_after_fails` consecutive failures (default 30), at most `mqtt.max_exhaust_reboots` times (default 3). Each such reboot records which config was failing.
3. If the reboot budget is spent and the still-current config is exactly the one that kept failing, the firmware restores the last-good snapshot and reconnects with it. The device stays reachable. Your edit is undone rather than the device lost.

What does NOT trigger a rollback:

- An offline-but-correct broker: current config equals last-good, so there is nothing to roll back to. The device keeps retrying with capped backoff.
- A recovery edit you made after a failing streak: the current config no longer matches the recorded failing one, so the new edit gets its own chance instead of being clobbered.
- Anything outside the four connection-critical keys - topic prefix, buffer sizes, intervals and the rest never roll back.

After the reboot budget is spent without a rollback candidate, the device stops rebooting and stays alive with serial and the web dashboard reachable, still retrying MQTT in the background.

Knobs:

| Key | Default | Meaning |
|---|---|---|
| `mqtt.reboot_after_fails` | 30 | consecutive connect failures before an exhaustion reboot |
| `mqtt.max_exhaust_reboots` | 3 | reboot budget before the device settles into retry-forever |

### Push from a remote management process

Out-of-band push pattern, suitable for bootstrap and full-config deploys:

```bash
# 1. Compute new SHA-256 (so you know what to expect post-deploy)
sha256sum new-config.json

# 2. Push via chunked write
printf '/config.json\n' > /tmp/payload.bin
cat new-config.json     >> /tmp/payload.bin
mosquitto_pub -t '<prefix>/cli/fs.write' -f /tmp/payload.bin

# 3. Trigger reload (republishes /info on completion)
mosquitto_pub -t '<prefix>/cli/config.reload' -m ''

# 4. Verify the freshly republished info has the expected hash
mosquitto_sub -t '<prefix>/info' -W 5 -C 1 | jq '.config_hash'
```

`config.reload` triggers an immediate `/info` republish, so the verify step returns within a second of the reload landing.

If the new hash does not match, the device either did not pick up the file (writer failure) or the file failed to parse (logged error, live config untouched). Re-push and retry.

Binary write handlers (`fs.write`, `fs.append`) read the payload raw, so the JSON envelope form is not available there. Wrap the `config.reload` request instead so a follow-up `/info` confirmation can be matched to this push:

```json
Topic:   <prefix>/cli/config.reload
Payload: {"req_id":"<uuid>"}
```

See [CLI Reference - Request correlation](cli-reference.html#request-correlation).

## Common pitfalls

- **Forgetting `config.reload` after `fs.write`**: the file on flash is new but the in-memory tree is old, so the device keeps running with the previous values. The retained `<prefix>/info` on the broker also still shows the previous `config_hash` because `/info` only republishes on connect or after a `config.reload`. Always follow `fs.write /config.json` with `config.reload` so both the live config and the public hash advance together.
- **Quoting in `config.set`**: values are parsed as JSON. `config.set device.name foo` writes the string `foo` as JSON-parsed (works because bare-word JSON is permissive in some parsers, but rely on quoting for safety). Always quote string values.
- **Whole-tree replacement via `config.set`**: not supported. `config.set` is scalar-only. Use `fs.write` + `config.reload` for sub-trees.
- **Secrets in `config.json`**: by default WiFi passwords, MQTT credentials, Telegram bot tokens, and the web admin password live in plain JSON on LittleFS - treat the file as a secret. Each of those can instead be provisioned into NVS with `secret.set`, where it survives a config reset, never appears in `config.dump`, and wins over the config value. The plain-config path stays fully supported. See [CLI Reference - Secrets](cli-reference.html#secrets). The per-device mTLS client cert + key are always NVS-only.
- **Heartbeat field**: `device.heartbeat_s` controls some periodic publishes. Reading it as a tunable for sensor intervals is wrong. Per-module sensor intervals are in their own sections (`sht31.interval_s`, `temperature.interval_s`, etc).

## See also

- [CLI Reference - Config](cli-reference.html#config) for full command syntax.
- [Chunked File I/O](chunked-io.html) for whole-file pushes.
- [MQTT Topics - `<prefix>/info`](mqtt-topics.html#prefixinfo) for the drift-hash payload shape.
- [Lua Scripting - Config](lua-scripting.html#config) for read access from scripts.
