# Component B — Chart Readability Checklist

Filled in for both charts in `app.py`.

## Chart 1 — "Room Comfort Over Time"

**1. Title and Labels**
- [x] Descriptive title — "Room Comfort Over Time" (not "Line Chart")
- [x] Axes labeled with units — "Temperature (C)" / "Humidity (%)" / "Time"
- [x] Legend uses clear labels — "Temperature (C)" and "Humidity (%)" (not "y1"/"y2")

**2. Color accessibility**
- [x] Distinguishable in greyscale — temperature is a darker blue line, humidity is a lighter orange line on the right axis. Verified in macOS grayscale: still tell-apart by lightness contrast and by which axis the value tracks.
- [x] No red/green-only encoding.

**3. Data density**
- [x] Live mode caps the buffer at the slider value (default 120 samples, max 600). Beyond that the trace would be too noisy, so we explicitly cap.
- [x] X-axis tick rotation — Plotly auto-rotates time ticks; no overlap observed.

## Chart 2 — "Desk Light Level Over Time"

**1. Title and Labels**
- [x] Descriptive title — "Desk Light Level Over Time"
- [x] Axes labeled with units — "Light (%)" / "Time"
- [x] No legend needed (single trace); the baseline reference is annotated inline ("Baseline (mean)")

**2. Color accessibility**
- [x] Uses `px.colors.qualitative.Safe` palette
- [x] Baseline rendered as a dotted line — distinguishable from the data trace by *pattern*, not just color

**3. Data density**
- [x] Same buffer cap as chart 1
- [x] Single trace — no overplotting risk

## Status pills (not strictly charts, but called out for clarity)

- "Comfort" and "Desk Status" use color *and* the words "Comfortable" / "Likely Available" so they are accessible without color.

## Fixes applied

- Initial draft used Plotly's default rainbow palette — switched to
  `qualitative.Safe` after greyscale screenshot showed temp/humidity at near
  identical lightness.
- Initial draft had no axis title on the right (humidity) axis — added
  "Humidity (%)" so the meaning of y2 is unambiguous.
