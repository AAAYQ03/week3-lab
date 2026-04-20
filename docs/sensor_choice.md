# Component A.1 — Sensor choice summary

We are building the GIX Study Space Monitor: temperature + humidity for
*comfort*, and a per-desk *occupancy* proxy. Two sensors picked.

## DHT22 / AM2302 (temperature + humidity)

| Property | Value |
|---|---|
| Temperature range | -40 to 80 C |
| Temperature accuracy | ±0.5 C |
| Humidity range | 0-100 % RH |
| Humidity accuracy | ±2-5 % RH |
| Sample rate | 0.5 Hz max (1 reading every 2 s) |
| Pins | 3 used: VCC (3.3 V), DATA (1-wire), GND |
| Notes | Needs a 10 kΩ pull-up on DATA when used as a bare sensor; the breakout module on hand has it built in |

**Why this one.** DHT22 is an integrated temperature + humidity sensor that
outputs both key environmental comfort indicators in a single package. Its
measurement range fully covers the typical interval of an indoor study
environment, and its data quality is reliable enough to support the "is the
room comfortable" judgment the dashboard needs to make.

## Photoresistor (LDR) on a voltage divider — occupancy proxy

| Property | Value |
|---|---|
| Sensing element | GL5528 photoresistor, ~10 kΩ in light, ~1 MΩ in dark |
| Divider resistor | 10 kΩ to GND, LDR to 3.3 V — output to ADC1 (GPIO34) |
| Output | Analog voltage; brighter light → lower LDR resistance → higher V at ADC |
| ESP32 ADC | 12-bit on ADC1 (GPIO32-39); CircuitPython exposes 16-bit scaled (0-65535) |
| Pins | 1 ADC input + power + ground |

**Why this one.** The choice of an LDR is grounded in how lighting actually
works inside GIX. The main overhead lights run on motion-sensor automatic
control — they switch on when someone enters the area and switch off again
when no one is present. On top of that, several individual workstations have
floor lamps that the user has to turn on manually, so the local brightness
around a desk rises noticeably the moment someone sits down to use it. Light
intensity at the desk surface is therefore a highly reliable proxy signal for
"this workstation is occupied."

## ADC pin choice

We use **GPIO34 (ADC1 channel 6)**. ADC2 channels are unusable while WiFi is
active on ESP32 — even if we are streaming over USB serial today, picking ADC1
keeps the door open for the WiFi MQTT decision in C.3.
