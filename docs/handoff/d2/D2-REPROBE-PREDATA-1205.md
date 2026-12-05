# D2 re-probe under D-355 option (c): pre-data text (DRAFT for reviewers C+D, 2026-12-05)

Row D2: the reservoir's recurrent mask, selected by task-free criticality and small-world objectives. The
plan text is `docs/handoff/design-rows/D2/PREREG.md` on branch `claude/design-rows-docs-1205`. Its blocking
finding (section 0) and RULING D-355 are what this text carries out. Nothing has been run for it. Its seeds wait on
the board.

## 1. What D-355 asks, and the head it now means

D-355 (2026-11-06) parked D2 "until D3 merges", then asks for one thing: re-probe sigma against the mask on
the D3-stacked head, using the SAME reds and the SAME probe script (`probe_basis.py`, sha d559a0a25f22).
- **If the mask still cannot move sigma into the band:** D2 is a NULL at that scale (TUNED plus the head's
  threshold, mask only, 256 units) and is NOT built.
- **If it can:** the PREREG is re-issued with an engine-level read sized by power before GO.
- **Option (b), a w or g lever:** this changes the G1(b) TUNED campaign result, so it is asked only if (c) nulls.

**D3 is closed.** Reviewers C+D confirmed the outcome at 87c5e71e (A14 19:02Z): the constant threshold 1.0
stays, the per-tick rule and the ext-only twin are parked off every live path, and both await one re-test at
>= 2,560 units. The head D3 leaves behind is therefore the constant-threshold pool. PR 34 pins its default
digest equal to main f37dd1bf (`tests/test_d3_ext_threshold.py`). The live config is unchanged:
`PD_POOL_CONFIG == TUNED == {k 8, w 0.25, lambda 0.9, g 4, T_in 1}`, read from `g5_readout_cells`.

This re-probe has two consequences:
- It is the D-355 re-probe on the head that actually exists.
- It does not include the twin. The twin is not on the head, and reading it here would be a D3 question after
  D3 has closed.

## 2. Step 1: parity with the November basis (the script verbatim)

Run `docs/handoff/d2/probe_basis.py` exactly as written: sha d559a0a25f22, copied byte for byte from the
design-rows branch, seeds 100-103 hard-coded.
- **Why the same seeds:** D-355 names the same script, and the script fixes its seeds. The read is task-free,
  and it is compared with the November `probe_basis.json` (sha 90a6d23dd8b1). It is a parity read, not a claim.
  Seeds 100-103 are already exposed by the November run. The board decides whether a repeat needs a line
  (asked of the coordinator).
- **Instrument check (VOID if either fails, on every seed):**
  - the supercritical witness k32/w1/g8 reads sigma_damage > 1.02;
  - the self-loop mask reads < 0.95.
  A VOID stops the re-probe. Nothing is concluded from a sweep whose reds do not fire.
- **Parity, report only:** each row is set beside its November value. Since then the kernel pool has replaced
  int3's pool on main, so exact equality is not expected. A move larger than 0.05 on any mask is named in the
  result. It does not decide anything, because step 2 does.

## 3. Step 2: the mask space (the decision)

Four hand-picked masks do not show that "the mask cannot". `d2_sweep.py` (sha d346da2915e3) reads 46 pools per
seed, all at the incumbent's weights w0 (same multiset, same positions per row), the same k = 8, and TUNED.

The 44 candidate masks:
- the incumbent draw;
- 32 independent random in-degree-8 draws;
- the ring and small world at beta {0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0};
- modular masks at block size {8, 16, 32}: every input comes from the unit's own block. This is the clustering
  extreme, and the one most able to make inputs coincide;
- a Zipf hub mask, with out-degree concentrated on a few units.

The other two pools per seed are the two reds: the self-loop mask and the k32/w1/g8 witness.

- **Estimator:** `probe_basis.sigma_damage`, unchanged. `damage_trace` keeps its pairs per kick, so a
  percentile bootstrap over kicks (2,000 draws, seeded per seed) gives a 97.5% upper bound per pool.
  - Every read asserts that `damage_trace`'s pooled ratio equals `sigma_damage`'s bit for bit.
  - A smoke on DEV_SEED (not recorded) passed parity: incumbent 0.368, upper bound 0.483, 126 pairs, 1.6 s
    per pool.
