# Component B — Verification Checklist

Filled in for the GIX Study Space Monitor dashboard (`app.py`).
Dashboard build version: live + static modes via sidebar toggle.

## Chart 1 — "Room Comfort Over Time" (temperature + humidity dual axis)

- [x] Chart title accurately describes the sensor data ("Room Comfort Over Time", not "Chart 1")
- [x] Axes labeled with correct units — left axis "Temperature (C)", right axis "Humidity (%)", x-axis "Time"
- [x] Visualization shows real sensor data — verified across a 120-sample run: temperature drifted between 21.7 and 23.0 C and humidity tracked between 37 and 47 % as the HVAC cycled. Pattern is the slow cyclical drift HVAC produces, not flat (sensor stuck) and not pure noise
- [x] Edge cases tested:
  - Serial disconnect → `serial.SerialException` caught, dashboard shows error banner instead of crashing
  - Sensor stuck (constant reading) → chart still renders as a flat line; comfort badge stays on whatever it last computed
  - NaN reading → `parser.py` filter drops the row before it reaches the chart

## Chart 2 — "Desk Light Level Over Time" (light_pct line + baseline)

- [x] Chart title accurately describes the sensor data ("Desk Light Level Over Time")
- [x] Axes labeled with correct units — y "Light (%)", x "Time"
- [x] Visualization shows real sensor data — verified by **placing a forearm above the LDR for ~35 seconds**: light dropped from a baseline mean of 72.22 % to a min of 47.05 % (max 50.36 %) and snapped back to 71.94 % when the arm was removed. The "Desk Status" pill flipped from green "Likely Available" to red "Likely Occupied" across that range and back
- [x] Edge cases tested:
  - All-bright (lab lights on, no shadow) → light hovers near baseline, status stays green
  - All-dark (cup over LDR) → light drops to ~3 %, status flips to red — false positive acknowledged in the data sketch trade-off

## Spot check — Serial Monitor vs Dashboard

```text
# VERIFICATION
# Serial Monitor (screen /dev/tty.usbmodem1101 115200) line at t=20.000:
#   20.000,22.94,45.74,72.50
# Dashboard at the same window:
#   Temperature card: 22.9 C
#   Humidity card:    45.7 %
#   Light card:       72.5 %
# Match: yes — pipeline integrity confirmed from ESP32 to browser.
```
