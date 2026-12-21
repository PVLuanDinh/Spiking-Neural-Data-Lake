# Graded membrane read (`event.v3/vgraded`): dev gate result, 2026-12-21

**Verdict: NOT MET.** The candidate stops at r0, as the design said it would (GRADED-READ-DESIGN-R0-1221.md, committed
at 51a04f9d7 before any run of the rule). No code is built. Nothing changes for G5 or for any live default.

## The judged number
- Cell i.S1C0.f16, fixtures 261003-261018 (exposed, dev only), the online rule on `v`, mean held accuracy:
  - carry: **0.885** (below the 0.95 bar);
  - neuter_carry: **0.961**.
- Either mean below 0.95 falsifies the prediction, so the gate is NOT MET.

## The data was the right data
- All 64 dumps (4 cells x 16 fixtures) reproduce G5's committed rows exactly (`pool-vread/rows.jsonl` on PR 25), so
  the gate is not void.
- Dumps: `vdump.py.txt` (byte-identical to the committed copy) run on PR 25 at 8e4005910, TUNED pool, beta 0, as
  `PYTHONPATH=src python -P vdump.py.txt CELL SEED 0 0 1 1 CELL_SEED.npz`. About 31 MB, not committed; they regenerate
  in about 9 s each.
- Gate: `gate.py.txt DUMP_DIR G5_ROWS OUT` (sha256 d647fe09...). It wrote `gate-rows.jsonl` (8bb29f40...), and a
  second run gave the same bytes.

## Every cell (means over the 16 fixtures; report only, except the judged cell)

| cell | mode | ridge spk | ridge v | online v | online spk | online v, shuffled teach labels |
|---|---|---|---|---|---|---|
| i.S1C0.f16 | carry | 0.701 | 1.000 | **0.885** | 0.719 | 0.510 |
| i.S1C0.f16 | neuter_carry | 0.803 | 1.000 | **0.961** | 0.791 | 0.510 |
| i.S1C0.f64 | carry | 0.602 | 0.613 | 0.600 | 0.592 | 0.514 |
| i.S1C0.f64 | neuter_carry | 0.797 | 0.807 | 0.783 | 0.805 | 0.516 |
| i.S1C1.f16 | carry | 0.586 | 0.625 | 0.596 | 0.594 | 0.504 |
| i.S1C1.f16 | neuter_carry | 0.646 | 0.729 | 0.643 | 0.615 | 0.504 |
| i.S1C1.f64 | carry | 0.609 | 0.566 | 0.594 | 0.561 | 0.518 |
| i.S1C1.f64 | neuter_carry | 0.623 | 0.654 | 0.627 | 0.611 | 0.504 |

- Ridge columns are G5's own function, read from the dumps' rows.
- Judged cell, carry, per fixture: 0.969, 0.906, 0.844, 0.906, 0.938, 0.719, 0.781, 0.906, 0.969, 1.0, 0.781, 0.75,
  0.938, 0.969, 0.969, 0.812.
- The shuffled-teach-label column was not pre-declared. It is a leak check: it sits at chance.
- What holds without a claim: on the judged cell the same rule reads `v` better than spikes (0.885 vs 0.719 carry,
  0.961 vs 0.791 neuter). F=64 and S1C1 stay near the ridge's own ceiling, as G5 found.

## Disclosed: one choice the r0 text did not pin
- r0 says "running per-unit statistics over the teach stream", but not whether a percept is counted before it is
  standardized. `gate.py.txt` counts it first. That choice was written before the run.
- The other order is degenerate, not a competing reading. At the second percept the sd is exactly 0, so z is about
  1e9 there, and that one deposit outweighs everything after it. It scores 0.518 / 0.523 (post-hoc, below).

## Post-hoc diagnostics (NOT pre-declared, exposed fixtures, no claim)
`posthoc.py.txt DUMP_DIR gate.py.txt`, judged cell:

| variant | carry | neuter_carry |
|---|---|---|
| r0 as judged | 0.885 | 0.961 |
| other statistics order (degenerate, above) | 0.518 | 0.523 |
| final batch statistics from the start, 1 pass | 0.891 | 0.961 |
| final batch statistics from the start, 3 passes | 0.904 | 0.980 |

- Running statistics cost almost nothing (0.885 vs 0.891), and two more passes add little (0.904).
- So the shortfall is the deposit rule itself. The ridge reaches 1.000 because it solves through the inverse
  covariance (it decorrelates the units); a local deposit on standardized `v` does not.

## Disposition
- The candidate stops at r0. These 16 fixtures are now exposed for this rule family.
- A successor needs a new design with its own prediction, judged on fresh dev fixtures, never these. The diagnostics
  point at decorrelation, not at the statistics or the number of passes.
- G5's pairing flag (coordinator, 08:58Z) is recorded for any successor that reaches a counted block. Section 16's
  held set pairs c=0 with c=1 on identical fillers and probe, so the cue trace is the only difference, and that is
  what lets a linear read reach 1.000. A counted block must say whether it keeps that pairing, and what its bar
  means without it.
