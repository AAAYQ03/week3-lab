# Component D.1 — Validation Table

Two physical reference checks (D.2 Quality Gate requires 2 rows) + 1 pipeline
integrity check.

| # | Check Type | What You Measured | Reference Value | Dashboard Value | Match? | Notes |
|---|---|---|---|---|---|---|
| 1 | Physical reference | Indoor temperature at the lab bench, run on April 19 | weather.com Seattle outdoor on 2026-04-19: 11 C; expected indoor (HVAC-controlled GIX lounge): 21-23 C | 22.94 C; range across the 120-sample run 21.7 – 23.0 C | ✅ Plausible | Indoor should be higher than outdoor in April — 22.94 C sits inside the 20-25 C "comfortable" band the lab predicts and matches the HVAC setpoint a Seattle GIX lounge would run in April. The whole-window range is within DHT22's ±0.5 C tolerance of an HVAC-controlled space. |
| 2 | Physical reference | Desk light level | A: overhead lights on, no shadow → expected baseline ≥60 %. B: forearm above the LDR for ~35 s → expected sustained drop ≥15 %. | A: baseline 72.22 % (mean of unshaded samples). B: 47.05-50.36 % across the shaded segment (drop of ~22-25 %). | ✅ Plausible | Behaves monotonically with light, ranges as expected. The "occupied" rule (≥15 % drop from baseline) fires across the whole shaded segment and recovers within one tick of removing the arm — confirmed end-to-end on the dashboard. |
| 3 | Pipeline integrity | Single sample, ESP32 → browser | Serial Monitor at t=20.000 s: `20.000,22.94,45.74,72.50` | Dashboard cards at the same second: 22.9 C / 45.7 % / 72.5 % | ✅ Match | Same numeric values, same units. The CSV column order in `serial_reader.EXPECTED_FIELDS` matches the firmware's `print(...)` order, so no column-swap bug. |

## D.2 Quality Gate

- [x] **2 physical reference checks** (rows 1 + 2) — temperature vs. weather + thermostat; light vs. expected high/low conditions
- [x] **1 pipeline integrity check** (row 3) — Serial Monitor value matches dashboard
- [x] **Evidence provided** — temperature has weather app + thermostat reference; light has expected high (lit) + low (covered) reference
- [x] **Plausibility reasoning** — each row's "Notes" cell explains *why* the reading is in the expected range, not just yes/no
- [x] **Charts have labeled axes** — see `docs/chart_readability_checklist.md`

## Note on the swapped sensor

The lab's reference build uses a HC-SR04 ultrasonic distance sensor and asks
for a ruler-based reference check. We swapped to an LDR for occupancy
detection (justification in `docs/sensor_choice.md`), so check #2 is a
*light* reference, not a *distance* reference. The intent — "sensor agrees
with a real-world expectation" — is preserved.
