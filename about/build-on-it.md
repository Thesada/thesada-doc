---
title: Building your own product on it
parent: About
nav_order: 4
description: "The firmware is a modular ESP32 framework. Where to start building a product of your own on it."
---

# Building your own product on it

{% include parts.md current="about" %}

The firmware is a modular ESP32 framework, and the boiler monitor is one module on it. OTA with rollback, telemetry, runtime config, MQTT over TLS and a remote shell come with the core. Cellular fallback and the Lua runtime are options that depend on the board and the build. A new product is a module rather than a fork.

- [Getting started]({{ site.baseurl }}/getting-started.html) - flash a board and publish in 30 minutes
- [Build your first module]({{ site.baseurl }}/tutorials/first-module.html) - a sensor of your own, on MQTT, with a Lua rule reacting to it
- [Why this way]({{ site.baseurl }}/firmware/architecture/why-this-way.html) - the design decisions, as opinions
- [Examples]({{ site.baseurl }}/examples/) - the starter modules, walked through
- Source on GitHub: [firmware](https://github.com/Thesada/thesada-fw), [app](https://github.com/Thesada/thesada-app), [hardware](https://github.com/Thesada/thesada-hw), [these docs](https://github.com/Thesada/thesada-doc)

{% include parts.md current="about" cta=true %}
