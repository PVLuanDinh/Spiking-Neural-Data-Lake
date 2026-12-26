# Order-carrying code for the posed reader: design r0 (Dec 15)

Asked by the coordinator after G5 design 7i (PR 91 f2fc1c70). G5's lenses chose a new code over amending Q's parts.
Status: r0, for lenses C+D. Builds on PR 93 (E.S1 behind `reader_code`, label_margin_v1 + band on marked binds).

## Problem
Both Q parts (ii.xor, ii.twin) are order-only: every item has the same four words, and only their order sets the
label. The text reaches the pool as a 52-line PSP-of-rank code (inseparable_problem.code), so order lives in input
AMPLITUDES. The pool's percept is one tick (T_in 1), so the binary fired mask keeps little of it: at the posed read,
the 4 orders give 3-4 distinct masks, 1-4 lines apart (event-reader-gap-1215/GAP-1215.md). E.S1 reads that mask and
cannot separate ii.xor; R keeps order in its rank code, but its PSP window (t_post 256, tau 8) weights only the
latest ranks.

## Dev probe (exposed fixture seeds 9901-9903 only; /mnt/project-files/t131/order-code-1215/, probe2.py.txt
sha256 2bb819ab...)
Pool = pd_pool(seed, "reset") (the factory reservoir), the turn's input held for K ticks from reset. Codes:
M1 = tick-1 mask (E.S1 today); CAT_K = the K per-tick masks concatenated (256K lines); ANY_K = fired at any of K ticks.
Reader = EventCodeLearner on 2 labels, label-taught UNGATED for 60 epochs (an upper bound, not the posed route).
- M1: 3-4 distinct percepts; ii.xor 0.75 / 1.0 / 0.75.
- CAT_2, CAT_4, CAT_8: 4 distinct percepts and acc 1.0 on BOTH parts on all three seeds.
- ANY_4 fails 9903 ii.xor (constant); ANY_8 passes. The union loses the tick order CAT keeps.
Recurrence at tick 2 turns input amplitude (order) into which units fire when; one more tick is enough here.

## Proposal: code "event.v2/ticks" (E.T_K)
- The reader reads K per-tick fired masks of the turn, concatenated: line (t, i) = 1 iff pool unit i spiked at tick t
  of the read, t = 1..K. Same EventCodeLearner rule over 256K lines (every active line has the one kernel;
  silent lines inert; D1 per active line; margin scaled by k).
- Pool path unchanged (byte-identical for every existing actor): tick 1 IS the pool's own percept at T_in 1, from the
  existing `pool_features` call, and the fork advances exactly as today. Ticks 2..K are read on a scratch deepcopy
  of the fork after that call, driven by the same input and feed, then discarded. Nothing reaches the live pool
  or the lake (the fork rule F32 already holds).
- K = 2 proposed (smallest K that separated all 6 cells; cost 1 extra pool tick + one fork copy per turn).
  K = 4 as a disclosed alternative if C+D want headroom. K is part of the code name (event.v2/ticks2), one-way.
- Marker: `reader_code = event.v2/ticks2`; the same form rules as event.v1 (label_margin_v1 + band allowed; no
  composite, teach_key, PA1; return rows at delay 0); READER_CODE_LIVE refuses it on the live home.

## Pre-data reds (from the coordinator's row)
1. Four orders give distinct held percepts under the code on 9901-9903 (both parts) - a red on the fixture seeds,
   and a planted red: the same red under event.v1 must fail on at least one seed (it does at 9901: 3 distinct).
2. Release (a)-(d) passes for BOTH parts under label_margin_v1 + band through the posed path on 9901-9903 (G5's
   q_gate on its PR); shuffled twin via G5's shuffle_labels=True; R and E.S1 scored the same way as plants.
3. Same reader in every arm, the code change disclosed in each row; 7c door parity re-run (the door module
   re-collected with the new marker, as for event.v1).
4. Its own seed block for any counted read (claimed by the coordinator); a fresh D2-PC block (the reader change
   voids D2-PC's reach).

## Open questions for C+D
- Q1: K = 2 or 4? (2 is minimal on 3 fixture seeds; the bar is on those same seeds.)
- Q2: lookahead ticks on a scratch copy (pool path byte-identical) vs advancing the fork K ticks per turn (simpler,
  but changes every multi-turn read's carried state for marked actors only).
- Q3: is "pool unit i spiked at tick t" read from the step's returned activity enough (the probe did), or must the
  code name the kernel's spike record explicitly?

## r1 (04:2xZ): lenses C+D joint ruling, folded (CONFIRM-for-build after these)
- Q1: K = 2, fixed now (code `event.v2/ticks2`). CAT_4 is a dev row only; if K = 2 fails on fresh seeds, K = 4 needs a
  new design and a new block. Q2: scratch copy. Q3: the step's returned mask (KernelLsmPool.step returns the fired
  mask as float64, binary) is the spike record; a red ties the scratch ticks to `step`.
- Hook (lens D): inside PosedActor._turn_features, after the LAST turn only, gated on the v2 code:
  scratch = deepcopy(pool) with observer None (refused otherwise); K-1 further `pool_features(scratch, text, feed)`
  calls with the same input and feed; a reader method cuts EACH tick to the born width B = n_in // K, then
  concatenates. Unmarked and v1 actors never take the branch. g5_readout_cells (a receipt file) is not edited.
- Break list with reds: _reader_learner at PD_H x K; actor init w_feed / pool.n checks and _effect's pool.n check
  against B; line stamp (born B, K); behaviour probe built at PD_H x K; reader_d1 accepts v2; marker accepts v2;
  READER_CODE_LIVE refuses v2; posed_keys names the code; capacity certificate refuses (as for v1); joins: per-tick
  born cut (an open learner on a joined pool refused as today).
- Bars 1-2 on 9901-9903 are FIXTURE checks (the held split is the 4 taught texts x 4), read through the posed path
  (fed fork, label_margin_v1 + band), with the minimum pairwise Hamming distance of the 4 percepts reported per seed
  and part. COUNTED bar before G5 uses the code: release (a)-(d) for BOTH parts through the posed path on every seed of
  a fresh block of n = 8 seeds claimed by the coordinator; any seed failing any clause = not released.
- shuffle_labels: per-episode random labels (each item's taught label drawn afresh per episode), never a consistent
  relabel of the 4 texts (a working code would learn that at 1.0).
- Plants (P8): event.v1 fails red 1 at 9901 (3 distinct in the probe's cell walk; read on the posed fork too); ANY_4
  fails 9903 ii.xor (dev row); mutation red: a variant that writes the scratch ticks back into the fork breaks the
  check that the fork state after the event equals the unmarked path's; P4b restart bit-equality extended to v2.
