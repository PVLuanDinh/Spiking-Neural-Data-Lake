# T131 readout-encoding row: a graded membrane read of the pool (DESIGN r0, 2026-12-21)

Status: design and dev gate only. No board seed is used, and nothing here changes a live default or any G5 arm.

**Result, dated 2026-12-21: dev gate NOT MET (0.885 carry, 0.961 neuter_carry; bar 0.95). The candidate stops at r0.** See `graded-read-1221/RESULT-DEV-GATE-1221.md`.

## Why
G5 D1 follow-ups section 16 is on PR 25 at 8e400591, in `specs/022-unified-brain-arc/evidence/g5-d1-followups-DESIGN-1215.md`, with rows in `g5-d1-cg-1215/pool-vread/`. It is exploratory and was read by two lenses.
- A standardized batch ridge over the pool's membrane `v` at the episode end (after the probe tick) scores **1.000** on i.S1C0 at F=16 on all 16 fixtures 261003-261018, in both carry and neuter_carry.
- The one-tick spike read scores 0.70 (carry) and 0.80 (neuter_carry) on the same data.
- So the cue is held in membrane charge, and a spike reader drops it.

E.S1 reads spikes. G5 routed this to T131's readout-encoding row as a candidate (coordinator relay, 2026-12-21 08:47Z).

## The candidate (code name `event.v3/vgraded`, not built)
- **Input.** Per pool unit, its membrane `v` at the read tick, standardized by running per-unit statistics over the teach stream. The statistics are Welford mean and population sd, with no forgetting: every teach percept counts once, and nothing decays. Formula: `z = (v - m) / (s + 1e-9)`.
- **Rule.** E.S1's teaching rule with graded eligibility. Weights start at w0 = 0, with no bias line. On a teach, `W[target] += z`, and if the answer was wrong, `W[answer] -= z`. The answer is the argmax, with ties going to the lowest index.
  - With w0 = 0 the rule is scale-free, so it needs no learning rate.
  - It is O(N) per percept, like E.S1. Ridge is O(N^2) and does not scale to the brain's target size, so it is a dev ceiling only.
- Same dormant marker and refusals as event.v1/v2: the `reader_code` bind marker, READER_CODE_LIVE, the capacity certificate refusal, and so on. Where the posed path reads `v` (the probe tick, before the episode-end reset) is a design item for r1.

## Dev gate (exposed fixtures only, no claim). Prediction written BEFORE any run of this rule
**Data.**
- G5's `vread.py.txt`, byte for byte, plus three lines that dump the matrices it already builds. The copy is `graded-read-1221/vdump.py.txt`.
- It runs on PR 25 at 8e400591, TUNED pool, beta 0.
- Its scores must reproduce G5's rows exactly, or the gate is void.
- Cells: i.S1C0.f16 (judged); i.S1C0.f64, i.S1C1.f16 and i.S1C1.f64 (report only).
- Fixtures 261003-261018. Modes: carry and neuter_carry.

**Rule under test.** The online rule above, one pass over the 240 teach episodes in stream order, scored on the 32 held episodes. The final statistics standardize the held reads.

**Prediction.**
- On i.S1C0.f16, the mean held accuracy over the 16 fixtures is **>= 0.95 in both modes**, which is within 0.05 of the ridge's 1.000.
- **Falsified** if either mean is below 0.95. Then the candidate stops at r0.

**Reported, not judged.**
- The ridge (G5's function) and the same online rule on the binary spike read, per cell and mode.
- The online rule on F=64 and on S1C1. G5 found those limited by the pool and by linear readout, so no reader is expected to recover them.

## If the gate is met (r1, owed)
- Build the learner behind `reader_code`, with lenses C and D.
- Place the read tick on the posed path, and name which G5 cells could use it. A G5 arm needs G5's own dated amendment.
- Run a counted check on a fresh 8-seed board block (the coordinator claims it). Bars:
  - per-seed bars at i.S1C0.f16;
  - a pooled shuffled-label control;
  - a no-forgetting bar: S1C0 still answered after a second cell is taught, with no decay.
- Lens reads of the pre-data before any row.
