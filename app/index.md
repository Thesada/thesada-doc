---
title: Web App
nav_order: 5
has_children: true
description: "thesada-app - the web application for managing devices: tenants, telemetry, alerts, config management, and the /api/v1 surface."
---

# Web App

{% include parts.md current="app" %}

The Thesada web application is where the readings from the [firmware]({{ site.baseurl }}/firmware/) land. It manages devices, tenants, telemetry, and alerts, sends the alerts by email, Telegram or webhook, raises an offline alert when a node goes quiet, and serves the `/api/v1` surface used by client apps. This section documents its architecture, configuration, the admin interface, deployment, and the API.

---

## Quick links

| | |
|---|---|
| [Architecture]({{ site.baseurl }}/app/architecture.html) | System overview, data flow, components, where state lives |
| [Config Management]({{ site.baseurl }}/app/config.html) | Drift detection and version history of device config and scripts |
| [Admin UI]({{ site.baseurl }}/app/admin.html) | Web interface walkthrough and permission scopes |
| [Deployment]({{ site.baseurl }}/app/deploy.html) | Self-host: binary or Docker Compose, migrations, configuration |
| [API (`/api/v1`)]({{ site.baseurl }}/app/api.html) | Auth, endpoints, request/response shapes |

---

## Screenshots

The app follows the device colour scheme, light or dark. These shots show demo data, not a real deployment.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{{ site.baseurl }}/assets/img/app/app-devices-dark.png">
  <img src="{{ site.baseurl }}/assets/img/app/app-devices-light.png" alt="The device list with live and offline nodes" width="1280">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{{ site.baseurl }}/assets/img/app/app-device-dark.png">
  <img src="{{ site.baseurl }}/assets/img/app/app-device-light.png" alt="A device page with the history chart, latest sensors and recent alerts" width="1280">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{{ site.baseurl }}/assets/img/app/app-alerts-dark.png">
  <img src="{{ site.baseurl }}/assets/img/app/app-alerts-light.png" alt="The alerts list and trend rules" width="1280">
</picture>

