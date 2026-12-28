# D2 criticality-selected reservoir mask: null record (P8 amendment form), 2026-12-05

Method: D2 (owner D-352, design study idea #2), a reservoir recurrent mask selected so that the pool's damage
branching ratio lies in `CriticalityRegulator`'s band (0.95, 1.02), ranked by small-world index. Plan text
`docs/handoff/design-rows/D2/PREREG.md` (branch claude/design-rows-docs-1205). Re-probed under RULING D-355
option (c) on the head D3 left (constant threshold 1.0, TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}). Pre-data
text r1 confirmed by reviewers C+D at 35289508; result signed by C and D, each from their own recompute
(2026-12-05 19:55Z). Full account: docs/handoff/d2/D2-REPROBE-PREDATA-1205.md (PR 34). D2 has no code; nothing
is built and nothing is deleted (P4d: the incumbent `_lsm_draw` stays).

NULL-RECORD: d2-criticality-mask | units=256 | ticks=1632 | seeds=8 | mde=0.117 | retest=REF:specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md#d2-criticality-mask

- **Label:** not reached at 256 units, mask only, tuned weights, constant threshold. Never "cannot".
- **Signed sentence (C+D):** "On 8 fresh seeds, none of 49 wirings per seed moved the pool's damage branching
  ratio into the 0.95 to 1.02 band at 256 units with the tuned weights and the constant threshold. This includes
  a search and a best-case constructed wiring, and the largest upper bound was 0.83. The mask alone does not
  reach the band at this size."
- **Numbers:**
  - Seeds 48713-48720 (board line 96). All 8 seeds read BELOW.
  - Largest 97.5% upper bound 0.833 (Zipf hub, seed 48715). mde = 0.95 - 0.833 = 0.117.
  - No candidate read above 1.02, so CROSSES BAND does not apply.
  - The fewest pairs in any pool was 83 (floor 60).
  - Both reds fired on every seed: witness 1.058-1.069, self-loop 0.090-0.168.
  - Each seed had 49 candidates plus 2 reds, and every row carries one hash triple.
  - Ticks = BURN + PERTURB x HORIZON = 32 + 160 x 10 percepts per pool.
- **Re-test (amendment item 2):** ONE re-test at 2,560 units or more, on the units axis. It runs inside the
  campaign D3's null record already owes, with the same reds and the same reader, under one pre-registration.
  - **Prediction, written first:** it nulls again. At fixed k, fixed weights and a matched rate, the
    coincidences a unit sees per tick do not depend on pool size.
  - The axis that could change the answer is w or g: D-355 option (b), an owner question
    (docs/handoff/d2/D2-OPTION-B-NOTE-1205.md).
- **Disclosed:**
  - **The witness reads only 1.06,** so the estimator's scale is compressed near the top.
  - **The structural reason is shown but not used as the exit.** In step 1 the undriven cascade ratio is 0.0 on
    every tuned mask: one spike delivers at most w 0.25, below the threshold of 1.0.
  - **The climb's winners fall on kick set B** (0.30-0.54, against 0.56-0.67 on A): the selection effect.
  - **C's sign-aligned candidate read low** (0.31-0.47), so the search remains a sample.

## Closing record, 2026-12-28

RETEST-RECORD: d2-criticality-mask | axis=units | units=2560 | result=null | of=specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md

The null repeated at 2,560 units: on 8 fresh seeds (52892-52899) no wiring reached the band, and the largest upper bound was
0.786, against a band that starts at 0.95. Both reds fired on every seed. As predicted. The mask had no code, so nothing is
deleted. `docs/handoff/d3/RETEST-2560-RESULT-1228.md`.

## Sample size (P1)

Added 2026-12-28 for landing batch 19 (`sample_size_gate` R-NO-SECTION), after every read named here. DISCLOSED P1 OMISSION: this
section was owed before the seeds ran. It records the sizing that was used and changes no count, line or reading.

- One-shot: each of the two runs is a single fixed block of 8 seeds, each judged on its own bound and read once.
- Measured SD: none was measured before the first run. Across its 8 seeds the largest upper bound per pool has SD 0.039. The re-test
  took the same count of 8.
- Effect: the band's lower edge, 0.95, against each pool's bootstrap upper bound (distance 0.117 at 256 units, 0.164 at 2,560).
- Target: no power target was set. The label needs all 8 seeds below the band, a rule about each seed, not a test of a mean.
