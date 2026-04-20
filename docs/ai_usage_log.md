# Component B — AI Usage Log (Level 2: Evaluative)

Three AI interactions from this lab. For each: prompt → output → assessment.

---

## Interaction 1 — Generate `parse_sensor_stream` (Level 4 starter)

**Prompt:**

> Write a Python function called `parse_sensor_stream` that takes a
> `serial.Serial` object and an integer `n_readings`. It should read
> `n_readings` valid sensor readings from serial, skipping malformed lines.
> Each line is CSV format: `timestamp,temperature_c,humidity_pct,light_pct`.
> Return a pandas DataFrame with those columns plus a `datetime` column
> converted from the monotonic timestamp. Add a docstring.

**AI output (summary):** A function that loops `while len(rows) < n_readings`,
reads a line, splits on commas, unpacks into 4 floats inside `try/except
ValueError`, and converts the monotonic timestamp to `datetime` by adding a
`timedelta(seconds=ts)` to a `datetime.now()` anchor captured at function
start.

**Assessment — partially correct.**

- ✅ Returns the right columns and stops at `n_readings` valid rows.
- ❌ No field-count check before unpack — a 3-field or 5-field line raises
  `ValueError` only sometimes (depends on whether `float()` errors out first
  vs. the unpack); a stray comma can crash the function.
- ❌ The datetime conversion uses `now()` minus the *first* timestamp, so the
  first row's wall-clock matches but later rows compound monotonic drift with
  whatever the OS clock drifted. For a 60-row capture that is invisible; for
  an hour-long capture it could matter.
- ❌ No way to escape if serial dies — the loop hangs forever.

**Fix applied:** Modify step in `parser.py` adds a `len(parts) ==
len(COLUMNS)` check, a physical-range filter (10-50 C, 0-100 %, 0-100 % light),
a `soft_timeout_s` parameter, a 5-sample rolling mean column, and a print
warning per skipped line. Verified by piping an intentionally malformed CSV
through the function — got the printed warnings and the right number of
clean rows.

---

## Interaction 2 — Streamlit `st.empty()` live pattern

**Prompt:** "I have a Streamlit app that needs to update a chart every 200 ms
with new data from a serial port. Show me the minimal `st.empty()` pattern,
and explain why I cannot just `st.line_chart` inside a while loop."

**AI output (summary):** Produced a snippet that creates `placeholder =
st.empty()`, then in a `while True:` loop does `with placeholder.container():
st.metric(...); st.line_chart(df)`. Explained that without `placeholder`,
Streamlit appends a new chart element each iteration, leading to a runaway
DOM.

**Assessment — correct.** The reasoning matches the lab manual's note
("calling `placeholder.container()` replaces *only* the contents of that
placeholder"). The snippet was minimal enough to drop into `app.py` almost
verbatim; I only added a `time.sleep(0.2)` and a `serial.SerialException`
catch. No corrections needed beyond the obvious wiring.

---

## Interaction 3 — Cleaning rules for Component E

**Prompt:** "I have CSV sensor data with rows that include impossible values
(e.g., temp=999), missing cells, and duplicate timestamps. I want to clean it
in pandas and explain *why* each row was dropped to the user. What is the
cleanest order of operations and is there an order that loses data
unnecessarily?"

**AI output (summary):** Recommended (1) parse timestamps with
`errors='coerce'` and drop NaT, (2) `dropna()` on the value columns, (3) range
filters per column, (4) `drop_duplicates(subset=['timestamp'])` last. Warned
that doing `drop_duplicates` *before* range-filtering can keep a corrupted
duplicate and discard the good one if the corrupted one is sorted earlier.

**Assessment — correct, with one nuance.** The ordering advice is right.
However, the AI's `drop_duplicates(keep='first')` after sorting by timestamp
is only safe if you trust the *first* occurrence — in this dataset the
duplicate timestamps carry near-identical numeric values, so any rule works,
but in production I would `groupby('timestamp').mean()` instead. Documented
this in `docs/cleaning_rationale.md` and stuck with `keep='first'` for the
lab to keep the row count deterministic and easy to reason about in the
asserts.
