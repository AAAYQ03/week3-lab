# Component C.3 — Design Decision Log

## Decision: USB serial as the ESP32 → laptop transport

| Field | Entry |
|---|---|
| **Decision** | Stream sensor readings over USB serial as a CSV line per sample at 115200 baud |
| **Alternatives considered** | (a) WiFi HTTP — ESP32 POSTs JSON to a Flask/FastAPI endpoint on the laptop. (b) WiFi MQTT — ESP32 publishes to a broker (Mosquitto) and the dashboard subscribes. (c) BLE notify characteristic. |
| **Why you chose this** | (1) The lab is conducted at a single bench with the laptop physically tethered to the ESP32, so a network round-trip adds latency and complexity for zero benefit. (2) USB serial gives "pipe debuggability" — `screen /dev/tty.usbmodem1101 115200` exposes the exact bytes the dashboard parses, which is what makes the Component D pipeline-integrity check trivial. (3) Power and data share the same cable, so there is one fewer thing to forget. (4) `pyserial` is one dependency vs. a broker plus auth plus topic naming. |
| **Trade-off** | We lose multi-tenancy and physical mobility. Two students cannot share one ESP32 the way they could with MQTT, and the sensor must be at arm's length of the laptop. We also lose buffering: if the dashboard is closed, no readings are persisted. |
| **When would you choose differently?** | (a) **Permanent install** in the GIX lounge → MQTT, because the ESP32 needs to be wall-powered and untethered from any one laptop, and multiple dashboards (e.g., a wall TV + a phone) want the same feed. (b) **A fleet of desks** (one ESP32 per desk) → MQTT or HTTP POST + Postgres, since serial doesn't scale past one device per USB port. (c) **High-frequency capture (>1 kHz)** → keep serial but switch to a binary protocol; CSV-over-serial maxes out around a few hundred Hz before formatting overhead dominates. |

## Why we still wired the LDR to ADC1 even on a serial-only build

ADC2 channels are unusable while WiFi is active on the ESP32. Even though
today we don't use WiFi, picking ADC1 (GPIO34) means the "switch to MQTT"
migration path is a firmware-only change — the wiring doesn't have to move.
This is documented in `docs/sensor_choice.md` so the next student doesn't
re-discover it.
