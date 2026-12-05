# Reservoir weight scale and gain, measure only: pre-data text r0 (for reviewers C+D, 2026-12-05)

**Owner approval.** Luan, 2026-12-05 21:44Z, "Yes I approve it". This answers the coordinator's 20:54Z
question, which included "measure the reservoir weight scale and gain on test seeds only". That approval is
option 1 of `D2-OPTION-B-NOTE-1205.md` (D-355 option (b), measure only).

**What this does and does not touch.** Nothing on the live brain changes. TUNED, `PD_POOL_CONFIG`, make_pool's
grid and every saved reservoir record stay as they are.

**What follows from the result.** Adopting any setting needs its own pre-registered campaign and Luan's own yes.

**Scripts:** `wg_measure.py` (band and memory) and `wg_read.py` (part P's rule), beside this file. Their shas
are in the commit message.

## 1. The levers and the pools

- **The pool.** Each arm starts from the brain's own reservoir, `make_reservoir(seed)` (TUNED: k 8, w 0.25,
  lambda 0.9, g 4, T_in 1, constant threshold 1.0). Only one thing is changed per arm.
- **Weight scale w.** The pool's own recurrent weights are scaled by w / 0.25. `_lsm_draw` draws its weights
  as uniform(-w, w) from one stream, so the scaled weights are the same draw at the new w, with the same mask
  (checked: `pre` equal, weights x2 at w 0.5).
- **Gain g.** g is the multiplier on the external drive. Mask, weights and encoder are unchanged.
- **Pools are built directly.** `make_pool` refuses values outside G1(b)'s grid (w 0.25/0.5/1.0, g 1/2/4/8),
  so pools are built as `KernelLsmPool(pre, w_scaled, cfg, "carried", w_in, window=0)`. The TUNED arm IS
  `make_reservoir(seed)`.
- **Disclosed: these settings are off the grid.** That is why this is measurement only. Adopting one would
  also need the grid changed.
- **Disclosed: what TUNED was chosen on.** G1(b) picked TUNED by its D (carried minus settled) and D_task
  ordering, over a manifest of 32 drawn configurations (`specs/022-unified-brain-arc/evidence/
  g1b-pool-selection.md` section 2.5). Nothing there claims TUNED maximizes memory capacity or criticality.

## 2. Smoke disclosure (code checks on brain seed 0, a fixture seed; not data, not recorded)

The smokes saw these numbers, and they are written here so the reviewers know what the author has seen:
- **sigma_damage:** w 0.25 read 0.371, w 0.75 read 0.926, w 0.875 read 0.996, w 1.0 read 1.043.
  g 8 read 0.293 and g 16 read 0.264 (52 pairs, below the floor).
- **E1 memory capacity at w 0.875 against TUNED:**
  - rank1: 1.088 against 0.266, at matched rates 0.208 and 0.205;
  - multi: 1.145 against 0.646.
- **Neuter at w 0.875** (recurrence zeroed): 0.059 on rank1 and 0.425 on multi.

One seed says nothing about the sign across seeds. This is why the design below carries a rate control and an
attribution rule, and why the effect size is fixed before the confirmatory seeds and not from these numbers.

## 3. Part P: the band finder (task-free)

**Grids** (a dated r0 choice, informed by the smoke):
- w at g 4: {0.25, 0.375, 0.5, 0.5625, 0.625, 0.6875, 0.75, 0.8125, 0.875, 0.9375, 1.0};
- g at w 0.25: {4, 6, 8, 12, 16}.

**Instrument.** The D2 re-probe's instrument is used unchanged:
- `d2_sweep.damage_trace`, the bootstrap upper bound, the pairs floor 60, kick sets A and B;
- the band (0.95, 1.02) from `CriticalityRegulator`;
- both reds on the seed (self-loop, k32/w1/g8 witness), which must fire on every seed or part P is VOID;
- an opening check that the TUNED arm's sigma on kick set A equals the D2 sweep's incumbent read bit for bit.

**Rule (`wg_read.py`), per lever.**
- A setting is confirmed on a seed if sigma is in the band on A and on B, with >= 60 pairs on each.
- The lever's value is the setting confirmed on the most seeds; a tie goes to the smaller value.
  - If it is confirmed on >= 6 of 8 seeds, the label is **IN BAND**.
  - Otherwise, if every setting's median A sigma is below 0.95, the label is **NOT REACHED**, and that lever
    goes no further.
  - Otherwise, the setting whose median A sigma is nearest 0.985 is taken, with the label **NEAR-BAND**. It
    goes to part M, and its label carries into every claim.

**Seeds and cost.** 8 fresh brain seeds from the board (part P's line). The cost is about 30 s per seed.

## 4. Part M: the memory read (pool level)

**Streams.** E1's wiring-visible streams rank1 and multi (`e1_run.stream`, 600 ticks, read at gain 1.0, MC
from `e1_run.capacity`). The wake MC is not used: it reads input pass-through, not memory (join pilot 5a).

**Arms per seed and stream:**
- **TUNED:** `make_reservoir(seed)`.
- **CRIT:** w* (or g*) from part P.
- **RATE:** TUNED weights with a constant threshold matched to CRIT's firing rate, using E1's own rule
  (`e1_run.rate_matched`; UNMATCHED is flagged).
- **NEUTER:** CRIT with recurrence zeroed. Report only.
- If both levers pass part P, each lever is its own CRIT arm and its own family of contrasts.

**Contrasts, one-sided, per stream.**
- **C1 (memory):** d = MC(CRIT) - MC(TUNED).
- **C2 (attribution):** d_rm = MC(CRIT) - MC(RATE).

**Claim.** "The in-band pool holds more memory than TUNED" is made on a stream only if both C1 and C2 cross. If
C1 crosses and C2 does not, the label is "more memory, not shown to be beyond the firing rate".

**Harm.** The cap labels from D3 apply. HARM means a futility stop, or the cap reached with a 97.5% upper bound
below 0. Anything else that does not cross is NO-HARM NOT SHOWN (powered) or INCONCLUSIVE, by the P8
amendment's mde rule.

**Sequential design.** `docs/handoff/d3/seq_design_r3.py` (edb169deba08), alpha 0.025 split over the two streams
(Bonferroni, 0.0125 each), delta 0.10 (E1's margin), power 0.8.

**Planning SD.** The planning SD comes from a pilot of part M on part P's 8 seeds. Those rows are dev, report
only, and those seeds are not reused confirmatorily. The cap and looks are then fixed in one dated line here,
checked by `seq_design_r3.guard`, and confirmed by C+D before any confirmatory seed. A reader `wg_mem_read.py`
is committed with that line.

**Seeds.** A confirmatory block from the board, sized by the cap. The cost is under 2 s per seed and stream,
plus the rate bisection.

## 5. What a result does and does not license

- **A positive C1+C2** says only that a pool at w* (or g*) holds more E1 memory than TUNED on these streams. It
  does not say the posed problems improve. The posed-problem read is only on problems the PR 31 census labels
  REACHES ANSWERS, in a later pre-registration.
- **It does not say TUNED should change.** That re-opens G1(b), G1(c), the G5 D1 pins, E1, and D3's
  "constant stays". It also changes `params_crc`, so saved reservoir records refuse restore. Any change goes
  to Luan.
- **A null or harm** is recorded in P8 amendment form, with nothing deleted. The incumbent stays.

## 6. Not done here

- No src change.
- No live brain, no lake, no posed problem.
- No change to TUNED or the grid.
- Nothing about D2's mask selector (it is null at 256 units).
