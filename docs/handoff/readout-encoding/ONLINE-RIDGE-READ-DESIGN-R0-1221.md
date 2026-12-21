# T131 readout-encoding row: an online ridge read of pool `v` (DESIGN r0, 2026-12-21)

Status: design and a pre-registered gate on FRESH fixtures. No fixture rows exist yet. No code is built, no live
default changes, and no G5 arm changes. Successor to `event.v3/vgraded`, whose dev gate was NOT MET
(`graded-read-1221/RESULT-DEV-GATE-1221.md`).

## Why
- The deposit rule on standardized `v` missed its gate in carry mode: 0.885 against a bar of 0.95.
  - G5's batch ridge on the same data scored 1.000.
  - Post-hoc, the same deposit on whitened `v` scored 0.980.
  - So the missing piece is what the ridge gets from the inverse covariance.
- G5 sections 17-20 (PR 25 at 7d83a0167): with slower-leaking units, the ridge also reads i.S1C0 at F=64 (neuter_carry
  0.994-1.000). G5's reading: the gating item is now a usable online graded reader, not the pool.

## The candidate (code name `event.v3/vrls`, not built)
- **Input.** Same as vgraded: z = (v - m)/(s + 1e-9), with running Welford statistics over the teach stream (each
  percept counted first), no forgetting.
- **Rule.** Recursive least squares toward one-hot label targets.
  - It is the exact online form of a ridge with regulariser 1, the value in G5's ridge.
  - P0 = I and W0 = 0, with no bias line.
  - On each teach: g = Pz/(1 + z'Pz); W += (t - Wz) g'; P -= g (Pz)'.
  - It learns on every teach, right or wrong, and never decays anything: there is no forgetting factor.
  - Answer = argmax of Wz, with ties within 1e-9 going to the lowest index.
- **Cost.** O(N^2) state and work per teach, against O(N) for E.S1.
  - At N = 256 that is 65,536 numbers per reader and about 130k multiply-adds per teach.
  - It is bounded by the pool a reader reads, not by brain size.
  - Upgrade path if pools grow: a sketched preconditioner at O(Nm).
  - It is not chosen now, because no small subspace suffices on this data (dev record below).
- **Existing parts.** The repo has no RLS or online-ridge learner to reuse; `plasticity/oja_pca.py` extracts top
  components, which the dev record shows is not enough.
- **When built (r1).** The `reader_code` bind marker, READER_CODE_LIVE, the capacity certificate refusal and the
  rest of event.v1/v2's dormancy, plus where the posed path reads `v`.

## Dev record (development only; exposed fixtures 261003-261018, used up for judging)
Scripts and outputs are in `graded-read-1221/successor-dev/`. These were run after vgraded's result and before
this design. All rows are the judged cell, i.S1C0.f16.

| candidate | carry | neuter_carry |
|---|---|---|
| normalized delta rule (NLMS, O(Nk)), step 0.5 (best carry of 4 sizes; best neuter 0.979 at 0.25) | 0.916 | 0.973 |
| NLMS step 0.5, with a bias line | 0.816 | 0.891 |
| top-m modes projected out, then NLMS, best m (4)* | 0.938 | 0.988 |
| top-m modes flattened to the next mode's scale, then deposit* | 0.979 (m = 128 of 256) | 0.984 |
| **RLS, regulariser 1** | **0.998** | **1.000** |
| RLS, regulariser 10 | 0.986 | 1.000 |

- Rows marked * use batch statistics and batch eigenvectors: dev ceilings for an online subspace rule, not rules.
- RLS's regulariser is G5's value, and the only other value tried scores lower. It was not tuned.
- The gate script was smoke-run on the exposed fixtures: `successor-dev/vrls_gate-exposed.txt`.
  - It reproduced RLS 0.998 / 1.000 and the ridge's 1.000 / 1.000.
  - Its label-permutation null sat at 0.52.

## Gate (pre-registered; FRESH fixtures)
**Data.**
- 16 fresh fixture seeds, claimed on the board by the coordinator before any dump: S .. S+15.
- Dumps come from `graded-read-1221/vdump.py.txt` (unchanged), run on PR 25 at 8e4005910 (the pool vgraded used),
  TUNED pool, beta 0: `vdump.py.txt CELL SEED 0 0 1 1 OUT.npz`, with a scratch NORD_HOME and SNDL_LIVE_HOME_GUARD=1.
- Cells: i.S1C0.f16 is judged. i.S1C0.f64, i.S1C1.f16 and i.S1C1.f64 are report only.
- **Void** if any dump's ridge recomputed from its npz differs from its json, or if the run's recorded PR 25 head
  (`HEAD.txt` beside the dumps, from `git rev-parse HEAD`) is not 8e4005910. A missing dump stops the gate.

**Rule under test.** `graded-read-1221/vrls_gate.py.txt` `rls()` as committed with this design: one pass over the
240 teach episodes in stream order, scored on the 32 held episodes.

**Prediction.** On i.S1C0.f16, over the 16 fresh fixtures, in BOTH carry and neuter_carry:
- (a) the mean held accuracy is **>= 0.95**;
- (b) the mean is **within 0.03 of G5's ridge on the same dumps**. This tests that the online form matches the batch
  ridge on the same stream (lens C's anchor).

**MET** if (a) and (b) hold in both modes. Otherwise **NOT MET**, and the candidate stops at r0. If the ridge itself
is below 0.95 in a mode, that is reported; the verdict still follows (a) and (b).

**Reported, not judged.**
- A label-permutation null.
- The same rule on the binary spike read.
- F=64 and S1C1.
- Paired against unpaired teach subsets of equal size (lens C's construction), for RLS and the ridge.

## G5's pairing flag
- i.S1C0's streams are paired on both sides by construction: G2's B3 check, `taught_problems.check_b3_if`. So this
  block keeps the c=0/c=1 identical-filler pairing in teach and held, and the epoch order.
- The 0.95 bar is a statement about that paired design only.
- What the bar means without pairing comes from the unpaired-subset report. If RLS stays within 0.03 of the ridge
  there (exposed smoke: unpaired 0.912 carry against the ridge's 0.918), the online reader does not lean on the
  pairing the way the deposit did.
- A claim about unpaired streams still needs its own run.

## Ambition (raising-ambition, self-applied)
- **Axis:** depth. Online least squares is the field's standard online readout (FORCE / RLS).
- **Rung picked:** an online ridge judged on fresh fixtures against the batch ridge on the same stream.
- **Next rung up:** an O(Nm) sketched preconditioner that matches RLS at pool sizes of 10^4 and up. Ruled out for
  now because P2 says "better" needs a measurement that exists: no m is measured, and the dev record shows m would
  be about N/2 on this data.
- **Outside judge:** held accuracy on fresh fixtures, the same-stream batch ridge, and the label-permutation null.

## If MET (r1, owed)
- Build `event.v3/vrls` behind `reader_code`, with lenses C and D.
- Place the read on the posed path, before the episode-end reset.
- Add a no-forgetting bar: a second problem taught after S1C0 leaves S1C0's answers unchanged.
- G5's leak-heterogeneity pool row pairs with it on G5's own fresh seeds and pre-registration. G5's B1/B2 holds are
  G5's to lift.
