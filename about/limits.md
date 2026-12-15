---
title: What it does not do yet
parent: About
nav_order: 3
description: "The limits of Thesada today: no kit to order, LTE-M coverage, no power cut alert, the well pump on the bench, no signed firmware, no water level."
---

# What it does not do yet

{% include parts.md current="about" %}

| | Today |
|---|---|
| **No kit to order yet** | No price and no ship date. Thesada sells nothing here. If you want your equipment watched now, [hit-con.ca/monitoring](https://hit-con.ca/monitoring/) is where that starts |
| **LTE-M is not everywhere** | Cellular needs LTE-M coverage at the spot. We check that before a setup |
| **No power cut alert yet** | An alert when the node drops to battery, and a slow sleep mode to ride out the outage, are on the bench |
| **Well pump on the bench** | The [well pump monitor]({{ site.baseurl }}/applications/well-pump/) is designed and on the bench, not in the field |
| **Firmware signing off by default** | The Ed25519 manifest check is in the firmware, but builds ship without keys. Until a build adds them, the SHA256 check proves an update arrived intact, not who built it. Secure boot is off |
| **No water level** | Nothing measures water level today |

<!-- claim: repo=thesada-fw file=README.md match="\*\*Firmware signing is off until a build adds release keys\.\*\*" -->
<!-- claim: repo=thesada-fw file=README.md match="Secure boot is off\." -->

{% include parts.md current="about" cta=true %}
