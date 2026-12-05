# PREREG-POOL-IR-1129 r1: the spiking pool's impulse response and memory curve in KERNEL TICKS: DRAFT, nothing frozen

Status: DRAFT r1, written 2026-11-29 by the poolir drafting lane (Sonnet 5.5) for item B4 of `ENGINE-REMAINING-1129.md`.
NOTHING WAS RUN to write this: no python, no pytest, no git, no shell beyond file reads. Every number below that I
worked out is tagged "hand-computed". A fact I did not read in a file is tagged HYPOTHESIS. Nothing is frozen; an Opus
review is owed; the file hash is not stated because I may not run a hasher (the orchestrator hashes the file as it
stands when it is sent to review). No result of the instrument in this text exists.

## 0. READ THIS FIRST: this folder already holds two finished pool-memory studies, in FRAMES

The open-work table row POOLIR (`ENGINE-REMAINING-1129.md`) says "NOT BUILT, no pre-registration read". The folder
`lanes\tickets\POOL-IR` (read, not duplicated) says otherwise:
- POOL-IR (`POOL-IR-PREREG.md` 31f37afb527a, `POOL-IR-RESULT.md`): white input, ten seeds, 4,000 saved frames after 256
  burn-in, features = the pool's per-frame output (the MEAN of the 8 kernel ticks, nine levels k/8), lags 0..32 FRAMES.
  Read result: m(0) 0.707, m(1) 0.098, m(2) 0.0089, nothing readable after lag 3; H_floor 2 and H_0.05 1 on every seed;
  MC corrected 0.1045 [0.1004, 0.1086], seed-to-seed SD 0.0071. The reset twin read the current frame better than the
  carried pool (m(0) 0.83 to 0.86 against 0.68 to 0.73), cause not measured.
- POOL-IR-2 (`POOL-IR-2-PREREG.md`, `POOL-IR-2-RESULT.md`): the same pool under the brain's own recorded input, ten seeds.
  Read result: no memory beyond the input itself; the pool-minus-reset reading is negative at most lags.
- Both ran on the detached tree `lanes\d14-nab-e0958ec3` (head e0958ec3), object `BrainReservoir(brain_seed).pool`, code
  `pool_ir.py` 971744f2bbec and `pool_ir2.py` 74a75b3d21a5. The int3 worktree (679990d3) has NO `BrainReservoir` and no
  `recording_seed(` in `src` (Grep, read this session): the D14 pool of those studies is not on int3.

So the question below is NOT "has the pool's memory ever been measured". It is the part those studies could not see:
**both read the 8-tick MEAN of a frame, so the per-tick structure, and any memory shorter than a frame, was averaged
away, and the lag axis was whole frames.** F1 of `ENGINE-GAP-ANALYSIS-1109.md` says the same thing ("lags of 1-32 frames"
there; D-446 spoke of kernel ticks). This draft reuses their instrument and controls and changes only the time axis
and the readout. The reviewer should also rule whether this row is worth running at all given those results (question
Q4 in section 10).

## 1. Question (one sentence)
On the spiking pool as the kernel runs it, how many KERNEL TICKS after an input does a linear readout of the pool's
own tick-level output (and, secondarily, its membrane state) still recover that input, beyond what a matched control
recovers by chance, and how much of that comes from the recurrent wiring rather than from the membrane decay alone?

Secondary (descriptive, not tested): the impulse response itself, the divergence in ticks between a pool and its
copy that differ by one input pulse (section 5, E2).

## 2. Object and what is read in code (read this session, not run)
- `recurrent_pool.py` (int3, 679990d3): `KernelLsmPool(LsmPool)`, `CARRIERS = ("v","s","acc")`, `THR = LSM_THRESH` (1.0),
  `DELAY = 1`, `REFRAC_TICKS = 0`, decay = the config `lambda`, delay 1 on every edge, no refractory period. `step(u)`
  runs ONE kernel tick and returns the fired mask as float64; `percept_drive(u)` calls `_tick(u)` T_in times with the
  SAME u and returns the mean (so the per-tick raster exists inside the pool and is simply never returned);
  `pool.observer` is called with the activity of every tick; `v`, `s`, `acc` are readable properties;
  `__deepcopy__` exists (section 891) which is what E2 needs; `reset_carriers()` rebuilds state over the same table.
- Config of the pool the earlier studies measured: `R_B3_WITNESS["lsm"]` = k 32, w 1.0, lambda 0.9, g 8, T_in 8 (the
  POOL-IR design names it; the dict is in the module). N = 256 units, N_IN = 64. `make_pool("lsm", config,
  recording_seed, form, window=0)` builds it (read). HYPOTHESIS: the int3 "default" pool is this witness config; the
  default brain's config on int3 was NOT read (question Q2).