- **Band:** `CriticalityRegulator`'s default (0.95, 1.02), read from its signature, not restated. The band
  transfer from undriven cascade sigma to driven damage sigma is disclosed, as in the PREREG section c. The two
  reds are its check.
- **Seeds:** 8 fresh recording seeds (<= 999,999), asked of the coordinator for the board. The sweep runs
  nothing until the board line is passed. The cost is about 75 s per seed, about 10 minutes on 4 cores.

### Decision rule (fixed before data)

| result | rule | consequence |
|---|---|---|
| VOID | a red fails on any seed (witness <= 1.02 or self-loop >= 0.95) | stop; the instrument is fixed, then re-run on fresh seeds |
| NULL | on every seed, every candidate's 97.5% upper bound is < 0.95 | D2 is NOT built; NULL-RECORD (section 4) |
| REACHES | on >= 6 of 8 seeds, at least one candidate's sigma_damage lies in [0.95, 1.02] | PREREG re-issued for GO (section 5) |
| INCONCLUSIVE | anything else | goes to C+D with the table; no build |

The REACHES rule asks about the existence of an admissible candidate per seed, because that is what the
selector needs. It is a point read, not an upper bound. The re-issued PREREG must then size M and the kick
battery so that the selector's sigma SE is <= 0.01, as PREREG section e already says.

## 4. If NULL: the record and the re-test

`NULL-RECORD: d2-criticality-mask | units=256 | ticks=<BURN + PERTURB x HORIZON = 1,632 per pool> | seeds=8 |
mde=<the largest upper bound read, as the gap to 0.95> | retest=PENDING since <head sha>`

The record goes in `specs/022-unified-brain-arc/evidence/`, with three notes:
- **Re-test axis = units** (the capacity mechanism, PREREG section c), so the re-test runs at 2,560 units. It is
  proposed to run in the same >= 2,560-unit campaign the D3 null record already owes, on the same pools, under
  one pre-registration: one campaign closes both rows.
- **Nothing is deleted.** D2 has no code. The incumbent draw is untouched (P4d).
- **The structural reason is disclosed, not used as the verdict:** at w 0.25 against threshold 1.0, recurrent input alone
  needs about four coincident spikes in one tick to fire a unit, and the drive does the rest. A mask can only
  rearrange who coincides.
- **Option (b)** (a w or g lever at fixed N·k) is then the owner question D-355 reserves. It changes the G1(b)
  TUNED result, so it is routed by the coordinator and not settled here.

## 5. If REACHES: what the re-issued PREREG must carry (today's inputs)

- **Selector and controls as in PREREG sections a and c:**
  - opt-in `mask="selected"`;
  - degree-preserving shuffle and incumbent as the two controls;
  - three neuters;
  - default unchanged until the lineage question Q4 is answered (a new law refuses every old reservoir record by
    `params_crc`).
- **Memory evidence:** pool-level only on E1's wiring-visible streams, rank1 and multi. Zeroing recurrence costs
  -0.241 and -0.124 there at gain 1 (D3 read). The wake MC is NOT memory evidence: it reads input pass-through,
  and zeroing recurrence raises it (join pilot 5a, coordinator note 19:24Z).
- **Posed-problem read:** only on problems the PR 31 census labels REACHES ANSWERS (1a2ad54e, seeds 100-107).
  As built, a one-turn, one-tick posed read resets the pool per event, so recurrence does not reach it. If the
  census leaves no such problem with three arms at equal budget, the engine outcome is NOT YET REACHABLE, and
  the row claims the pool read only (PREREG, engine part).
- Sized by power from a measured SD, sequential, with alpha spending, futility and a cap (P1 amendment). Seeds
  come from the board.

## 6. What this text does not do

- No src change.
- No live brain, no lake, no posed problem.
- No twin.
- No w or g change.
- Nothing about D2's later selector is decided here beyond section 5's carry-over.
