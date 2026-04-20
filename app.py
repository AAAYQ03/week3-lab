"""GIX Study Space Monitor — Streamlit dashboard.

Two modes (sidebar toggle):
  * Static  — read data/snapshot.csv (Level 2 deliverable)
  * Live    — open the ESP32 serial port and stream via st.empty() (Level 3)

Run:
    streamlit run app.py
"""

from __future__ import annotations

import time
from collections import deque
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import serial
import streamlit as st

from serial_reader import read_sensor_line

SNAPSHOT_PATH = Path("data/snapshot.csv")

COMFORT_TEMP_C = (20.0, 25.0)
COMFORT_HUMIDITY_PCT = (30.0, 60.0)
OCCUPIED_LIGHT_DROP_PCT = 15.0  # if current light is >15% below the rolling baseline -> shadow -> someone there

st.set_page_config(page_title="GIX Study Space Monitor", layout="wide", page_icon=":bar_chart:")


# ---------- helpers ---------------------------------------------------------

def comfort_verdict(temp_c: float, humidity_pct: float) -> tuple[str, str]:
    if pd.isna(temp_c) or pd.isna(humidity_pct):
        return "Unknown", "gray"
    temp_ok = COMFORT_TEMP_C[0] <= temp_c <= COMFORT_TEMP_C[1]
    humid_ok = COMFORT_HUMIDITY_PCT[0] <= humidity_pct <= COMFORT_HUMIDITY_PCT[1]
    if temp_ok and humid_ok:
        return "Comfortable", "green"
    if temp_ok or humid_ok:
        return "Borderline", "orange"
    return "Uncomfortable", "red"


def occupancy_verdict(current_light: float, baseline_light: float) -> tuple[str, str]:
    if pd.isna(current_light) or pd.isna(baseline_light):
        return "Unknown", "gray"
    drop = baseline_light - current_light
    if drop >= OCCUPIED_LIGHT_DROP_PCT:
        return "Likely Occupied", "red"
    return "Likely Available", "green"


def render_metrics(df: pd.DataFrame) -> None:
    latest = df.iloc[-1]
    baseline = df["light_pct"].rolling(window=min(30, len(df)), min_periods=1).mean().iloc[-1]
    comfort, comfort_color = comfort_verdict(latest["temperature_c"], latest["humidity_pct"])
    occupancy, occ_color = occupancy_verdict(latest["light_pct"], baseline)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Temperature", f"{latest['temperature_c']:.1f} C",
              help=f"Comfort range: {COMFORT_TEMP_C[0]}-{COMFORT_TEMP_C[1]} C")
    c2.metric("Humidity", f"{latest['humidity_pct']:.1f} %",
              help=f"Comfort range: {COMFORT_HUMIDITY_PCT[0]}-{COMFORT_HUMIDITY_PCT[1]} %")
    c3.metric("Light", f"{latest['light_pct']:.1f} %",
              help="Higher = brighter at the desk's LDR")
    c4.markdown(f"**Comfort**\n\n:{comfort_color}[{comfort}]")
    c5.markdown(f"**Desk Status**\n\n:{occ_color}[{occupancy}]")


def render_charts(df: pd.DataFrame) -> None:
    df_plot = df.copy()
    if "datetime" not in df_plot.columns:
        df_plot["datetime"] = pd.to_datetime(df_plot["timestamp"], unit="s", origin="unix")

    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_plot["datetime"], y=df_plot["temperature_c"],
                                 name="Temperature (C)", line=dict(color="#1f77b4")))
        fig.add_trace(go.Scatter(x=df_plot["datetime"], y=df_plot["humidity_pct"],
                                 name="Humidity (%)", yaxis="y2", line=dict(color="#ff7f0e")))
        fig.update_layout(
            title="Room Comfort Over Time",
            xaxis_title="Time",
            yaxis=dict(title="Temperature (C)"),
            yaxis2=dict(title="Humidity (%)", overlaying="y", side="right"),
            legend=dict(orientation="h"),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig2 = px.line(df_plot, x="datetime", y="light_pct",
                       title="Desk Light Level Over Time",
                       labels={"datetime": "Time", "light_pct": "Light (%)"},
                       color_discrete_sequence=px.colors.qualitative.Safe)
        fig2.add_hline(y=df_plot["light_pct"].mean(),
                       line_dash="dot", annotation_text="Baseline (mean)")
        fig2.update_layout(margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig2, use_container_width=True)


# ---------- modes -----------------------------------------------------------

def run_static() -> None:
    st.title("GIX Study Space Monitor")
    if not SNAPSHOT_PATH.exists():
        st.error(f"Snapshot not found at {SNAPSHOT_PATH}. Capture one with `python serial_reader.py`.")
        return
    df = pd.read_csv(SNAPSHOT_PATH)
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="s", origin="unix")
    render_metrics(df)
    render_charts(df)
    with st.expander("Raw data"):
        st.dataframe(df.tail(50), use_container_width=True)


def run_live(port: str, baud: int, window: int) -> None:
    st.title("GIX Study Space Monitor — Live")
    placeholder = st.empty()
    buffer: deque[dict] = deque(maxlen=window)
    try:
        ser = serial.Serial(port, baud, timeout=2)
    except serial.SerialException as exc:
        st.error(f"Could not open {port}: {exc}")
        return

    with ser:
        while True:
            row = read_sensor_line(ser)
            if row is not None:
                buffer.append(row)
            if not buffer:
                placeholder.info("Waiting for the first valid reading...")
                time.sleep(0.5)
                continue

            df = pd.DataFrame(buffer)
            df["datetime"] = pd.to_datetime(df["timestamp"], unit="s", origin="unix")
            with placeholder.container():
                render_metrics(df)
                render_charts(df)
                st.caption(f"Buffered rows: {len(df)} / {window}")
            time.sleep(0.2)


# ---------- entry -----------------------------------------------------------

def main() -> None:
    st.sidebar.header("Mode")
    mode = st.sidebar.radio("Data source", ["Static (snapshot)", "Live (serial)"])
    if mode.startswith("Static"):
        run_static()
    else:
        port = st.sidebar.text_input("Serial port", value="/dev/tty.usbmodem1101")
        baud = st.sidebar.number_input("Baud rate", value=115200, step=100)
        window = st.sidebar.slider("Rolling window (samples)", 30, 600, 120, step=30)
        run_live(port, int(baud), int(window))


if __name__ == "__main__":
    main()
