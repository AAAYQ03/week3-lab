"""Component E — Sensor Sanity Check (Study Room B).

Loads challenge-data/study_room_b.csv (lab-provided, columns:
timestamp, temperature_f, humidity_pct, co2_ppm), cleans corrupted rows,
converts Fahrenheit to Celsius for downstream consistency, surfaces summary
statistics + a comfort verdict, and renders one chart. Includes three asserts
on the cleaned data and a PRIMM walkthrough on the cleaning function.

Run:
    streamlit run challenge_app.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path("challenge-data/study_room_b.csv")

# Plausible ranges (justification in docs/cleaning_rationale.md)
# Source CSV is in Fahrenheit; we filter on the converted Celsius column.
TEMP_RANGE_C = (10.0, 40.0)
HUMIDITY_RANGE_PCT = (10.0, 90.0)
CO2_RANGE_PPM = (350.0, 5000.0)

# Comfort thresholds
COMFORT_TEMP_C = (20.0, 25.0)
COMFORT_HUMIDITY_PCT = (30.0, 60.0)
COMFORT_CO2_PPM = 1000.0


def load_raw(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, na_values=["", "NA", "nan"])


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Returns (cleaned_df, removal_counts). Adds temperature_c column."""
    counts: dict[str, int] = {"start": len(df)}

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    before = len(df)
    df = df.dropna(subset=["timestamp"])
    counts["dropped_bad_timestamp"] = before - len(df)

    before = len(df)
    df = df.dropna(subset=["temperature_f", "humidity_pct", "co2_ppm"])
    counts["dropped_missing_values"] = before - len(df)

    df["temperature_c"] = (df["temperature_f"] - 32.0) * 5.0 / 9.0

    before = len(df)
    df = df[df["temperature_c"].between(*TEMP_RANGE_C)]
    counts["dropped_temp_out_of_range"] = before - len(df)

    before = len(df)
    df = df[df["humidity_pct"].between(*HUMIDITY_RANGE_PCT)]
    counts["dropped_humidity_out_of_range"] = before - len(df)

    before = len(df)
    df = df[df["co2_ppm"].between(*CO2_RANGE_PPM)]
    counts["dropped_co2_out_of_range"] = before - len(df)

    before = len(df)
    df = df.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="first")
    counts["dropped_duplicate_timestamps"] = before - len(df)

    counts["end"] = len(df)
    return df.reset_index(drop=True), counts


def comfort_verdict(df: pd.DataFrame) -> tuple[str, str]:
    if df.empty:
        return "No data", "gray"
    temp = df["temperature_c"].mean()
    humid = df["humidity_pct"].mean()
    co2 = df["co2_ppm"].mean()
    temp_ok = COMFORT_TEMP_C[0] <= temp <= COMFORT_TEMP_C[1]
    humid_ok = COMFORT_HUMIDITY_PCT[0] <= humid <= COMFORT_HUMIDITY_PCT[1]
    co2_ok = co2 <= COMFORT_CO2_PPM
    score = sum([temp_ok, humid_ok, co2_ok])
    if score == 3:
        return "Comfortable for studying", "green"
    if score == 2:
        return "Acceptable, with caveats", "orange"
    return "Not recommended", "red"


def main() -> None:
    st.set_page_config(page_title="Study Room B — Sensor Sanity Check", layout="wide")
    st.title("Study Room B — Sensor Sanity Check")
    st.caption("Component E: load → clean → verify → visualize → verdict")

    if not DATA_PATH.exists():
        st.error(f"Missing {DATA_PATH}. Place the lab-provided CSV at this path.")
        return

    raw = load_raw(DATA_PATH)
    cleaned, counts = clean(raw)

    # --- contract: assertions on cleaned data --------------------------------
    assert cleaned["temperature_c"].between(*TEMP_RANGE_C).all(), \
        "temperature still has out-of-range values after cleaning"
    assert not cleaned[["temperature_c", "humidity_pct", "co2_ppm"]].isna().any().any(), \
        "cleaned data must not contain NaNs"
    assert cleaned["timestamp"].is_monotonic_increasing and cleaned["timestamp"].is_unique, \
        "timestamps must be unique and monotonically increasing"

    verdict, color = comfort_verdict(cleaned)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows in", counts["start"])
    c2.metric("Rows out", counts["end"])
    c3.metric("Removed", counts["start"] - counts["end"])
    c4.markdown(f"**Verdict**\n\n:{color}[{verdict}]")

    st.subheader("Removal breakdown — why each row was dropped")
    breakdown = pd.DataFrame(
        [(k, v) for k, v in counts.items() if k.startswith("dropped_")],
        columns=["reason", "rows"],
    )
    st.dataframe(breakdown, use_container_width=True)

    st.subheader("Summary statistics (cleaned)")
    st.dataframe(
        cleaned[["temperature_c", "humidity_pct", "co2_ppm"]].describe().round(2),
        use_container_width=True,
    )

    st.subheader("Temperature & CO2 over the week")
    fig = px.line(
        cleaned,
        x="timestamp",
        y=["temperature_c", "co2_ppm"],
        labels={"value": "Reading", "timestamp": "Time", "variable": "Sensor"},
        color_discrete_sequence=px.colors.qualitative.Safe,
        title="Study Room B — Temperature (C) and CO2 (ppm)",
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Cleaned data"):
        st.dataframe(cleaned, use_container_width=True)


if __name__ == "__main__":
    main()
