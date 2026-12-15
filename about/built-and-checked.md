---
title: Built, running, checked
parent: About
nav_order: 2
description: "What runs today and where to check it: our own boiler, a fabricated board, a sealed case, safe updates, per-node certificates and gated changes."
---

# Built, running, checked

{% include parts.md current="about" %}

Each row comes from the code, the board files or a page that shows it. Claims about what the code, firmware or boards do carry an anchor into their source repository, and on every docs pull request and every push to main a check flags an anchored claim whose source pattern no longer matches. Statements that something is missing, like the water level row under [what it does not do yet]({{ site.baseurl }}/about/limits.html), have no anchor, so nothing flags them if that changes.

| | Where to check |
|---|---|
| **On our own boiler** | The [OWB monitor]({{ site.baseurl }}/applications/owb-monitor/owb-index.html) node runs on our own outdoor wood boiler: supply and return on two loops and the current of both pumps. Riding out a power cut on battery is still on the bench |
| **A fabricated board** | The [base carrier]({{ site.baseurl }}/hardware/base-carrier.html) v0.1 came back from the fab, was assembled and tested. Testing found one part that did not belong, and it was removed by hand. v0.2 is that fix in the design, not fabricated yet. Its Gerbers, BOM and pick-and-place are ready to order |
| **A sealed, printed case** | The [node case]({{ site.baseurl }}/hardware/node-case.html): a gasket in a lid groove, screws into brass inserts outside the seal, cable glands for the probes. Two printed so far |
| **Updates that do not strand it** | The node pulls an update, checks its SHA256 before applying it, and falls back to the previous image after three crash resets. A failed download leaves the running image untouched |
| **Its own certificate** | The app runs a certificate authority and gives each node its own client certificate for mutual TLS to the broker |
| **Every change gated** | Firmware: native unit tests, Lua tests, a coverage floor, cppcheck and clang-tidy. App: lint, unit and database integration tests, an 80 % coverage floor on the security packages, govulncheck and gosec. Case: every variant renders, overhangs checked, STLs match the source |
| **Open** | Firmware GPL-3.0-only, app AGPL-3.0-only, hardware CERN-OHL-P-2.0, these docs CC-BY-NC-SA-4.0. Details on the [License]({{ site.baseurl }}/legal/license.html) page |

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

{% include parts.md current="about" cta=true %}
