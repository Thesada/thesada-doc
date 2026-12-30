---
title: Hardware
nav_order: 3
has_children: true
description: "Open hardware for Thesada nodes: the base carrier board, fabricated as v0.1 with v0.2 designed, the printed node case, and the boards that are still designs. CERN-OHL-P-2.0."
---

# Hardware

{% include parts.md current="hardware" %}

A node is an ESP32 board, our base carrier under it and a printed case around both.

| Part | Status |
|---|---|
| [Base carrier]({{ site.baseurl }}/hardware/base-carrier.html) | Built |
| [Node case]({{ site.baseurl }}/hardware/node-case.html) | Printed |

![The base carrier under a LILYGO T-SIM7080G-S3 inside the white printed node case, gasket in the lid groove, brass inserts in the corners and a PG7 cable gland on the side]({{ site.baseurl }}/assets/img/hardware/node-case-white-board.webp)

All files are in [Thesada/thesada-hw](https://github.com/Thesada/thesada-hw) under CERN-OHL-P-2.0.
{{ site.baseurl }}{{ site.baseurl }}
{% include parts.md current="hardware" cta=true %}

<!-- claim: repo=thesada-hw file=README.md match="Boards are designed in EasyEDA Pro, the case in OpenSCAD\." -->
<!-- claim: repo=thesada-hw file=README.md match="^\[CERN-OHL-P-2\.0\]\(https://cern\.ch/cern-ohl\)\. SPDX-License-Identifier: CERN-OHL-P-2\.0$" -->
<!-- claim: repo=thesada-hw file=LICENSE match="^CERN Open Hardware Licence Version 2 - Permissive$" -->
