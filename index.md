---
layout: home
title: Thesada
nav_order: 1
description: "Alerts on your phone when the wood boiler goes out, the well pump quits or the stock waterer freezes. Open hardware, firmware and app, running on our own boiler."
---

# Know when the boiler, the pump or the waterer quits

{: .home-lead }
Thesada is a monitoring node for farms and acreages. It sits on the equipment, watches temperatures and pump current, and sends an alert to your phone when something stops working. Over Wi-Fi, or over LTE-M cellular where the yard Wi-Fi does not reach.

[Join the waitlist](mailto:iot@hit-con.ca?subject=Waitlist%2C%20node%20kit){: .btn .btn-primary .mr-2 }
[How it fits together]({{ site.baseurl }}/overview.html){: .btn }

---

## The problem

Equipment on a rural property fails quietly, and usually on the coldest night.

| What fails | What it costs when nobody hears |
|---|---|
| A stock waterer heater trips its breaker or burns out | The bowl freezes overnight, and the cattle go without water until someone drives out to check |
| A well pump short cycles on a waterlogged tank, or runs dry | A worn out or burnt pump motor, found when the tap stops. A pump house below zero bursts a line |
| An outdoor wood boiler goes out, or its circulation pump stops | The house and barn loops cool down, and in a cold snap the lines freeze |

We know the last one first hand. In November 2026 our own boiler node went quiet during a site power outage: its battery ran flat and it did not start again on its own when the power came back. The app raised an offline alert, but nobody was subscribed to it, so it took three days to notice. Pairing a device now subscribes its owner to alerts, but only when the tenant has no alert subscription yet. If one already covers another device, pairing adds none, so check alert coverage for each device. The dashboard shows a banner while the tenant has no one to alert. Staying up on battery through a power cut is on the bench.

<!-- claim: repo=thesada-app file=pkg/service/alert_rules.go match="const AbsenceWindow = 15 \* time\.Minute" why="offline alert after 15 minutes" -->
<!-- claim: repo=thesada-app file=pkg/service/alert_default.go match="func ensureTenantSubscriptionTx" why="default subscription on pairing" -->
<!-- claim: repo=thesada-app file=pkg/web/templates/layout.html match="Nobody gets alerts for this tenant\." why="banner while nobody is subscribed" -->

---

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

The applications so far: the [outdoor wood boiler monitor]({{ site.baseurl }}/modules/owb-monitor/owb-index.html), an [indoor temperature and humidity monitor]({{ site.baseurl }}/modules/sht31-monitor/sht31-index.html) and the [well pump monitor]({{ site.baseurl }}/modules/well-pump/), which is still on the bench.

---

## Built, running, checked

Each row comes from the code, the board files or a page that shows it. Claims about what the code, firmware or boards do carry an anchor into their source repository, and on every change a check flags an anchored claim whose source pattern no longer matches. Statements that something is missing, like the water level row under the limits, have no anchor, so nothing flags them if that changes.

![The base carrier under a LILYGO T-SIM7080G-S3 inside the white printed node case, gasket in the lid groove, brass inserts in the corners and a PG7 cable gland on the side]({{ site.baseurl }}/assets/img/hardware/node-case-white-board.jpg)

| | Where to check |
|---|---|
| **On our own boiler** | The [OWB monitor]({{ site.baseurl }}/modules/owb-monitor/owb-index.html) node runs on our own outdoor wood boiler: supply and return on two loops and the current of both pumps. It was the node that went quiet for three days in the November outage above, and riding out a power cut on battery is still on the bench |
| **A fabricated board** | The [base carrier]({{ site.baseurl }}/hardware/base-carrier.html) v0.1 came back from the fab, was assembled and tested. Testing found one part that did not belong, and it was removed by hand. v0.2 is that fix in the design, not fabricated yet. Its Gerbers, BOM and pick-and-place are ready to order |
| **A sealed, printed case** | The [node case]({{ site.baseurl }}/hardware/node-case.html): a gasket in a lid groove, screws into brass inserts outside the seal, cable glands for the probes. Two printed so far |
| **Updates that do not strand it** | The node pulls an update, checks its SHA256 before applying it, and falls back to the previous image after three crash resets. A failed download leaves the running image untouched |
| **Its own certificate** | The app runs a certificate authority and gives each node its own client certificate for mutual TLS to the broker |
| **Every change gated** | Firmware: native unit tests, Lua tests, a coverage floor, cppcheck and clang-tidy. App: lint, unit and database integration tests, an 80 % coverage floor on the security packages, govulncheck and gosec. Case: every variant renders, overhangs checked, STLs match the source |
| **Open** | Firmware GPL-3.0, app AGPL-3.0, hardware CERN-OHL-P-2.0, these docs CC BY-NC-SA 4.0 |

