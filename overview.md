---
title: How it fits together
nav_order: 2
description: "How Thesada fits together: the probes and the base carrier board, the firmware on the ESP32, the web app that stores readings and sends alerts, and where each part stands today."
---

# How Thesada fits together

{% include parts.md current="overview" %}

```mermaid
flowchart TD
  P[Probes and clamps on the equipment] --> C[Base carrier board]
  C --> E[ESP32 board running the firmware]
  E -- "Wi-Fi or LTE-M, MQTT over TLS" --> B((MQTT broker))
  B --> A[Web app]
  B -. optional .-> H[Your Home Assistant]
  A -- "email, Telegram, webhook" --> Y[Your phone]
```

| Part | What it does |
|---|---|
| [Hardware]({{ site.baseurl }}/hardware/) | Sits on the equipment and measures |
| [Firmware]({{ site.baseurl }}/firmware/) | Reads the sensors and runs the alert rules |
| [Web app]({{ site.baseurl }}/app/) | Shows the readings and sends alerts to your phone |
| [Applications]({{ site.baseurl }}/applications/) | Boiler, room temperature, well pump |

Each part is open source and works without the others.
{{ site.baseurl }}{{ site.baseurl }}
{% include parts.md current="overview" cta=true %}

<!-- claim: repo=thesada-app file=pkg/alerts/alerts.go match="Package alerts fans device alerts out to email, Telegram, and webhook subscribers\." -->
<!-- claim: repo=thesada-fw file=README.md match="Home Assistant auto-discovery, per sensor" -->