- 8 ticks per frame, so 0.9 per tick is 0.9^8 = 0.43 per frame (hand-computed; D-446's figure, quoted in F1).
- The tick-level hooks need NO edit under `src`: call `pool.step(u)` directly, or set `pool.observer`. Nothing here
  touches `brainstem/` or the live lake.

## 3. Arms and controls
Every arm goes through the SAME readout code (ridge on standardised columns, blocked CV inside training, floor from
circular shifts, as POOL-IR R4; reused by import of the pinned `pool_ir.py`, HYPOTHESIS: its scorer functions
`score_lag`, `horizon`, floor logic as NAMED in PREREG R4 are importable unchanged; I read the PREREG, not the code).

REGIMES (two, both registered):
- W (tick-white): a fresh i.i.d. input percept every kernel tick (`random_percepts`-style, `u = W_in x`), fed with
  `step(u)`. Lag axis = ticks, 0..64 (8 frames, hand-computed). This is the impulse-response regime; it is NOT how
  the pool is used (the brain holds one u for 8 ticks). PRIMARY.
- H (held-8): one i.i.d. percept per frame held 8 ticks, as the pool is used. Per-tick raster columns (8 ticks x 256
  = 2,048 columns, hand-computed) against targets of frame f-j, j = 0..32. This re-asks POOL-IR with the tick structure
  kept instead of averaged. SECONDARY, descriptive.

ARMS (features = the pool's fired vector at the readout tick; secondary feature set F2 = the membrane `v` at the
readout tick, an instrument-only upper bound that no consumer of the pool sees):
- A1 default pool, form "carried", window 0.
- A2 reset twin: state reset before every tick (regime W) or every frame (regime H, form "reset"). The neuter of
  carried state. In W it is memoryless by construction, so it certifies the readout, not the pool.
- A3 shuffled-input control: the pool is driven by a time-shuffled copy of the stream while targets keep the original
  order, shuffle seed registered. Any reading above its floor at any lag, including lag 0, is leakage in the pipeline.
- A4 attribution (P8 item 3): recurrence-neutered twin, same encoder and decay, recurrent weight table zeroed
  (HYPOTHESIS: `KernelLsmPool(pre, w, ...)` takes the weight array directly, so zeros are constructible; `canonical`
  only restricts `make_pool`'s grid). What A1 reads beyond A4 is carried by the wiring, what A4 reads is the membrane.
- A5 known-direction twin: lambda 0.5 against 0.9 (both are on the grid), stated before data: the 0.9 pool reads at
  least as far as the 0.5 pool. HYPOTHESIS: `v = lambda * v + input`, so a larger lambda keeps more; the kernel's
  decay line was not read. If the ordering fails, the instrument is RED (section 4).

SERIES controls through the same readout (as POOL-IR, now in ticks): `input` (the 64 input values, regime W: memoryless
beyond lag 0), `delay` (the 8 targets at lags 0..4 ticks as columns; known memory of 5 ticks, chosen NOT equal to the
frame length 8 so it cannot coincide with a frame boundary), `delay_ahead` (target advanced one tick, the future-leak
check), `delay_noise` and `mixed` at the pool's width 256.

## 4. The reachable red (P8 item 1) and the positive control
CRITERION: an arm "carries memory at lag L ticks" iff its corrected m(L) is above its own circular-shift floor, and the
tick horizon H_tick is the last lag of the first unbroken run above the floor (POOL-IR R4, unit changed to ticks).
REACHABLE RED, constructed and recorded: (i) A2 and A3 must give H_tick = 0 and no lag at or above the readable line
on every seed; a lag above it is an instrument failure. (ii) `input` in regime W must give m(0) > 0.99 and nothing
above the line beyond lag 0. (iii) `delay_ahead` must NOT read lag 0. (iv) A5's ordering. (v) Identity plumbing check,
written before data: the mean over 8 consecutive per-tick rasters of a frame equals `percept_drive`'s output on the
same pool and u, bit for bit (it is the same sum by the code read above; hand-reasoned only). Any of (i)-(v) red voids the
pool rows of the run, as POOL-IR R5.1 did, and is reported as void.
POSITIVE CONTROL ON AN INPUT WITH KNOWN MEMORY, two of them: (a) `delay` and `delay_noise`: exact memory of 5 ticks,
expected m about 1.0 on lags 0..4 and at the floor beyond (POOL-IR's delay controls read 1.0000 up to lag 7 and 0.0015
at lag 8, measured there); (b) PLANTED THROUGH THE POOL: drive u(t) = x(t) + rho x(t-5) with rho a registered constant,
so the pool's own output reads lag 5 only because the input contains it. The pipeline passes through the real kernel and
must show a reading at lag 5 above the floor and ordered with rho (two rho values). HYPOTHESIS for the reviewer: rho
0.5 and 1.0 are placeholders, to be fixed with the builder's smoke test, before data.

## 5. Endpoints
- E1 (the one test): MC_tick = the sum of corrected m(L) over lags 1..64 ticks, regime W, features F1, arm A1, minus the
  same quantity of arm A3 on the same seed (a control that reads about zero by construction, so E1 is in effect "A1's
  corrected capacity exceeds delta"; said plainly). Paired by seed.
- E2 (descriptive): per-seed A1 impulse response: from one settled state, deep-copy the pool; copy B gets a one-tick
  pulse (registered unit-direction, registered size) and copy A does not; D(t) = the Hamming distance between the two
  fired vectors and the max-norm of v difference, t = 1..64 ticks; summarised as the first tick at which D is zero for
  8 consecutive ticks (or "not reached by 64"). Deterministic integer arithmetic, so a divergence that never closes is
  a statement about the pool, not noise. HYPOTHESIS: a chaotic regime keeps D above zero; not read.
- E3 (descriptive): A1 minus A4 (attribution) per lag; regime H curves in frames beside POOL-IR's.
- No pass or fail is registered for the pool. E1 is a threshold question only because P1 forces one (section 6).

## 6. Sample size (P1)
Fields required by the P1 amendment, each stated or declared unset:
- MEASURED SD: **NOT AVAILABLE. A pilot SD is required and the plan cannot be completed without it.** The only SD in
  hand is POOL-IR's 0.0071 (seed-to-seed SD of MC corrected, ten seeds, in FRAMES, white input, mean-of-8-ticks features).
  It belongs to a different measurand and is NOT used as this row's SD. I do not invent one.
- PILOT: seeds disjoint from every seed used so far (0..9 in both earlier studies, 99 plumbing, 100 development);
  proposal 1000 to 1005 (six seeds, five degrees of freedom: a placeholder for the reviewer). The pilot reports the
  paired SD of E1. A convention proposed by me, not derived: the plan uses the UPPER one-sided 80 percent limit of the
  pilot SD, because five degrees of freedom leave the SD loose. The chi-square value is not stated here.
- EFFECT the claim needs, delta: **NOT DERIVED.** Candidate placeholder 0.05 in corrected-MC units, carried from POOL-IR's
  per-lag "readable" line; applying a per-lag line to a sum over 64 lags is my choice and is for the reviewer or owner. For
  scale only, POOL-IR's frame result had MC corrected 0.1045 (a different quantity).
- FIXED-SAMPLE TARGET at power .8, one-sided .05: n_fixed = (z_alpha + z_beta)^2 (SD / delta)^2 plus a small-sample
  t correction, with z_alpha 1.645 and z_beta 0.842 (so (1.645 + 0.842)^2 = 6.185, hand-computed). The number of
  seeds cannot be written until SD and delta are fixed. ONE primary endpoint (E1), E2 and E3 untested: no multiplicity
  correction is needed, alpha stays .05; stated so the gate can read it.
- LOOKS (proposed, sequential, since a seed takes minutes and seeds are independent): three looks at seed blocks of
  one third, two thirds and all of n_fixed, rounded up; the exact blocks wait on n_fixed.
- SPENDING FUNCTION: Lan-DeMets O'Brien-Fleming, one-sided .05 (the P1 amendment's example). Boundaries per look: not
  computed here; owed by the simulation.
- FUTILITY: non-binding, taken ONLY at the look at or past n_fixed (P1 item 2: before that look the campaign continues),
  and a stop there reports the mde at the seed count reached; INCONCLUSIVE unless that mde is at or below delta
  (P8 item 4).
- HARD CAP: n_fixed times the design's inflation factor from the simulation, so power at the cap stays at least .8.
  The factor is NOT stated: I did not read it and will not recall it. Owed by the simulation.
- GUARD OWED BEFORE ANY RUN: the simulation (planted null keeps the false-positive rate; a planted effect of size delta
  crosses with the stated power) per the P1 Honesty guard. Not run.
- ONE-SHOT ALTERNATIVE if the reviewer rules sequential is overkill for a measurement: a fixed count at n_fixed, power
  stated before data, a result at an underpowered count INCONCLUSIVE (P1 item 3). My recommendation: sequential, because
  the SD is unknown and a pilot SD from five degrees of freedom can be badly low.
- SEED COUNT HABIT IS NOT A PLAN: the ten seeds of the earlier studies are not a reason for ten here.

## 7. Run protocol (proposal; the builder owes the details)
Interpreter and thread settings as POOL-IR R3 (free-threaded 3.14.6, BLAS threads 1), throwaway `NORD_HOME`, one seed
per process, CPU, pinned tree identity before and after each child as in the earlier instruments. TREE: question Q2.
Burn-in 2,048 ticks (256 frames x 8, hand-computed) before saved ticks. Stream length proposal: 32,000 ticks (4,000
frames x 8, hand-computed), 3,000 frames (24,000 ticks) training and 1,000 frames (8,000 ticks) held out, contiguous,
held-out last. Floor shifts at least 4,000 ticks (500 frames x 8, hand-computed). All of these are placeholders until
the pilot shows the readout resolution; they are fixed before the registered seeds and not changed after. Determinism
check as POOL-IR R5.6 (the arithmetic is integer accumulation, so byte-equal repeats are expected, HYPOTHESIS for the
tick raster; the earlier determinism passed on the per-frame output). Cost: HYPOTHESIS that regime H's 2,048 columns
cost much more per ridge fit than 256; a timing on one pilot seed comes first. No number of the registered run is read
before all seed tables exist, except the early read of the controls on the first seed (POOL-IR R5.0 rule, reused).

## 8. Scope limit
One pool configuration (the witness config unless Q2 changes it), one pool realization per seed, linear (ridge)
readout of 256 fired bits per tick or of `v`, two registered input regimes of which neither is the brain's own slow
percept, CPU, lags 0..64 ticks (regime W) and 0..32 frames (regime H). Not a brain run, not the grower, not recorded
input, not a transport or return arm.

## 9. What the result may and may not license
MAY: state the carried memory of this pool in kernel ticks with its floor, controls and attribution; set a lag for
G1C-NEW's gate-2 planted positive in frames AND in ticks; give the pilot variance for a later pool-variant comparison
(RES-MEM); say whether the frame-level reading of POOL-IR hid sub-frame structure (regime H against POOL-IR).
MAY NOT: credit or debit D14 or the grower; say the pool "has no memory" (a linear readout of these features at this
size and scale is a lower bound only; a tick reading above the line is a lower bound too); decide the F1 fill (SFA,
decay spread, readout feedback) or F2; transfer to other configs, to the brain's slow input, to a different pool
build; count as a null for P8 deletion purposes (it is a measurement, owned by no method). No arm is called better,
worse, inferior or harmful: readings are reported as readings.

## 10. Questions for the reviewer (rule before anything is frozen)
Q1 (the one asked for). D-446 is quoted in the work table as "no recording before D14". I could NOT find its text: no hit in
   the int3 worktree's md, txt or py files, and the gap analysis cites it only for the 0.9-per-tick figure. HYPOTHESIS
   about its scope. Does it cover a pool-only instrument? Points for the ruling: (a) this row records no brain run and no
   recorded input, it drives the pool directly with synthetic streams, as POOL-IR did; (b) POOL-IR-2 DID record the
   brain's input, after D-446 (it ran 2026-11-13 to 14) and under a D14 hold (D-530), so either D-446 did not bar it
   or it was disclosed as outside the ruling: the reviewer should read how; (c) "recording" in D-446 may mean the D14
   campaign's recording of experiment runs, not a pool probe; (d) regime W is the more distant from the brain
   (synthetic per-tick drive), regime H the nearer. If D-446 covers it, the draft stops at this stage.
Q2. Tree and object. The earlier studies used the d14-nab tree's `BrainReservoir`; int3 has none. Run on int3's
   `make_pool` witness config, or on d14-nab for continuity, or both? What is the int3 default pool's config (not read)?
Q3. Is the tick axis worth running given POOL-IR and POOL-IR-2 (section 0)? If the answer is only needed for RES-MEM
   baselines, is a cheaper E2-only impulse response enough, with E1 dropped?
Q4. delta: what is the smallest tick-level capacity worth calling memory? Placeholder 0.05 is mine.
Q5. Is A3 (shuffled input, about zero by construction) a strong enough contrast for E1, or should E1 contrast A1 with
   A4 (recurrence-neutered) instead, which is a real comparison with a non-zero control but answers a narrower question?
Q6. Sequential or one-shot (section 6)? Pilot size and the upper-limit SD convention.
Q7. Regime W is an instrument regime, not an as-built regime: keep it as PRIMARY, or make regime H primary and W the
   attribution tool?
Q8. Reuse by import of the pinned `pool_ir.py` versus a new file: the pinned file registers a tree and a frames stream
   for d14-nab, so it cannot be imported unchanged for int3 (HYPOTHESIS, from the PREREG's registry description).
Q9. Authorship rule (POOL-IR R1 recorded who wrote what): the builder lane and the review count are not decided here.

## 11. Disclosures
- I read POOL-IR and POOL-IR-2's prereg, result and design notes before writing; their results shaped the expectation
  that the carried pool reads little beyond a few frames. No expectation of any tick value or floor is written.
- Not read: `pool_ir.py`, `pool_ir2.py`, `kernel_tick.py` in full, D-446's text, the int3 default brain config.
- No file was written other than this one. No `*.jsonl`, no D14 ticket folder, no `brainstem/` file was opened.
