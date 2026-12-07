# Re-cut driver: dev smoke STOP (2026-12-07, dev brain seed 0, no seeds)

Driver `tests/unit_source_recut.py`. Stubbed smoke `tests/unit_source_recut_stub_smoke.py`: real setup, real
draws and real door; certificate and column stubbed; 4 epochs, checkpoint 2. Source probe:
`tests/unit_source_source_probe.py`, output in `source-probe.txt`.

Two blockers. Neither changes any reading, because nothing was claimed and no run happened.

1. **The part 1 source (as frozen) never draws a unit that fires on its own support item on i.S1C0.**
   - S = items 1, 3, 6, 7, but items 3/7 share the text "oak fox" and items 2/6 share "oak owl". A one-item tau
     is +1 on item 3 and -1 on item 7 for the SAME rank code, so the updates cancel: items 3, 6 and 7 never
     fire, at any eta or epochs.
   - Item 1 ("elm owl") fires only after 100+ epochs. It also fires on "elm fox" (items 0, 4: tau 0, outside
     S, never depressed), and |w| grows without a bound (10 at 100 epochs, 35 at 400).
   - At the frozen 20 epochs / eta 0.05, no draw fires anywhere (max |w| ~1.7).
   - A per-text tau with a |w| <= 2.0 clamp fires on "oak fox" but also on "elm fox". Selectivity against
     own non-support texts needs a -1 on them too, which is the P0-1 LP's rule (silent on every other own
     text). The k* indicator used exactly that rule.
2. **The shared-admit door refuses every candidate at silence** (16/16 in the smoke: "may fire on solved
   actors' taught texts"). This is computed from the code, not measured: each admit carries 9 return
   attachments at weight 0.2 (the forced driver's `_admit` form). `afferent_bound` = 1.8 / (1 - exp(-1/8)),
   about 15.3, above threshold 1.0, so every unit "may fire" whatever its w_in. This is the forced run's
   "starves at silence" finding, unchanged.
