# Component C.2 — Sensor-to-Dashboard Pipeline

Render this Mermaid block in any Markdown viewer (GitHub, VS Code, Obsidian)
to get the diagram. The rendered version is also at
`docs/pipeline_diagram.png`.

```mermaid
flowchart LR
    A[Physical world<br/>air temp / humidity / desk light<br/><i>continuous physical quantity</i>]
    B[DHT22 + LDR<br/>1-wire digital pulse / analog voltage 0-3.3 V<br/><i>electrical signal</i>]
    C[ESP32 firmware<br/>code.py reads via adafruit_dht / analogio<br/><i>Python floats</i>]
    D[CSV formatter<br/>'ts,temp,hum,light' line per sample<br/><i>UTF-8 string</i>]
    E[USB serial transport<br/>115200 baud<br/><i>raw bytes</i>]
    F[serial_reader.py<br/>readline + decode + split + float<br/><i>Python dict</i>]
    G[parser.py / app.py buffer<br/>deque -> pandas.DataFrame<br/><i>tabular DataFrame</i>]
    H[Plotly figure<br/>px.line + go.Scatter<br/><i>SVG + JSON spec</i>]
    I[Streamlit delivery<br/>WebSocket to browser<br/><i>HTML + SVG in DOM</i>]
    J[Student's eyes<br/><i>perception</i>]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J

    V1{{Verification point 1<br/>screen /dev/tty.usbmodem*<br/>raw CSV matches firmware}}
    V2{{Verification point 2<br/>spot-check Serial Monitor value<br/>vs Streamlit metric card}}

    E -.-> V1
    I -.-> V2
```

## Stage-by-stage data formats

| # | Stage | Data format leaving this stage |
|---|---|---|
| 1 | Physical world | Continuous physical quantity (degrees C, % RH, lux) |
| 2 | Sensor (DHT22 / LDR + divider) | Digital 1-wire pulse / analog voltage 0-3.3 V |
| 3 | ESP32 firmware (`code.py`) | Native Python floats (`float`) |
| 4 | CSV formatter | UTF-8 string `"ts,temp,hum,light\n"` |
| 5 | USB serial | Raw bytes at 115200 baud |
| 6 | `serial_reader.read_sensor_line` | `dict[str, float]` |
| 7 | `parser.parse_sensor_stream` / live buffer | `pandas.DataFrame` with `datetime` column |
| 8 | Plotly figure | JSON spec → SVG |
| 9 | Streamlit delivery | HTML + SVG over WebSocket |
| 10 | Browser | Pixels on screen |

## Verification points

- **V1 — at the USB boundary** (between stages 5 and 6). `screen
  /dev/tty.usbmodem1101 115200` shows the exact bytes leaving the ESP32.
  Confirms the firmware is producing the contract the parser expects.
- **V2 — at the rendering boundary** (after stage 9). Pick any line in the
  Serial Monitor and confirm the same value appears on the dashboard within
  the same second. Confirms no transformation in stages 6-9 corrupted the
  number.

## How to read this when something is wrong

Bad temperature on the dashboard? Walk the pipeline backwards from the
chart:

1. Does V2 fail? Then the bug is in stages 6-9 (parser, DataFrame, chart).
2. Does V2 pass but V1 shows nonsense? Then stages 2-5 (sensor, firmware,
   transport).
3. Does V1 pass? Then the sensor is right and so is the pipeline — the
   *physical world* is the problem (HVAC just kicked on, etc.).
