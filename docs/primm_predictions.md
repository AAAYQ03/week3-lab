# PRIMM — Predict step (parser.py)

Written **before** running `parse_sensor_stream` for the first time.

## 1. What columns will the returned DataFrame have?

`timestamp`, `temperature_c`, `humidity_pct`, `light_pct`, and `datetime`
(converted from `time.monotonic()`). The AI prompt says "those columns plus a
`datetime` column" — so 5 columns total.

## 2. If 3 of 60 serial lines are malformed, how many rows will the DataFrame have?

60. The function asks for `n_readings` **valid** readings, so it should keep
reading past the malformed ones until 60 good rows are collected. (If instead
the AI implemented "read 60 lines and skip bad ones" you would only get 57.
That is exactly the kind of misreading PRIMM is designed to catch.)

## 3. What happens if the serial connection drops mid-read?

Best case: `serial.readline()` returns `b""` after the configured `timeout`
and the loop spins forever waiting for `n_readings`. Worst case: `pyserial`
raises `SerialException` and the function crashes. Either way, the AI baseline
probably did not handle this — that is what the Modify step's `soft_timeout_s`
addresses.

## 4. How does the function know a line is "malformed"?

I expect it to lean on `try/except ValueError` around `float()` — that catches
non-numeric fields. It probably does **not** check that the line has exactly 4
fields, so a stray comma or an extra column would either crash on unpack or
silently drop a value.
