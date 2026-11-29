---
title: Design stage
parent: Hardware
nav_order: 3
description: "Thesada boards that exist only as designs and were never built: the LoRa carrier, the standalone node v2 and the planned add-on modules."
---

# Design stage

**None of the boards on this page has been built.** They are designs at different stages, kept for where the hardware is going. Their files are not in the [public repository](https://github.com/Thesada/thesada-hw). The board that exists is the [base carrier v0.2]({{ site.baseurl }}/hardware/base-carrier.html).

---

## LoRa carrier

<span class="label label-red">Not built</span> <span class="label label-yellow">Superseded</span>

The June 2026 revision of the carrier, kept for history. It was larger than the board that got made: 4 CT channels on 2x ADS1115, LoRa on the 1-Wire sheet and 16-pin headers only. The [base carrier v0.2]({{ site.baseurl }}/hardware/base-carrier.html) replaced it with 2 CT channels, one ADS1115, no LoRa and sockets for both the LILYGO and the Freenove.

---

## Node v2

<span class="label label-red">Not built</span> <span class="label label-yellow">Design package only</span>

A standalone node that would replace the LILYGO, with the sensor front end on the same board: an ESP32-S3-WROOM-1U, a BQ25895 charger with solar input, 2x ADS1115, an E22 LoRa module at 915 MHz and an onboard DS18B20. It exists as a specification, a BOM and block diagrams. There is no schematic and no layout, and it was never fabricated.

---

## Add-on modules

<span class="label label-red">Not built</span> <span class="label label-yellow">Planned</span>

Boards that would stack onto node v2: a 2-channel CT clamp module, a 4-channel version and a LoRa module. No schematics exist. The 2-channel CT front end is on the base carrier today.
