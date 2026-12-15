---
title: How it fits together
nav_order: 2
description: "How Thesada fits together: the probes and the base carrier board, the firmware on the ESP32, the web app that stores readings and sends alerts, and where each part stands today."
---

# How Thesada fits together

{% include parts.md current="overview" %}

One product in three layers. **Hardware** sits on the equipment and measures. **Firmware** on the ESP32 reads the sensors, runs the alert rules and gets the readings out over Wi-Fi or cellular. The **web app** stores the readings, shows them and sends the alerts to your phone. Each layer is its own open repository, and each can be used without the others.

```mermaid
flowchart TD
  P[Probes and clamps on the equipment] --> C[Base carrier board]
  C --> E[ESP32 board running the firmware]
  E -- "Wi-Fi or LTE-M, MQTT over TLS" --> B((MQTT broker))
  B --> A[Web app]
  B -. optional .-> H[Your Home Assistant]
  A -- "email, Telegram, webhook" --> Y[Your phone]
```

---

## 1. Hardware: what sits on the equipment

| Part | What it does | Where it stands |
|---|---|---|
| Probes | Waterproof DS18B20 temperature probes on the pipes, in the tank or the room | Running on our boiler |
| Current clamps | A clamp on one wire of a pump or heater circuit. No current means it is not running | Running on our boiler pumps |
| [Base carrier]({{ site.baseurl }}/hardware/base-carrier.html) | Our board: 2 clamp inputs, a 1-Wire bus with 4 probe connectors, surge protection on every input | v0.1 fabricated, assembled and tested, one part removed by hand. v0.2, the next revision, is design only |
| ESP32 board | An off-the-shelf LILYGO T-SIM7080G-S3 with the LTE-M modem and battery charger, or a Freenove ESP32-S3 where Wi-Fi is enough | Bought, not made |
| [Node case]({{ site.baseurl }}/hardware/node-case.html) | Printed, gasket-sealed wall case for the carrier, the ESP32 board and its 18650 cell | Two printed |

<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) came back from the fab" value=v0.1 why="the revision that was fabricated" -->
<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) is that fix and the revision to build" value=v0.2 why="the revision that is design only" -->
<!-- claim: repo=thesada-hw file=README.md match="\| CT current channels \| 2, differential, one per pump \|" -->
<!-- claim: repo=thesada-hw file=README.md match="\| 1-Wire \| 4 connectors on a single bus, plus a DS18B20 on the board itself \|" -->
<!-- claim: repo=thesada-hw file=README.md match="\| Protection \| TVS on every analog net and on the 1-Wire line, TVS and a resettable fuse on the power input \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="18650 cell under the LILYGO in the gap" -->

