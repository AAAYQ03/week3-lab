# Week 3 Lab — GIX Study Space Monitor

Streams temperature + humidity + desk-light data from an ESP32 to a Streamlit
dashboard. Helps a student decide whether to study in the GIX lounge.

* **Comfort** — DHT22 reports air temperature and humidity.
* **Occupancy proxy** — an LDR on a voltage divider watches the shadow a
  seated person casts on the desk; a sustained drop vs. the rolling baseline
  flips the dashboard's "Desk Status" pill.

See `docs/sensor_choice.md` for why the LDR replaces the lab's stock HC-SR04.

## Repository layout

```
firmware/code.py            ESP32 CircuitPython firmware
serial_reader.py            Level 1 — read_sensor_line + snapshot CLI
parser.py                   Level 4 — PRIMM-ed parse_sensor_stream
app.py                      Levels 2 & 3 — Streamlit dashboard (static + live)
challenge_app.py            Component E — Study Room B cleaning + verdict
data/snapshot.csv           captured ESP32 sample
challenge-data/study_room_b.csv     lab-provided 200-row CSV with corruption to clean
docs/                       all written deliverables (see report.pdf for assembled version)
requirements.txt
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Flash the ESP32

1. Connect the ESP32 over USB; it should mount as `CIRCUITPY`.
2. Copy `firmware/code.py` to the root of `CIRCUITPY` (overwrite the existing
   `code.py`). The board reboots automatically.
3. Wiring matches `docs/sensor_choice.md` — DHT22 data on **GPIO4**, LDR
   divider midpoint on **GPIO34** (ADC1).

## Run the main dashboard

```bash
streamlit run app.py
```

Sidebar toggle:

* **Static (snapshot)** — reads `data/snapshot.csv`. To capture a fresh
  snapshot from the ESP32:
  ```bash
  python serial_reader.py --port /dev/tty.usbmodem1101 --n 120
  ```
* **Live (serial)** — opens the serial port and updates the chart in place
  via `st.empty()`. Edit the port name in the sidebar if it isn't
  `/dev/tty.usbmodem1101`.

## Run the Component E challenge

```bash
streamlit run challenge_app.py
```

The app loads the corrupted CSV, cleans it, asserts three integrity
properties, and renders a comfort verdict. See `docs/cleaning_rationale.md`
for the cleaning pipeline diagram, the most-risk stage call-out, and the
PRIMM walkthrough.

## Where each deliverable lives

| Component | Deliverable | File |
|---|---|---|
| A.1 | Sensor choice + datasheet justification | `docs/sensor_choice.md` |
| A.2 | Wiring sketch + circuit photo | `docs/wiring_sketch.png`, `docs/circuit_photo.jpg` |
| A.3 | Data sketch | `docs/data_sketch.md` |
| B   | Dashboard screenshot | `docs/dashboard_screenshot.png` |
| B   | PRIMM analysis paragraph | `docs/primm_analysis.md` |
| B   | Verification checklist | `docs/verification_checklist.md` |
| B   | Chart readability checklist | `docs/chart_readability_checklist.md` |
| B   | AI usage log | `docs/ai_usage_log.md` |
| B   | Reflection | `docs/reflection.md` |
| C.2 | Pipeline diagram (Mermaid source + rendered PNG) | `docs/pipeline_diagram.md`, `docs/pipeline_diagram.png` |
| C.3 | Design decision log | `docs/design_decision_log.md` |
| D   | Validation table + Quality Gate | `docs/validation_table.md` |
| E   | Cleaning rationale + PRIMM + asserts justification | `docs/cleaning_rationale.md` |

## Troubleshooting

See the lab manual's troubleshooting matrix; the only build-specific notes:

* `pip install pyserial`, *not* `pip install serial` — they are different.
* If the LDR reads 0 or 65535 constantly, you wired it to ADC2 (GPIO0/2/4 etc.)
  while WiFi was enabled, or the divider is open. Move it to ADC1 (GPIO32-39).
* If `code.py` raises `RuntimeError: DHT sensor not found`, double-check the
  3.3 V / GND / DATA pin order on the AM2302 module; some breakouts label the
  middle pin "OUT" and the right pin "+".
