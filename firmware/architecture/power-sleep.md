---
title: Power & Sleep (AXP2101)
parent: Architecture
grand_parent: Firmware
nav_order: 4
description: "AXP2101 PMU management, battery charging config, heartbeat LED, and deep sleep with RTC memory persistence."
---

# ESP32-S3 Power & Sleep: AXP2101 PMU and Deep Sleep

## The AXP2101 on the board

<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="_pmu\.begin\(Wire1, AXP2101_SLAVE_ADDRESS, PMU_SDA, PMU_SCL\)" why="AXP2101_SLAVE_ADDRESS is 0x34 in XPowersLib" -->
<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="PMU_SDA = 15;\nstatic constexpr int PMU_SCL = 7;" -->
The AXP2101 is the power chip on the LILYGO T-SIM7080-S3. It takes USB or solar in, charges the battery and feeds the board rails. The firmware talks to it over I2C at address `0x34`, on its own bus: `Wire1`, SDA on GPIO15, SCL on GPIO7.

<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="\[.battery.\]\[.charge_ma.\]  \| 300;" -->
<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="\[.battery.\]\[.charge_v.\]   \| 4\.2f;" -->
<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="curIdx = XPOWERS_AXP2101_CHG_CUR_1000MA;" -->
<!-- claim: repo=thesada-fw file=lib/thesada-mod-powermanager/src/PowerManager.cpp match="volIdx = XPOWERS_AXP2101_CHG_VOL_4V4;" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/ups_policy.h match="PMU_SHUTDOWN_PCT = 10;" -->
<!-- claim: repo=thesada-fw file=lib/thesada-core/src/ups_policy.h match="PMU_VOFF_MV += 3000;" -->
On a build with `ENABLE_PMU` (every LILYGO build, `esp32-owb-rescue` included) the firmware writes these charge settings on every boot, once the AXP2101 answers:

| Setting | Config key | Default | What the firmware does |
|---|---|---|---|
| Charge current | `battery.charge_ma` | 300 mA | Rounds up to the next AXP2101 step, 0 to 1000 mA |
| Charge voltage | `battery.charge_v` | 4.2 V | Rounds up to 4.0, 4.1, 4.2, 4.35 or 4.4 V |
| Low-battery shutdown | fixed | 10 % | The fuel gauge flags it, the firmware flushes MQTT and powers off |
| System power-down | fixed | 3000 mV | The chip powers off when the system rail drops below this |

With the defaults, the charge part of `PowerManager::begin()` comes down to this:

```cpp
Wire1.begin(15, 7);                               // SDA, SCL
_pmu.begin(Wire1, AXP2101_SLAVE_ADDRESS, 15, 7);  // 0x34
_pmu.enableCellbatteryCharge();
_pmu.setChargerConstantCurr(XPOWERS_AXP2101_CHG_CUR_300MA);
_pmu.setChargeTargetVoltage(XPOWERS_AXP2101_CHG_VOL_4V2);
```

## Power Manager (PowerManager)

`PowerManager` manages the AXP2101 PMU on every boot - VBUS power acceptance, battery charging, ADC enable. Requires `ENABLE_PMU` in `src/thesada_config.h`. The bare and carrier ESP32-S3 builds, which have no AXP2101, leave it out.

**PMU init - runs unconditionally on every boot:**

| Setting | Value | Reason |
|---|---|---|
| `setVbusVoltageLimit` | 4.36V | Accept power from a dumb USB charger (no data lines / D+D- handshake) |
| `setVbusCurrentLimit` | 1500mA | Allow sufficient input current from wall adapter or solar |
| `disableTSPinMeasure` | - | TS pin (battery temp sensor) is not connected - floating pin causes the PMU to block charging |
| `enableCellbatteryCharge` | - | Explicitly enable the main battery charger circuit |
| `enableBattVoltageMeasure` | - | Required for voltage and percent readings |
| `enableVbusVoltageMeasure` | - | Required for VBUS voltage reading |
| `enableSystemVoltageMeasure` | - | Required for system rail voltage reading |
| `enableBattDetection` | - | Required for `isBatteryConnect()` |

> **Note:** Without `setVbusVoltageLimit` and `setVbusCurrentLimit`, the board will not power on from a wall adapter - only from a PC or powered hub (which negotiate current via USB data lines). This is AXP2101 default behaviour.

> **Note:** `enableCellbatteryCharge()` must be called explicitly. The charger is not auto-enabled after PMU init.

**Battery getters (used by BatteryModule and Shell):**

| Method | Returns |
|---|---|
| `PowerManager::isPmuOk()` | `bool` - PMU I2C init succeeded |
| `PowerManager::isBatteryPresent()` | `bool` - battery connected |
| `PowerManager::getVoltage()` | `float` - battery voltage in V |
| `PowerManager::getPercent()` | `int` - state of charge 0-100, or -1 |
| `PowerManager::isCharging()` | `bool` - charger circuit active |

