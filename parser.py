"""Level 4 — AI-generated `parse_sensor_stream` (then modified during PRIMM).

ORIGINAL PROMPT (Level 4, Step 4.1, adapted for the LDR build):
    Write a Python function called `parse_sensor_stream` that takes a `serial.Serial`
    object and an integer `n_readings`. It should read `n_readings` valid sensor
    readings from serial, skipping malformed lines. Each line is CSV format:
    `timestamp,temperature_c,humidity_pct,light_pct`. Return a pandas DataFrame
    with those columns plus a `datetime` column converted from the monotonic
    timestamp. Add a docstring.

PRIMM Investigate finding (added by hand):
    The AI used `try/except ValueError` around `float()` to detect malformed
    lines, but it did NOT validate the field count — a line with 5 fields would
    raise inside the unpack and crash. The Modify step adds a length check and
    physical-range filtering.
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta

import pandas as pd
import serial

COLUMNS = ["timestamp", "temperature_c", "humidity_pct", "light_pct"]

# Modify step: physical plausibility filter (Component D.3 properties).
TEMP_RANGE_C = (10.0, 50.0)
HUMIDITY_RANGE_PCT = (0.0, 100.0)
LIGHT_RANGE_PCT = (0.0, 100.0)
ROLLING_WINDOW = 5


def _is_plausible(temp_c: float, humidity_pct: float, light_pct: float) -> bool:
    return (
        TEMP_RANGE_C[0] <= temp_c <= TEMP_RANGE_C[1]
        and HUMIDITY_RANGE_PCT[0] <= humidity_pct <= HUMIDITY_RANGE_PCT[1]
        and LIGHT_RANGE_PCT[0] <= light_pct <= LIGHT_RANGE_PCT[1]
    )


def parse_sensor_stream(
    ser: serial.Serial,
    n_readings: int,
    *,
    soft_timeout_s: float = 30.0,
) -> pd.DataFrame:
    """Read up to ``n_readings`` valid sensor lines and return a DataFrame.

    The DataFrame has columns: timestamp, temperature_c, humidity_pct,
    light_pct, datetime, temperature_c_rolling.

    Modify-step changes vs. the AI baseline:
      * validates field count before unpacking
      * drops physically implausible rows (with a printed warning)
      * adds a 5-sample rolling mean for temperature
      * returns partial data instead of hanging if no valid line arrives
        for ``soft_timeout_s`` seconds
    """
    rows: list[dict[str, float]] = []
    wall_clock_anchor = datetime.now()
    monotonic_anchor: float | None = None
    last_valid = time.monotonic()

    while len(rows) < n_readings:
        if time.monotonic() - last_valid > soft_timeout_s:
            print(f"[parser] soft timeout after {len(rows)} rows", flush=True)
            break

        raw = ser.readline()
        if not raw:
            continue

        line = raw.decode("utf-8", errors="replace").strip()
        if not line or line.startswith("#"):
            continue

        parts = line.split(",")
        if len(parts) != len(COLUMNS):
            print(f"[parser] skipping malformed (field count {len(parts)}): {line!r}")
            continue

        try:
            values = [float(p) for p in parts]
        except ValueError:
            print(f"[parser] skipping malformed (non-numeric): {line!r}")
            continue

        ts, temp_c, humidity_pct, light_pct = values
        if not _is_plausible(temp_c, humidity_pct, light_pct):
            print(f"[parser] dropping out-of-range row: {line!r}")
            continue

        if monotonic_anchor is None:
            monotonic_anchor = ts

        rows.append({
            "timestamp": ts,
            "temperature_c": temp_c,
            "humidity_pct": humidity_pct,
            "light_pct": light_pct,
            "datetime": wall_clock_anchor + timedelta(seconds=ts - monotonic_anchor),
        })
        last_valid = time.monotonic()

    df = pd.DataFrame(rows, columns=[*COLUMNS, "datetime"])
    df["temperature_c_rolling"] = (
        df["temperature_c"].rolling(window=ROLLING_WINDOW, min_periods=1).mean()
    )
    return df
