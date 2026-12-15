---
title: OWB Monitor
parent: Applications
nav_order: 2
has_children: true
description: "Outdoor wood boiler monitoring - supply/return temperatures, pump current, Telegram alerts."
---

# OWB Monitor

{% include parts.md current="applications" %}

A hydronic woodboiler monitoring node built on the LILYGO T-SIM7080-S3 and four DS18B20 temperature sensors. Monitors supply and return temperatures on two loops, pump current draw on each loop, and sends alerts through the web app, with Telegram and Home Assistant as options.

![OWB monitor node overview]({{ site.baseurl }}/assets/img/modules/owb-monitor/module-overview.webp)

---

## Hardware

- LILYGO T-SIM7080-S3 (ESP32-S3 + SIM7080G cellular)
- DS18B20 waterproof temperature probes x 4
- SCT-013-030 current transformer clamps x 2
- ADS1115 16-bit ADC

The board, ADS1115, and wiring all fit inside a standard IP65 enclosure. Sensor cables enter through PG7 and PG9 cable glands.

This is the prototype build, with an ADS1115 breakout. The [base carrier]({{ site.baseurl }}/hardware/base-carrier.html) puts the ADS1115, the CT jacks and a protected 1-Wire bus on one board under the LILYGO, and the printed [node case]({{ site.baseurl }}/hardware/node-case.html) is made for that stack. See [Hardware]({{ site.baseurl }}/hardware/).

![OWB monitor node closeup]({{ site.baseurl }}/assets/img/modules/owb-monitor/module-closeup.png)

---

## System diagram

```mermaid
flowchart TD
  T["4x DS18B20 probes<br/>supply and return, house and barn loop"] -- 1-Wire --> N
  CT["2x SCT-013-030 clamps<br/>house pump, barn pump"] --> ADC[ADS1115 ADC]
  ADC -- I2C --> N["LILYGO T-SIM7080G-S3<br/>running thesada-fw"]
  BAT[18650 cell on the AXP2101 charger] --> N
  N -- "Wi-Fi, MQTT over TLS" --> B((MQTT broker))
  N -. "LTE-M fallback when Wi-Fi drops" .-> B
  B --> A[Web app]
  B -. optional .-> H[Your Home Assistant]
  N -. "optional, direct" .-> TG[Telegram chats and webhook]
  A -- "email, Telegram, webhook" --> Y[Your phone]
```

Four DS18B20 probes on the 1-Wire bus measure supply and return temperatures on both hydronic loops. Two SCT-013-030 clamps feed the ADS1115 ADC for pump current. The firmware publishes every reading and every alert over MQTT with TLS. When Wi-Fi drops, the SIM7080G modem connects to the same broker over LTE-M, with TLS. The [web app]({{ site.baseurl }}/app/) stores the readings and sends the alerts. Home Assistant and the direct Telegram and webhook path from the node are optional. See [Alerts]({{ site.baseurl }}/firmware/architecture/alerts.html) and [Connectivity]({{ site.baseurl }}/firmware/architecture/connectivity.html).

---

## What it measures

- Supply and return temperature - house loop
- Supply and return temperature - barn loop
- AC current draw - house loop pump
- AC current draw - barn loop pump

**Collection interval:** 60s (temperature), 60s (current)

---

## Enclosure

The node sits in an IP65 junction box mounted near the boiler. The LTE antenna is stuck to the inside of the enclosure wall for cellular fallback when WiFi is unavailable.

![OWB monitor in enclosure with LTE antenna]({{ site.baseurl }}/assets/img/modules/owb-monitor/module-in-enclosure.webp)

Cable glands (PG7 for temperature sensor wires, PG9 for current clamps) keep the enclosure sealed while allowing cable entry.

![PG7/PG9 cable glands detail]({{ site.baseurl }}/assets/img/modules/owb-monitor/cable-glands-detail.png)

---

## Alerts

- Supply temperature below 55C - boiler going out or not heating
- Supply/return delta below 5C - possible flow or pump issue
- Pump current close to zero during heating hours - pump failure

{% include parts.md current="applications" cta=true %}
