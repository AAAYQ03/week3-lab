"""Level 1 — Serial reader for the GIX Study Space Monitor.

Reads CSV lines from the ESP32 (timestamp,temperature_c,humidity_pct,light_pct)
and parses them into dicts. Includes a CLI that captures a snapshot to disk.
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import serial

EXPECTED_FIELDS = ("timestamp", "temperature_c", "humidity_pct", "light_pct")


def read_sensor_line(ser: serial.Serial) -> dict | None:
    """Read one CSV line from serial port, parse into a dict.

    Expected format: timestamp,temperature_c,humidity_pct,light_pct
    Returns None if the line is malformed or the port times out.
    """
    raw = ser.readline()
    if not raw:
        return None
    try:
        line = raw.decode("utf-8", errors="replace").strip()
    except UnicodeDecodeError:
        return None
    if not line or line.startswith("#"):
        return None

    parts = line.split(",")
    if len(parts) != len(EXPECTED_FIELDS):
        return None

    try:
        values = [float(p) for p in parts]
    except ValueError:
        return None

    return dict(zip(EXPECTED_FIELDS, values))


def collect_snapshot(port: str, baud: int, n: int, out_path: Path) -> int:
    """Collect n valid readings into a CSV file. Returns rows written."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with serial.Serial(port, baud, timeout=2) as ser, out_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=EXPECTED_FIELDS)
        writer.writeheader()
        # Discard the first line in case we joined mid-stream.
        ser.readline()
        start = time.monotonic()
        while written < n:
            row = read_sensor_line(ser)
            if row is None:
                if time.monotonic() - start > n * 5:
                    print(f"timed out after {written} rows", file=sys.stderr)
                    break
                continue
            writer.writerow(row)
            written += 1
            if written % 10 == 0:
                print(f"  collected {written}/{n}", file=sys.stderr)
    return written


def main() -> None:
    p = argparse.ArgumentParser(description="Capture a snapshot from the ESP32.")
    p.add_argument("--port", default="/dev/tty.usbmodem1101", help="Serial device path")
    p.add_argument("--baud", type=int, default=115200)
    p.add_argument("--n", type=int, default=60, help="Number of valid readings to capture")
    p.add_argument("--out", type=Path, default=Path("data/snapshot.csv"))
    args = p.parse_args()

    n = collect_snapshot(args.port, args.baud, args.n, args.out)
    print(f"wrote {n} rows -> {args.out}")


if __name__ == "__main__":
    main()
