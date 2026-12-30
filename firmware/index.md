---
title: Firmware
nav_order: 4
has_children: true
description: "thesada-fw - custom ESP32-S3 firmware with MQTT over TLS, cellular fallback, OTA updates, Lua scripting, and SD card logging."
---

# Firmware

{% include parts.md current="firmware" %}

Custom firmware (`thesada-fw`) for all Thesada nodes. It runs on the ESP32 board above the [base carrier]({{ site.baseurl }}/hardware/base-carrier.html), reads the sensors, runs the alert rules and sends the readings to the [web app]({{ site.baseurl }}/app/) or your own broker. Supports multiple ESP32 board variants with compile-time module selection. This section documents the firmware architecture, configuration, and testing.

![Sensor dashboard]({{ site.baseurl }}/assets/img/firmware/dashboard-sensors.png)

---

## Quick links

| | |
|---|---|
| [Architecture]({{ site.baseurl }}/firmware/fw-architecture/) | Module design, boot sequence, Shell, Lua, OTA, connectivity |
| [Power and Sleep]({{ site.baseurl }}/firmware/architecture/power-sleep.html) | AXP2101 charger, battery readings, deep sleep cycle |
| [CLI Reference]({{ site.baseurl }}/firmware/cli-reference/) | Every shell command across serial, WebSocket, and MQTT |
| [MQTT Topics]({{ site.baseurl }}/firmware/mqtt-topics/) | Every topic the firmware publishes or subscribes to |
| [Chunked File I/O]({{ site.baseurl }}/firmware/chunked-io/) | Read and write device files larger than the MQTT buffer |
| [Lua Scripting]({{ site.baseurl }}/firmware/lua-scripting/) | Lua 5.3 runtime, EventBus, alert patterns, hot-reload |
| [Config Management]({{ site.baseurl }}/firmware/config/) | config.json shape, save/reload, drift hashes, recovery |
| [Provisioning]({{ site.baseurl }}/firmware/provisioning/) | Configure a new device, set the topic prefix, verify first connection |
| [Build and Field Notes]({{ site.baseurl }}/firmware/build/) | Build targets, release workflow, SIM7080G cellular TLS notes |
| [Source](https://github.com/thesada/thesada-fw) | GitHub - GPL-3.0-only |

---

## Hardware

| Board | PIO environment | Notes |
|---|---|---|
| LILYGO T-SIM7080-S3 | `esp32-owb` | Primary target - all modules, cellular + PMU |
| LILYGO T-SIM7080-S3 (rescue) | `esp32-owb-rescue` | Stripped recovery build for OTA rescue - bootloader-compatible, all optional modules off |
| LILYGO T-SIM7080-S3 (debug) | `esp32-owb-debug` | Same hardware as `esp32-owb`, with CDC serial and the cellular-debug CLI commands enabled |
| ESP32-S3 bare devkit | `esp32-s3-debug` | USB CDC serial, no LILYGO peripherals - bench bring-up target |
| ESP32-S3 bare devkit (rescue) | `esp32-s3-debug-rescue` | Stripped recovery build for the bare S3 devkit |
| ESP32-S3 devkit on the base carrier | `esp32-s3-carrier` | ADS1115 and DS18B20 on, no modem, PMU or SD |

<!-- claim: repo=thesada-fw file=platformio.ini match="^\[env:esp32-s3-carrier\]$" -->

Board-specific module overrides are in `src/thesada_config.h`. The default build targets the LILYGO T-SIM7080-S3. `-DBOARD_S3_BARE` switches to the bare ESP32-S3 devkit, `-DBOARD_OWB_RESCUE` strips every optional module for a minimum-flash recovery image.

The boards these environments run on, the [base carrier]({{ site.baseurl }}/hardware/base-carrier.html) and the printed [node case]({{ site.baseurl }}/hardware/node-case.html), are in the [Hardware]({{ site.baseurl }}/hardware/) section.