<!-- claim: repo=thesada-fw file=README.md match="Currently deployed on an outdoor wood boiler, reporting temperature, pump current and battery" -->
<!-- claim: repo=thesada-hw file=README.md match="v0\.1 came back from the fab, was assembled and tested, and dropped one part\nthat did not belong \(D2\)\. v0\.2 is that fix and the revision to build\." -->
<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) came back from the fab" value=v0.1 why="the revision that was fabricated" -->
<!-- claim: repo=thesada-hw file=README.md match="(v0\.\d) is that fix and the revision to build" value=v0.2 why="the revision that is design only" -->
<!-- claim: repo=thesada-hw file=README.md match="a 4-layer Gerber and drill set ready to order" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="A printed, gasket-sealed wall case for a thesada node" -->
<!-- claim: repo=thesada-fw file=README.md match="Or pull: JSON manifest, SHA256 checked before it is applied" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/ota_health_policy.h match="#define OTA_HEALTH_CRASH_LIMIT 3u" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/OTAUpdate.cpp match="sha256" -->
<!-- claim: repo=thesada-app file=pkg/service/certificate.go match="signed by the app's internal CA" -->
<!-- claim: repo=thesada-app file=pkg/service/certificate.go match="CertificateService manages X\.509 client certificates for device mTLS" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/MQTTClient.h match="static bool storeClientCert\(const char\* certPEM, const char\* keyPEM\);" -->
<!-- claim: repo=thesada-fw file=.github/workflows/ci.yml match="run: make test-native" -->
<!-- claim: repo=thesada-fw file=.github/workflows/ci.yml match="run: make test-lua" -->
<!-- claim: repo=thesada-fw file=.github/workflows/ci.yml match="run: make coverage" -->
<!-- claim: repo=thesada-fw file=.github/workflows/ci.yml match="name: Install PlatformIO, cppcheck, clang-tidy" -->
<!-- claim: repo=thesada-app file=.github/workflows/ci.yml match="run: make test-integration" -->
<!-- claim: repo=thesada-app file=.github/workflows/ci.yml match="Security-package coverage gate \(>= 80%\)" -->
<!-- claim: repo=thesada-app file=.github/workflows/ci.yml match="run: make sec-vuln" -->
<!-- claim: repo=thesada-app file=.github/workflows/ci.yml match="run: make sec-static" -->
<!-- claim: repo=thesada-hw file=Makefile match="^test: lint selftest render overhang fresh" -->
<!-- claim: repo=thesada-fw file=LICENSE match="GNU GENERAL PUBLIC LICENSE\n\s+Version 3" -->
<!-- claim: repo=thesada-app file=LICENSE match="GNU AFFERO GENERAL PUBLIC LICENSE\n\s+Version 3" -->
<!-- claim: repo=thesada-hw file=LICENSE match="^CERN Open Hardware Licence Version 2 - Permissive$" -->

---

## What it does not do yet

We would rather you hear this from us than find it out in January.

| | Today |
|---|---|
| **No kit to order yet** | No price and no ship date. The waitlist tells us whether to build it |
| **LTE-M is not everywhere** | Cellular needs LTE-M coverage at the spot. We check that before a setup |
| **No power cut alert yet** | An alert when the node drops to battery, and a slow sleep mode to ride out the outage, are on the bench |
| **Well pump on the bench** | The [well pump monitor]({{ site.baseurl }}/modules/well-pump/) is designed and on the bench, not in the field |
| **No signed firmware** | The SHA256 check proves an update arrived intact, not who built it. Secure boot is off |
| **No water level** | Nothing measures water level today |

<!-- claim: repo=thesada-fw file=README.md match="\*\*No firmware signing\.\*\* The SHA256 check proves the download arrived intact, not that it came from me\." -->
<!-- claim: repo=thesada-fw file=README.md match="Secure boot is off\." -->

---

## Next step

- **Join the waitlist for the node kit.** We write when it can be ordered. [iot@hit-con.ca](mailto:iot@hit-con.ca?subject=Waitlist%2C%20node%20kit)
- **Need it sooner?** Custom setups on the same firmware, priced by the hour. Tell us what you want to watch and where: [iot@hit-con.ca](mailto:iot@hit-con.ca?subject=Custom%20monitoring)
- **Want to see how it is built first?** [How Thesada fits together]({{ site.baseurl }}/overview.html), then the [hardware]({{ site.baseurl }}/hardware/), [firmware]({{ site.baseurl }}/firmware/) and [web app]({{ site.baseurl }}/app/).

---

## Building your own product on it

The firmware is a modular ESP32 framework, and the boiler monitor is one module on it. OTA with rollback, telemetry, runtime config, MQTT over TLS, cellular fallback, a remote shell and a Lua runtime come with the core, so a new product is a module rather than a fork.

- [Getting started]({{ site.baseurl }}/getting-started.html) - flash a board and publish in 30 minutes
- [Build your first module]({{ site.baseurl }}/tutorials/first-module.html) - a sensor of your own, on MQTT, with a Lua rule reacting to it
- [Why this way]({{ site.baseurl }}/firmware/architecture/why-this-way.html) - the design decisions, as opinions
- [Examples]({{ site.baseurl }}/examples/) - the starter modules, walked through
- Source on GitHub: [firmware](https://github.com/Thesada/thesada-fw), [app](https://github.com/Thesada/thesada-app), [hardware](https://github.com/Thesada/thesada-hw), [these docs](https://github.com/Thesada/thesada-doc)
