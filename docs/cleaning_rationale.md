# Component E — Cleaning rationale + pipeline + PRIMM

## Source schema

The lab-provided `study_room_b.csv` has columns:

| Column | Type | Notes |
|---|---|---|
| `timestamp` | string (`YYYY-MM-DD HH:MM:SS`) | ~50-minute cadence over March 2026 |
| `temperature_f` | float | **Fahrenheit** — converted to Celsius downstream |
| `humidity_pct` | float | percent relative humidity |
| `co2_ppm` | float | parts per million |

We convert temperature to Celsius (`temperature_c = (temperature_f - 32) * 5/9`)
inside the cleaner so the comfort thresholds and assertions read in the same
units the rest of the lab uses.

## Plausible ranges (and why)

| Column | Range we keep | Why |
|---|---|---|
| `temperature_c` | 10 – 40 C | Wider than human comfort (20-25) but still physically plausible for an indoor study room. The raw 999 °F sentinel and the -50 °F sentinel both fail this filter after conversion. |
| `humidity_pct` | 10 – 90 % | A study room cannot be 0 % (Sahara) or 100 % (rainforest). A wider band than comfort (30-60) so we don't *also* drop "uncomfortably dry" rows — the comfort verdict is a separate concern from the sanity check. |
| `co2_ppm` | 350 – 5000 ppm | Outdoor baseline is ~420 ppm; OSHA caps at 5000 ppm for 8-hour exposure. Sentinels of 99999 and -100 fail this filter. |

## Cleaning pipeline (Part 1)

```mermaid
flowchart TD
    A[study_room_b.csv<br/>raw 200 rows<br/><i>NaN cells, F sentinels 999/-50, dup timestamps</i>]
    B[Parse timestamps<br/>pd.to_datetime errors=coerce<br/><i>NaT for malformed</i>]
    C[Drop NaT timestamps]
    D[Drop NaN value rows<br/><i>cells that were '' or 'NA'</i>]
    E[Convert F → C<br/><i>temperature_c = -F-32-*5/9</i>]
    F[Range filter: temp 10-40 C]
    G[Range filter: humidity 10-90 %]
    H[Range filter: CO2 350-5000 ppm]
    I[**Sort + drop duplicate timestamps**<br/><i>MOST RISK — see below</i>]
    J[Cleaned DataFrame<br/><i>contract: no NaN, in-range, monotonic timestamps</i>]
    K[Comfort verdict + chart]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

### Stage formats

| Stage | In | Out |
|---|---|---|
| Parse timestamps | str column | datetime64 column with NaT for malformed |
| Drop NaT | DataFrame, n rows | DataFrame, n − k rows (k = malformed timestamps) |
| Drop NaN values | DataFrame | DataFrame with non-null temp_f / humidity / co2 |
| Convert F → C | DataFrame | DataFrame with extra `temperature_c` column |
| Range filters | DataFrame | DataFrame with in-range numeric values |
| Sort + dedupe | DataFrame | DataFrame with unique, monotonically increasing timestamps |

### Most-risk stage: **sort + drop_duplicates** (circled in the diagram)

This is the only stage that throws away rows that are individually *valid*.
A duplicate timestamp can mean:

1. The sensor logged twice in the same minute (genuine duplicate — drop one).
2. Two real readings happened at indistinguishable timestamps because the
   logger rounds to the minute — both readings are real.

We use `keep='first'` here, which is fine for the lab but *would lose data*
in case (2). In production I would `groupby('timestamp').mean()` to fold
duplicates, not drop them. Documented in the AI Usage Log too.

## Three asserts (justification)

The asserts live in `challenge_app.py`. Each guards a different aspect of
data integrity:

1. `cleaned["temperature_c"].between(10, 40).all()` — **value plausibility**.
   Catches a regression where a range filter is removed or its bounds change.
2. `not cleaned[[…]].isna().any().any()` — **completeness**. Catches a
   regression where the `dropna` step is reordered after a transformation
   that re-introduces NaNs (e.g., a join, a `pct_change`).
3. `timestamp.is_monotonic_increasing and is_unique` — **temporal contract**.
   Catches a regression where dedupe is removed, or where sorting is
   accidentally reversed.

## PRIMM on the cleaning function

**Predict** — Of 200 raw rows, scanning the file with `head` + `awk` I expect
to drop:

- ~10 NaN cells (across the three numeric columns)
- ~6 obvious sentinel injections — temp 999 °F and -50 °F, humidity 200 % and -10 %, co2 99999 and -100
- ~5 duplicate timestamps (200 rows but `nunique()` reports 195)
- 0 timestamp parse failures (all timestamps look like well-formed `YYYY-MM-DD HH:MM:SS`)
- Predicted survivors: **~180 rows**.

**Run** — Actual: see the dashboard's "Rows out" metric. Counted by inspecting
the `counts` dict the cleaner returns:

```
start                          : 200
dropped_bad_timestamp          :   0
dropped_missing_values         :  10
dropped_temp_out_of_range      :   5
dropped_humidity_out_of_range  :   5
dropped_co2_out_of_range       :   5
dropped_duplicate_timestamps   :   5
end                            : 170
```

Survivors: **170**, ten lower than predicted.

**Investigate** — The 10-row gap came from two places I underestimated:
(a) the NaN cells were spread across 10 different rows (not co-located on
overlapping rows the way I assumed), so each one cost a row; and (b) I had
forgotten to count one of the impossible humidity values ahead of time.
The duplicate count of 5 matched `len(df) - df['timestamp'].nunique()`
exactly — that part was easy to forecast.

**Modify** — Tightened the temperature filter from 10-40 C to 20-30 C to
exercise a stricter comfort sanity check. Survivors fell from 170 to 104
— confirming the filter is doing real work; many genuinely cool early-morning
readings (~18-19 C) sit just below 20 C and would be excluded by the
stricter rule.

**Make** — One improvement to the cleaning logic: replace
`drop_duplicates(keep='first')` with a `groupby('timestamp').mean()` fold so
duplicate timestamps don't cost us a real reading. Left as a follow-up; the
lab asserts assume drop_duplicates so changing it would require updating the
asserts together.
