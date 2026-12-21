# Graded membrane read (`event.v3/vgraded`): dev gate result, 2026-12-21

**Verdict: NOT MET.** The candidate stops at r0, as r0's stop rule requires (GRADED-READ-DESIGN-R0-1221.md, committed
at 51a04f9d7 before any run of the rule). No code is built. Nothing changes for G5 or for any live default.

Read by lenses C and D (2026-12-21): both CONFIRM WITH CHANGES, both recomputed NOT MET with their own code. Their
changes are folded below and in `gate.py.txt`; no number moved.

## The judged number
- Cell i.S1C0.f16, fixtures 261003-261018 (exposed, dev only), the online rule on `v`, mean held accuracy:
  - carry: **0.885** (below the 0.95 bar); 5 of 16 fixtures at or above 0.95; bootstrap 95% interval over fixtures
    0.840-0.926, so the miss is not noise;
  - neuter_carry: **0.961**; 12 of 16 fixtures at or above 0.95; interval 0.936-0.982, so not a clear pass either.
- Either mean below 0.95 falsifies the prediction, so the gate is NOT MET.
- Per fixture, carry: 0.969, 0.906, 0.844, 0.906, 0.938, 0.719, 0.781, 0.906, 0.969, 1.0, 0.781, 0.75, 0.938, 0.969,
  0.969, 0.812. neuter_carry: 0.969, 1.0, 1.0, 1.0, 1.0, 0.969, 0.969, 1.0, 1.0, 0.969, 0.875, 1.0, 0.969, 0.875,
  0.938, 0.844.
- The rule does not fit its own teach set either: 0.948 carry, 0.975 neuter_carry (the ridge: 1.000, 1.000).
- Intervals, counts and teach fit: lens C's `lensC/recompute.py.txt` and `lensC/alts.py.txt` (post-hoc).

## The data was the right data
- All 64 dumps (4 cells x 16 fixtures) reproduce G5's committed rows exactly (`pool-vread/rows.jsonl` on PR 25).
- The json alone does not bind the saved matrices (lens D). `gate.py.txt` now also recomputes G5's ridge from each
  npz and requires it to equal the json: all 128 dump-and-mode pairs match, and a planted dump with its two modes'
  spike reads swapped is voided. A swap the ridge cannot see (both modes at 1.000) is not caught by this check;
  lens D regenerated two dumps byte for byte and matched every `y`, `yh` to the problem's own streams.
