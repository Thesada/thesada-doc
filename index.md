---
layout: home
title: Thesada
nav_order: 1
description: "Alerts on your phone when the wood boiler goes out, the well pump quits or the stock waterer freezes. Open hardware, firmware and app, running on our own boiler."
---

# Know when the boiler, the pump or the waterer quits

{: .home-lead }
Thesada is a small monitoring node for farms and acreages. It watches temperatures and pumps on your equipment. When something stops, it sends an alert to your phone.

[Get it monitored for you](https://hit-con.ca/monitoring/){: .btn .btn-primary }

![The base carrier under a LILYGO T-SIM7080G-S3 inside the white printed node case, gasket in the lid groove, brass inserts in the corners and a PG7 cable gland on the side]({{ site.baseurl }}/assets/img/hardware/node-case-white-board.webp){: width="800" height="534" fetchpriority="high"}

---

## It watches

Waterproof probes read water and pipe temperature. A current clamp on one wire shows if a pump or heater runs.

![The boiler node laid out on a bench: the board, two blue current clamps, four temperature probes and the power supply]({{ site.baseurl }}/assets/img/modules/owb-monitor/module-overview.webp){: width="800" height="600" loading="lazy"}

---

## It tells you

Telegram, email, a webhook or Home Assistant. One odd reading does not wake you.

<!-- claim: repo=thesada-app file=pkg/alerts/alerts.go match="Package alerts fans device alerts out to email, Telegram, and webhook subscribers\." -->
<!-- claim: repo=thesada-fw file=README.md match="Home Assistant auto-discovery, per sensor" -->
<!-- claim: repo=thesada-fw file=README.md match="Sustain counters, so a single bad reading does not page you\. Cooldowns" -->

![The alerts page of the Thesada web app]({{ site.baseurl }}/assets/img/app/app-alerts-light.png){: width="1280" height="800" loading="lazy"}

---

## It keeps reporting

Wi-Fi where there is Wi-Fi, LTE-M cellular where there is none. If a node goes quiet for 15 minutes, you get an alert.

<!-- claim: repo=thesada-fw file=README.md match="When none of them answer, LTE-M/NB-IoT takes over\." -->
<!-- claim: repo=thesada-app file=pkg/service/alert_rules.go match="const AbsenceWindow = 15 \* time\.Minute" why="offline alert after 15 minutes" -->

![The boiler node in its box, with the LTE antenna on the inside of the wall and cable glands on the side]({{ site.baseurl }}/assets/img/modules/owb-monitor/module-in-enclosure.webp){: width="800" height="600" loading="lazy"}

---

**More:** [The problem]({{ site.baseurl }}/about/problem.html) · [Built and checked]({{ site.baseurl }}/about/built-and-checked.html) · [What it does not do yet]({{ site.baseurl }}/about/limits.html) · [Build your own]({{ site.baseurl }}/about/build-on-it.html)

{: .home-strip }
Latest firmware: [releases on GitHub](https://github.com/Thesada/thesada-fw/releases/latest) · Open source: firmware GPL-3.0, app AGPL-3.0, hardware CERN-OHL-P-2.0, docs CC BY-NC-SA 4.0