The board files, the case model and the print files are in [Thesada/thesada-hw](https://github.com/Thesada/thesada-hw) under CERN-OHL-P-2.0. More in [Hardware]({{ site.baseurl }}/hardware/).

---

## 2. Firmware: what runs on the ESP32

The same firmware runs on every board. A build per board picks the modules, and `config.json` on the device sets the pins, intervals and limits.

| Job | How |
|---|---|
| Read the sensors | Temperature probes, the clamps through the carrier's ADS1115, the battery through the [charger chip]({{ site.baseurl }}/firmware/architecture/power-sleep.html) |
| Decide when to alert | Lua rules on the device, with a sustain count and a cooldown, changed without reflashing |
| Get the readings out | MQTT over TLS on Wi-Fi, LTE-M cellular when no Wi-Fi answers |
| Stay reachable | One shell over serial, the web dashboard, HTTP and MQTT, so a node in a far pasture can be checked and fixed remotely |
| Update itself | Pulls a new image, checks its SHA256, falls back after three crash resets. The [OTA tutorial]({{ site.baseurl }}/tutorials/esp32-ota-update-github.html) builds the same in a plain sketch |

<!-- claim: repo=thesada-fw file=README.md match="Lua 5\.3 on board\. Rules are hot-reloadable, so changing alert logic does not mean a reflash\." -->
<!-- claim: repo=thesada-fw file=README.md match="35\+ commands, reachable over serial, WebSocket, HTTP and MQTT\." -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/ota_health_policy.h match="#define OTA_HEALTH_CRASH_LIMIT 3u" -->

Source: [Thesada/thesada-fw](https://github.com/Thesada/thesada-fw), GPL-3.0-only. More in [Firmware]({{ site.baseurl }}/firmware/), and the design decisions in [Why this way]({{ site.baseurl }}/firmware/architecture/why-this-way.html).

---

## 3. Web app: where readings and alerts go

| Job | How |
|---|---|
| Store and show | Every reading goes into Postgres and TimescaleDB, the dashboard updates live |
| Send alerts | Email, Telegram or a webhook, per person, per device, per severity |
| Notice silence | An offline alert when a paired node has not reported for 15 minutes |
| Pair a node | The owner claims it with the code on its sticker. The app gives it its own client certificate for mutual TLS |
| Manage it remotely | Config, alert rules and the device shell from the browser |

<!-- claim: repo=thesada-app file=pkg/alerts/alerts.go match="Package alerts fans device alerts out to email, Telegram, and webhook subscribers\." -->
<!-- claim: repo=thesada-app file=pkg/service/alert_rules.go match="const AbsenceWindow = 15 \* time\.Minute" -->
<!-- claim: repo=thesada-app file=pkg/service/certificate.go match="CertificateService manages X\.509 client certificates for device mTLS" -->
<!-- claim: repo=thesada-fw file=README.md match="seeds a random per-device\npassphrase and an 8-digit claim code" -->

Source: [Thesada/thesada-app](https://github.com/Thesada/thesada-app), AGPL-3.0-only. It runs as one Go binary, so it can be self-hosted. More in [Web App]({{ site.baseurl }}/app/).

Already on Home Assistant? The firmware announces every sensor to it over MQTT, no app needed. See [OWB Home Assistant]({{ site.baseurl }}/applications/owb-monitor/owb-home-assistant.html).

<!-- claim: repo=thesada-fw file=README.md match="Home Assistant auto-discovery, per sensor" -->

---

## 4. Applications: what it is set up to watch

A module is one application on the same hardware and firmware: which probes, which clamps, which rules.

| Module | Watches | Where it stands |
|---|---|---|
| [OWB Monitor]({{ site.baseurl }}/applications/owb-monitor/owb-index.html) | Outdoor wood boiler: supply and return on two loops, both pump currents | Running on our boiler |
| [SHT31 Monitor]({{ site.baseurl }}/applications/sht31-monitor/sht31-index.html) | Room temperature and humidity | Running |
| [Well Pump Monitor]({{ site.baseurl }}/applications/well-pump/) | Short cycling, running dry, tank pressure, pump house freezing | On the bench |

---

## How we keep this page honest

Each claim about the code on this site carries an anchor into the source repository: the line of source text it rests on. On every change a check reads each anchor in the published firmware, app and hardware, and flags a claim whose source text changed or went away. A few claims also compare the value the page states, like which board revision was fabricated. The check does not read the sentence around a claim, so keeping that in step is on us. Status words like "running" and "on the bench" mean exactly that.

<!-- claim: repo=thesada-hw file=README.md match="Boards are designed in EasyEDA Pro, the case in OpenSCAD\." -->

| Repository | What | Licence |
|---|---|---|
| [thesada-hw](https://github.com/Thesada/thesada-hw) | Base carrier board files, node case model and prints | CERN-OHL-P-2.0 |
| [thesada-fw](https://github.com/Thesada/thesada-fw) | ESP32 firmware | GPL-3.0-only |
| [thesada-app](https://github.com/Thesada/thesada-app) | Web app and API | AGPL-3.0-only |
| [thesada-doc](https://github.com/Thesada/thesada-doc) | This site | CC-BY-NC-SA-4.0 |

{% include parts.md current="overview" cta=true %}