- Dumps: `vdump.py.txt` (G5's script plus three dump lines) run on PR 25 at 8e4005910, TUNED pool, beta 0, as
  `PYTHONPATH=src python -P vdump.py.txt CELL SEED 0 0 1 1 CELL_SEED.npz`. About 31 MB, not committed; about 9 s each.
- Gate: `gate.py.txt DUMP_DIR G5_ROWS OUT`. It writes `gate-rows.jsonl` (sha256 8bb29f40...); repeated runs, and the
  hardened script (ties within 1e-9 count as ties, strict zip, the npz check), give the same bytes.

## Every cell (means over the 16 fixtures; report only, except the judged cell)

| cell | mode | ridge spk | ridge v | online v | online spk | online v, permuted teach labels |
|---|---|---|---|---|---|---|
| i.S1C0.f16 | carry | 0.701 | 1.000 | **0.885** | 0.719 | 0.510 |
| i.S1C0.f16 | neuter_carry | 0.803 | 1.000 | **0.961** | 0.791 | 0.510 |
| i.S1C0.f64 | carry | 0.602 | 0.613 | 0.600 | 0.592 | 0.514 |
| i.S1C0.f64 | neuter_carry | 0.797 | 0.807 | 0.783 | 0.805 | 0.516 |
| i.S1C1.f16 | carry | 0.586 | 0.625 | 0.596 | 0.594 | 0.504 |
| i.S1C1.f16 | neuter_carry | 0.646 | 0.729 | 0.643 | 0.615 | 0.504 |
| i.S1C1.f64 | carry | 0.609 | 0.566 | 0.594 | 0.561 | 0.518 |
| i.S1C1.f64 | neuter_carry | 0.623 | 0.654 | 0.627 | 0.611 | 0.504 |

- Ridge columns are G5's own function.
- The last column is a label-permutation null, not pre-declared. Held episodes come in c=0/c=1 pairs, so a reader
  blind to the cue scores exactly 0.5.
- Observed, not pre-declared: on the judged cell the rule reads `v` better than spikes (0.885 vs 0.719 carry, 0.961 vs
  0.791 neuter). F=64 and S1C1 stay far below 0.95 for every reader; there online `v` is within 0.03 of the `v`
  ridge, except S1C1.f16 neuter_carry (0.643 vs 0.729).

## Disclosed: one choice the r0 text did not pin
- r0 does not say whether a percept is counted into the running statistics before it is standardized.
  `gate.py.txt` counts it first. `gate.py.txt` was first committed together with this result, so "chosen before the
  run" rests on the author's record (its file time is about 10 s before the first saved output).
- The choice cannot decide the verdict, and counting first is the more favourable reading. The other order, which
  r0's +1e-9 formula makes degenerate (zero sd at the second percept, so z is about 1e9), scores 0.518 / 0.523; with
  a guard that sets z = 0 where a unit has no spread yet, 0.703 / 0.768.
- Other open details also stay below 0.95 in carry: no anti-deposit while all scores tie at zero 0.891; sample sd
  0.895; eps 1e-3 0.885 (`lensC/alts.py.txt`).

## Post-hoc diagnostics (NOT pre-declared, exposed fixtures, no claim)
`posthoc.py.txt DUMP_DIR gate.py.txt` and lens C's `lensC/*.py.txt` (they read the dumps at /tmp/vgate/dumps):

| variant (judged cell) | carry | neuter_carry |
|---|---|---|
| r0 as judged | 0.885 | 0.961 |
| final batch statistics from the start, 1 pass | 0.891 | 0.961 |
| final batch statistics from the start, 3 passes | 0.904 | 0.980 |
| 10 random teach orders (mean; range) | 0.790 (0.738-0.828) | 0.851 (0.789-0.889) |
| same deposit on teach-whitened `v` (batch ZCA, lambda 1e-2; O(N^2)) | 0.980 | 1.000 |

- In this stream order, batch statistics and three passes do not close the gap, and the rule does not fit its own
  teach set. One post-hoc test fits a decorrelation reading (the whitened row); no O(N) rule has shown it.

## G5's pairing, on both sides
- G5's reading (section 16): the held set pairs c=0 with c=1 on identical fillers and probe, so the cue trace is the
  only difference, and that is what lets a linear read reach 1.000.
- This gate kept that pairing on the teach side too. G2's B3 check pairs every stream (PR 25 `taught_problems.py`
  `check_b3_if`): c=0/c=1 partners share fillers and sit in one 8-episode epoch.
- The online rule depends on that; the ridge does not. Lens C's `pairs2.py.txt`, equal-size teach subsets, paired to
  unpaired: the rule 0.820 to 0.707 carry and 0.903 to 0.767 neuter; the ridge 0.935 to 0.918 and 0.999 to 0.996.
  So NOT MET is conservative.
- A successor's counted block must state whether teach and held keep the pairing and the epoch order, and must anchor
  its bar to a ridge run on the same stream.

## Disposition
- The candidate stops at r0.
- These fixtures were already exposed (G5 section 16). They now also carry this rule's scores and variants, so no
  successor reader of pool `v` is judged on them.
- A successor needs a new design with its own prediction, judged on fresh dev fixtures.
- NULL-RECORD: event.v3/vgraded | units=256 | ticks=240 | seeds=16 | mde=0.056 | retest=PENDING since 2d66c1efceae8105779185e79b26c1850b7efc45
- The record names the null's scale (P8 amendment item 1, added 2026-12-21 at lens C's ask on the successor's
  design): 256 pool units, 16 fixtures, and ticks = the rule's 240 updates, one per teach episode (the rule runs
  offline on the episode-end reads; each fixture also has 32 held episodes). The mde is 0.62 x the carry SD of
  0.090 (ddof 1; one-sided .05, power .8).
- The 10x re-test (2,400 updates) stays owed: PENDING. No code was built, so no deletion waits on it.
  `docs/handoff/` is outside `null_scale_gate`'s scope and no module or EXEMPT entry exists for the rule, so no gate
  expiry runs on this line. If the rule is ever proposed for `src/`, the line moves into that row's evidence file
  and the re-test comes first.
