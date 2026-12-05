---
title: Hardware
nav_order: 3
has_children: true
description: "Open hardware for Thesada nodes: the base carrier board, fabricated as v0.1 with v0.2 designed, the printed node case, and the boards that are still designs. CERN-OHL-P-2.0."
---

# Hardware

{% include parts.md current="hardware" %}

The hardware a Thesada node runs on. Boards are designed in EasyEDA Pro, the case in OpenSCAD. Every file is in [Thesada/thesada-hw](https://github.com/Thesada/thesada-hw) on GitHub under CERN-OHL-P-2.0, and these pages link to it rather than copy it.

<!-- claim: repo=thesada-hw file=README.md match="Boards are designed in EasyEDA Pro, the case in OpenSCAD\." -->
<!-- claim: repo=thesada-hw file=README.md match="^\[CERN-OHL-P-2\.0\]\(https://cern\.ch/cern-ohl\)\. SPDX-License-Identifier: CERN-OHL-P-2\.0$" -->
<!-- claim: repo=thesada-hw file=LICENSE match="^CERN Open Hardware Licence Version 2 - Permissive$" -->

A node is three parts: an off-the-shelf ESP32 board for the MCU, Wi-Fi and, on the LILYGO, the LTE modem, the base carrier under it for the sensor front end, and the printed case round both. The [firmware]({{ site.baseurl }}/firmware/) is the same for every board, a build environment per board picks the modules.

---

## What is actually built

Only one board has been fabricated: the base carrier. Everything under [Design stage]({{ site.baseurl }}/hardware/design-stage.html) is a design, and most of it was never made. Do not read a design page as a description of a physical board.

<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) came back from the fab" value=v0.1 why="the revision that was fabricated" -->
<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) is that fix and the revision to build" value=v0.2 why="the revision that is design only" -->

| Part | Status | What it is |
|---|---|---|
| [Base carrier]({{ site.baseurl }}/hardware/base-carrier.html) | **v0.1 built**, v0.2 design only | Shield with 2 CT inputs, an ADS1115, a 1-Wire bus with 4 connectors and an onboard DS18B20, under a LILYGO T-SIM7080G-S3 or a Freenove ESP32-S3 |
| [Node case]({{ site.baseurl }}/hardware/node-case.html) | **printed** | Gasket-sealed wall case for the carrier and the LILYGO, with a shorter variant for the Freenove |
| [LoRa carrier]({{ site.baseurl }}/hardware/design-stage.html#lora-carrier) | not built, superseded | Earlier, larger revision of the carrier |
| [Node v2]({{ site.baseurl }}/hardware/design-stage.html#node-v2) | not built, design package only | Standalone ESP32-S3 node that would replace the LILYGO |
| [Add-on modules]({{ site.baseurl }}/hardware/design-stage.html#add-on-modules) | not built, planned | Stackable add-on boards, no schematics yet |

![The base carrier under a LILYGO T-SIM7080G-S3 inside the white printed node case, gasket in the lid groove, brass inserts in the corners and a PG7 cable gland on the side]({{ site.baseurl }}/assets/img/hardware/node-case-white-board.webp)

---

## Where to go next

| | |
|---|---|
| [Base carrier]({{ site.baseurl }}/hardware/base-carrier.html) | Parts, connectors, pinout, firmware settings and the fabrication files |
| [Node case]({{ site.baseurl }}/hardware/node-case.html) | Renders, photos, materials, inserts, gasket, glands and print settings |
| [Design stage]({{ site.baseurl }}/hardware/design-stage.html) | The boards that exist only as designs |
| [Firmware]({{ site.baseurl }}/firmware/) | Build environments and modules for these boards |
| [OWB Monitor]({{ site.baseurl }}/applications/owb-monitor/owb-index.html) | The application the carrier grew out of |
| [Source](https://github.com/Thesada/thesada-hw) | GitHub, CERN-OHL-P-2.0 |

{% include parts.md current="hardware" cta=true %}