## Heartbeat LED (HeartbeatLED - core)

The heartbeat LED is always available (core, not a module). It supports two backends:

- **AXP2101 CHGLED** - used automatically when `ENABLE_PMU` is active and PMU init succeeds
- **GPIO pin** - used when PMU is unavailable. Set `heartbeat_pin` in config.json. Negative value = active-low (e.g. `-2` = GPIO2, active low)

| `heartbeat_s` | `heartbeat_pin` | `charging_led` | Behaviour |
|---|---|---|---|
| `>= 5` | any | any | Heartbeat pulse every N seconds (AXP2101 or GPIO) |
| `-1` | any | `true` (default) | AXP2101: hardware charge indicator. GPIO: off |
| `-1` | any | `false` | Always off |

**Pin convention:** positive = active high, negative = active low. `"heartbeat_pin": -2` means GPIO2 where LOW = LED on.

```json
"device": {
  "name":         "thesada-node",
  "heartbeat_s":  5,
  "heartbeat_pin": -2,
  "charging_led": true
}
```

**Implementation:** `HeartbeatLED` lives in `lib/thesada-core/src/HeartbeatLED.cpp` (always compiled). `PowerManager` opens `Wire1` (SDA=15, SCL=7) for the AXP2101, independent of `Wire` (I2C bus 0, used by ADS1115). HeartbeatLED calls `PowerManager` when the PMU is up, and a GPIO pin otherwise. No RTOS tasks or timers. LED state is managed in `loop()`.

Reference: [Xinyuan-LilyGO/LilyGo-T-SIM7080G](https://github.com/Xinyuan-LilyGO/LilyGo-T-SIM7080G) examples (MIT licence).

---

## Deep Sleep (SleepManager)

```mermaid
stateDiagram-v2
    [*] --> Boot: power on / wake
    Boot --> Awake: setup() complete
    Awake --> Publish: sensor read
    Publish --> OTACheck: periodic / MQTT trigger
    OTACheck --> Awake: no update
    OTACheck --> Flash: update available
    Flash --> Boot: reboot
    Awake --> Shutdown: wake_s expired
    Shutdown --> Sleep: MQTT flush, LWT, WiFi off
    Sleep --> Boot: sleep_s timer fires

    note right of Sleep: RTC memory persists boot count + OTA time
```

`SleepManager` orchestrates a wake/sleep cycle for battery-powered deployments. When enabled, the device stays awake for `wake_s` seconds (takes readings, publishes to MQTT, handles OTA), then enters ESP32 deep sleep for `sleep_s` seconds. Deep sleep resets the CPU - on wake, the full boot sequence runs from `setup()`.

**Config:**
```json
"sleep": {
  "enabled": false,
  "sleep_s": 300,
  "wake_s":  30
}
```

<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/SleepManager.cpp match="if \(sleepS < 10\)  sleepS = 10;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/SleepManager.h match="static uint64_t _sleepUs;" why="sleep_s past 4294 s no longer wraps the 32-bit microsecond count" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/sleep_policy.h match="SLEEP_WAKE_S_MIN = 10;\nconstexpr uint32_t SLEEP_WAKE_S_MAX = 86400;" -->
<!-- claim: repo=thesada-fw ref=dev file=lib/thesada-core/src/SleepManager.cpp match="sleep\.wake_clamped wake_s=%lu max=%lu" -->
- `sleep_s` minimum: 10 seconds. Longer sleeps are kept whole, the timer counts 64-bit microseconds.
- `wake_s` is held to 10 seconds .. 1 day (86400 s). A larger value is cut to 1 day and logs `sleep.wake_clamped`, and the `sleep` command shows the window actually applied.
- Default: disabled (continuous operation)

**RTC memory** (persists across deep sleep, cleared on power cycle):
- `bootCount` - increments on every wake
- `lastOtaCheck` - UTC epoch of last OTA manifest check

**OTA awareness:** When sleep is enabled, `OTAUpdate` uses wall clock time (NTP) + the RTC-persisted last check time instead of `millis()` (which resets on every wake). OTA only checks when the configured interval has actually elapsed in real time.

**Graceful shutdown sequence:**
1. Publish `"sleeping"` to `<prefix>/status` via MQTT
2. Flush MQTT queue (20 iterations x 50ms)
3. Disconnect WiFi
4. Configure RTC timer wake source
5. Enter `esp_deep_sleep_start()`

**Shell command:**
```
sleep
  Sleep: enabled  boot #6
    wake 30s  sleep 300s
    last OTA check: 1774306670
```
