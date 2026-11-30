---
title: The problem and what it does
parent: About
nav_order: 1
description: "Equipment on a rural property fails quietly. What a Thesada node watches, how it tells you, and how it reaches you."
---

# The problem and what it does

{% include parts.md current="about" %}

## The problem

Equipment on a rural property fails quietly, and usually on the coldest night.

| What fails | What it costs when nobody hears |
|---|---|
| A stock waterer heater trips its breaker or burns out | The bowl freezes overnight, and the cattle go without water until someone drives out to check |
| A well pump short cycles on a waterlogged tank, or runs dry | A worn out or burnt pump motor, found when the tap stops. A pump house below zero bursts a line |
| An outdoor wood boiler goes out, or its circulation pump stops | The house and barn loops cool down, and in a cold snap the lines freeze |

## What it does

| | What it does |
|---|---|
| **Watches** | Water and pipe temperature with waterproof probes, whether a pump or heater runs with a current clamp on one wire, and its own battery |
| **Tells you** | Telegram, email, a webhook or your own Home Assistant. A rule fires when a reading stays past its limit, then waits before it repeats, so one odd reading does not wake you |
| **Reaches you** | Wi-Fi where there is Wi-Fi. When none answers, LTE-M cellular takes over |
| **Notices silence** | The app raises an offline alert when a node has not reported for 15 minutes |

<!-- claim: repo=thesada-app file=pkg/alerts/alerts.go match="Package alerts fans device alerts out to email, Telegram, and webhook subscribers\." -->
<!-- claim: repo=thesada-fw file=README.md match="Sustain counters, so a single bad reading does not page you\. Cooldowns" -->
<!-- claim: repo=thesada-fw file=README.md match="When none of them answer, LTE-M/NB-IoT takes over\." -->
<!-- claim: repo=thesada-fw file=README.md match="Home Assistant auto-discovery, per sensor" -->
<!-- claim: repo=thesada-app file=pkg/service/alert_rules.go match="const AbsenceWindow = 15 \* time\.Minute" why="offline alert after 15 minutes" -->

The applications so far: the [outdoor wood boiler monitor]({{ site.baseurl }}/applications/owb-monitor/owb-index.html), an [indoor temperature and humidity monitor]({{ site.baseurl }}/applications/sht31-monitor/sht31-index.html) and the [well pump monitor]({{ site.baseurl }}/applications/well-pump/), which is still on the bench.

{% include parts.md current="about" cta=true %}
