# G10 extra-units fixture look: result (2026-12-05) — NOT RESOLVED after the spike count (addendum 1, outcome iv); awaiting both reviewers

UNCERTIFIED draft, not to merge. Amendment 5 r1, Part 1(a). Report only; claims nothing toward G10; no board
seed. The units here are "extra units", admitted unconditionally by the instrument: not growth.

Criteria: `g10-extra-units-look-CRITERIA-2026-12-05.md` (pins folded at 37b9591 before the look). Code:
PR 44 (branch claude/g10-engine-binder-1205) at 26aa39f, committed and pushed before the run; command
`look5 OUT SEED WORLD` per seed, then `readlook5` once. Fixture seeds 7 (world 0) and 8900 (world 1), run in
parallel, 8 s. No crash, no re-run. Rows: `g10-extra-units-look/` (`rows.jsonl`, `reading.json`).

As stated in the criteria: k = 9 (`column_batch.batch_size("BATCH9", K_PRIMARY)`); chosen problem =
position 4 on stream B (`gen.sep4.v1.w0.i40`, `gen.sep4.v1.w1.i40`); units from growth_campaign's targeted
source; G7's fixture admission values (seed 9000); each fixture seed passed to `ArmLearner` as its own
one-seed block (`allowed_block=(seed, seed + 1)`).

## Table

| Seed | plain | extra | sham | fresh twin | admitted / refused | earlier solved items lost (end, worst epoch) |
|---|---|---|---|---|---|---|
| 7 | 96 | 96 | 96 | 12 | 3 / 6 | 0, 0 in every sitting |
| 8900 | 72 | 72 | 72 | 4 | 1 / 8 | 0, 0 in every sitting |

## Reading (the criteria's order)

1. COULD NOT BE ADDED: no (units were admitted on both seeds: 3 and 1).
2. NO MOVEMENT: yes. On neither seed is `extra` at least 4 presentations below `plain` (both 0).

Record: capacity control "not pursued, two fixture seeds". Not "capacity does not help"; not a null under
P8. Under the criteria the sized control is not run.

## Stated beside the reading, deciding nothing

- `extra`, `sham` and `plain` cost exactly the same on both seeds (0 difference, to the presentation). The
  admitted units changed nothing measurable. The criteria read nothing further, so WHY is not measured. Two
  candidate causes, untested: the admitted units are silent on the chosen problem's own texts too (on
  reused words a unit that fires on problem 4's words would often also fire on earlier held texts, which
  the silence rule refuses: 6 of 9 and 8 of 9 refused), or their output weights do not move inside the
  sitting. A deterministic count of how many admitted units spike on the chosen problem's teach texts
  would separate the two; it is NOT run, pending the reviewers.
- The silence rule refused most of the batch (6 of 9, 8 of 9).

## Sample size (P1)

A fixture look, not a measurement. measured SD: none (two seeds). effect: a drop of at least 4
presentations on at least one seed. target: 2 fixture seeds. looks: one. spending: none. futility: the NO
MOVEMENT rule (met). cap: 2 seeds.

## Addendum 1 result: the spike count (2026-12-05 ~20:20Z) — outcome (iv), NOT RESOLVED

The reviewers ruled the NO MOVEMENT record above does not stand until this count lands (plain = extra = sham
to the presentation is the signature of a blind check, P8 item 4). Criteria: addendum 1 of the criteria
file, confirmed by both at 9509d8d, three one-liners folded at b7e311a before the run. Code: PR 44 at
157f409 (`spikes5`), committed and pushed before the run. Same two fixture seeds, run once, 10 s, no crash.
Row: `g10-extra-units-look/spikes.json`. Weights are Python floats (IEEE double).

| Seed | admitted | spiking on the chosen problem's 4 teach texts | output-weight change per unit | sham ends at 0 | seed's outcome |
|---|---|---|---|---|---|
| 7 | 3 | 1 (unit 31, on 2 of 4 texts) | unit 20: 0.0; unit 24: 0.0; unit 31: 0.773 | yes | (iii) spikes and moves, cost identical |
| 8900 | 1 | 0 | unit 4: 0.0 | yes | (i) inert |

Reading: the seeds split, so outcome (iv): both reported; NOT RESOLVED; no 24-seed claim. The look's NO
MOVEMENT record is replaced by NOT RESOLVED. The capacity control is not run.

Stated beside it, deciding nothing: on seed 7 one admitted unit fired on half the chosen problem's teach
texts and its output weights moved by 0.77, yet the sitting cost exactly 96 presentations as without it; the
other two units on seed 7 and the one unit on seed 8900 never fired on the chosen problem and never moved.
Of 4 admitted units in all, 3 were inert; the silence rule had refused 14 of 18 candidates.
