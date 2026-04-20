# PRIMM — Analysis paragraph (parser.py)

I predicted the AI would catch malformed lines with `try/except ValueError`
around `float()`, return all 5 columns including `datetime`, and keep reading
until `n_readings` valid rows landed — and that part matched. What surprised me
during Investigate was that the baseline never validated the field count: a
line like `"1.0,22.5,55.0"` (3 fields) would unpack-crash inside the parser
instead of being skipped, even though the docstring claimed it "skips
malformed lines". The Modify step (adding a length check, a physical-range
filter for temperature/humidity/light, a 5-sample rolling mean for
temperature, and a `soft_timeout_s` so the function returns partial data
instead of hanging) made me realize that "robust" parsing is really three
separate concerns — *structural* validity (field count + numeric), *physical*
plausibility (Component D.3 properties), and *liveness* (don't block forever).
The original code only handled the first one. Reading it slowly with
predictions on the table was much more useful than skimming the diff after
running it.
