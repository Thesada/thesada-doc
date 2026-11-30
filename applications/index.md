---
title: Applications
nav_order: 6
description: "What Thesada is set up to watch: the outdoor wood boiler monitor, the indoor SHT31 monitor and the well pump monitor. Wiring, BOM, and configuration for each."
has_children: true
---

# Applications

{% include parts.md current="applications" %}

An application is one use of the shared [hardware]({{ site.baseurl }}/hardware/) and [firmware]({{ site.baseurl }}/firmware/): which probes and clamps go where, and which alert rules watch them. Each adds its sensors and rules on top of the firmware rather than forking it, so the pages double as worked references for building your own.

| Module | Watches | Where it stands |
|---|---|---|
| [OWB Monitor]({{ site.baseurl }}/applications/owb-monitor/owb-index.html) | Outdoor wood boiler: supply and return temperatures on two loops, the current of both pumps, alerts when the boiler needs attention | Running on our boiler |
| [SHT31 Monitor]({{ site.baseurl }}/applications/sht31-monitor/sht31-index.html) | Indoor temperature and humidity, for rooms and sheltered spots | Running |
| [Well Pump Monitor]({{ site.baseurl }}/applications/well-pump/) | Short cycling, running dry, a stopped pump, tank pressure and a freezing pump house | On the bench, not in the field yet |

<!-- claim: repo=thesada-fw file=README.md match="Currently deployed on an outdoor wood boiler, reporting temperature, pump current and battery, plus indoor climate on a second sensor\." -->

Each page has the wiring, the parts list and the config. Alerts reach you through the [web app]({{ site.baseurl }}/app/) by email, Telegram or webhook, or through your own Home Assistant.

{% include parts.md current="applications" cta=true %}
