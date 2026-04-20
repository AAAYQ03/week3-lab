# Component A.3 — Data sketch (napkin chart)

> "I would sketch a **dual-panel chart** showing **temperature/humidity trend
> on the left and a desk-light trace on the right (with a baseline reference
> line)** because the most important thing to communicate is **whether the
> room is comfortable AND whether this particular desk is currently free**."

## Why this layout

A student walking into GIX makes two decisions in the same glance:

1. *Is the room okay to study in for two hours?* — answered by a slow trend
   (temperature, humidity drifting in/out of the comfort band).
2. *Is this desk free right now?* — answered by an instantaneous status
   (a recent dip in light vs. its baseline).

A single number metric ("Comfort: Yes") would lose the temporal context that
explains *why*; a single line chart would mash two unrelated time scales
together. Two side-by-side panels keep them visually separate but co-located.

The dashboard adds two coloured status pills on top (Comfort and Desk Status)
so the answer is one glance away even before reading the charts.
