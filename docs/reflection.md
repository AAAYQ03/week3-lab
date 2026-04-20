# Reflection (Component B deliverable)

**1. What surprised you about working with real-time physical data vs. a
static DataFrame?**
The biggest surprise was how much of the work shifted from *transforming*
data to *defending against* it. With a static DataFrame the assumptions hold
forever — schema, units, no nulls. With a live serial stream every line is a
new chance for a malformed read, a dropped DHT22 sample, or a USB hiccup that
freezes `readline()` until the timeout fires. The dashboard had to grow a
soft timeout, a field-count check, a physical-range filter, and a
SerialException catch before it felt trustworthy unattended.

**2. How did PRIMM change your code reading?**
In Week 1 my approach to AI-generated code was "skim, run, see if it
works." After PRIMM I commit my predictions in writing *before* running, and
that forces me to actually trace the malformed-line path on paper. That is
how I caught that `parse_sensor_stream` had no field-count check — running
the function on clean data would never have surfaced it. Investigate +
Modify also taught me that "robust parsing" is three separate problems
(structural / physical / liveness) the AI usually only solves the first one
of.

**3. Is your pipeline trustworthy?**
For a 20-minute unattended run in the GIX lounge: mostly. The Modify-step
filter drops physically impossible rows, the soft timeout returns partial
data instead of hanging, and the verification spot-check confirmed no
column-swap. What I would add before trusting it overnight: persist readings
to a CSV/SQLite sink so a dashboard restart does not lose history, log
malformed lines instead of just printing, and add a watchdog that pings the
ESP32's `time.monotonic()` so we notice if the firmware crashed but USB
stayed enumerated. The LDR occupancy proxy is the weakest link — a desk
lamp turned on at the wrong moment would read as "available" — so a real
deployment would pair it with a PIR sensor for cross-validation.
