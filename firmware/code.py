"""GIX Study Space Monitor — ESP32 firmware (CircuitPython).

Reads DHT22 (temp + humidity) and an LDR voltage-divider on an ADC pin,
then prints one CSV line per second over USB serial:

    timestamp,temperature_c,humidity_pct,light_pct
"""

import time
import board
import analogio
import adafruit_dht

DHT_PIN = board.IO4         # DHT22 data line
LDR_PIN = board.IO34        # ADC1 channel — required when WiFi is in use
SAMPLE_PERIOD_S = 1.0

dht = adafruit_dht.DHT22(DHT_PIN)
ldr = analogio.AnalogIn(LDR_PIN)


def read_light_pct() -> float:
    """Convert raw 16-bit ADC reading to a 0-100 percentage.

    The voltage divider in this build is wired so that brighter light
    raises the voltage at the ADC pin (LDR resistance drops in light).
    """
    return round(ldr.value / 65535 * 100, 2)


print("# GIX monitor online — CSV: timestamp,temperature_c,humidity_pct,light_pct")

while True:
    ts = time.monotonic()
    temp_c = None
    humidity_pct = None
    try:
        temp_c = dht.temperature
        humidity_pct = dht.humidity
    except RuntimeError:
        # DHT22 occasionally times out — skip this cycle, the parser will drop it.
        pass

    light_pct = read_light_pct()

    if temp_c is not None and humidity_pct is not None:
        print(f"{ts:.3f},{temp_c:.1f},{humidity_pct:.1f},{light_pct:.2f}")

    time.sleep(SAMPLE_PERIOD_S)
