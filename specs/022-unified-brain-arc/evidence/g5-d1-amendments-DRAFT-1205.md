# DRAFT -- three dated PRE-DATA amendments for G5 Part D1 (2026-12-05)

**Status: DRAFT for cloud reviewers A and B. Not appended to `g5-readout-variants.md`.** When both reviewers
ack, the lead appends AMD-1..AMD-3 to the end of `g5-readout-variants.md`. That append adds lines and removes
none (the zero-removed-lines check). This file changes no frozen text, threshold, seed block or result.

Code these amendments describe: branch `claude/project-thread-2qdymg` (draft PR 25, UNCERTIFIED).
- 2afc430: the campaign instrument (A4).
- 8092784: the pool change (AMD-1) and the binding scope (AMD-3).

## 0. Why this is still pre-data

- No D1 confirmatory (11410-11417) or reserve (11418-11425) seed has been run or read. This rests on the
  2026-10-15 amendment's qualified A1 audit, and nothing on this branch runs a registered block. The
  campaign's admission refuses every registered block while `SOURCE_BINDING` is None, and it ships as None.
- D1 dev 11400-11407 stays EXPOSED (A1). It is on the campaign's spent ledger, together with 11456-11463,
  11472-11479 and 11500-11507.
- Every number produced on this branch is a fixture diagnostic. The seeds were 20261003-20261018 before
  8092784 and 261003-261018 after it. The live homes were decoy directories, and no Brain was constructed
  beyond the pool factory.
- Ordering disclosure: like A2, these amendments come after the code they describe (POST-implementation).
  They are pre-data only, and they cannot retroactively satisfy implementation-before-amendment ordering.

## AMD-1 -- D.1's substrate is the brain's every-tick reservoir

**Owner ruling.** On 2026-12-05 the coordinator's list asked, as item 5: "is the every-tick reservoir 'the'
reservoir ... Recommended yes". Luan's own words in reply: "I approve all as recommended". The question
text is the coordinator's. The approval is Luan's. The coordinator relayed the scope as follows: the problem
paths read from the every-tick reservoir, and their separate pools retire.

**What changes (mechanism, at 8092784).** `g5_readout_cells.pd_pool(seed, mode)`:
- The carried pool IS `engine.brain.make_reservoir(seed)`. That is the brain's own factory. It uses
  `make_pool("lsm", PD_POOL_CONFIG, RESERVOIR_SEED_BASE + seed, "carried", window=0)` and refuses a seed
  outside [0, 999,999].
- The reset, neuter_carry and neuter_reset modes are twins built from that pool's own draws (pre, w, w_in).
  Neuter zeroes w. Each twin has the same config, window 0 and s_settle, and differs only in form. One path
  serves fixtures, registered reads and the Brain-owned posed reader (`readout/posed_problem.py` reaches it
  through `g5_part_d_cells._Drive`).

**Frozen sentences this supersedes (prospectively; their bytes stay):**
1. D.1: "Every pool is built once per (cell, seed) from the same draws". Replacement: built once per
   (cell, seed) by the brain's reservoir factory, from the draws of recording seed RESERVOIR_SEED_BASE +
   seed.
2. Note (e), "Pool and path registered": "`pd_pool(recording_seed, mode)` builds `recurrent_pool.make_pool(
   "lsm", TUNED, recording_seed, form, window=0)`". The config (TUNED via PD_POOL_CONFIG), the window and the
   forms are unchanged. Only the recording seed and the factory change.
3. Note (e), "RES_NEUTER splits into two modes": unchanged in kind. The neuter twins now come from the
   factory pool's draws, not from a second `make_pool` call.
4. The cell runner's fixture seeds (`FIXTURE_SEEDS`, not frozen text) move from 20261003-20261010 to
   261003-261010, with a fixture reserve of 261011-261018. Reason: the factory refuses 20261003. Grep on
   2026-12-05 over src, tests, specs and tools for `\b2610(0[3-9]|1[0-8])\b` gave no hit, and the positive
   control `\b4242\b` fired in 29 files. These are fixture seeds, never recording seeds.

**What stays (D.1 and note (e) unchanged):** KernelLsmPool N = 256, T_in = 1, the binary fired mask, the
52-code zero-padded to 64 through the pool's own encoder (`pool_features`), CARRY reset at the episode
boundary, the four modes, the S1 exact-bound clause on neuter_reset only, PD_H = 256, every arm and every
red. Registered seeds 11410-11425 are inside the factory's range and are unchanged.

**What D1 then licenses, disclosed.** The claim is: "the readout on the brain's reservoir as the brain's
factory builds it". It is not "the readout on the live brain's running instance". The pool differs from the
live one in three ways:
- (a) the input is the text code through the pool's encoder, not the brain's wake percept (PR 14 replaces
  that percept with the trained encoder);
- (b) CARRY resets at each episode boundary, while the live pool never resets;
- (c) it is a scratch instance per (cell, seed), not the brain's persisted instance, and the live lake is
  never read (D.1's isolation).

Each of (a)-(c) is a choice the owner may rule differently (section 4).

**History.** The clean PD-P1 read (11500-11507, MET) stands on its committed code (eebc223d). It ran on the
pre-AMD-1 pool and is never rerun. The spent ledger already refuses those seeds. Note (e)'s measured facts
were re-pinned on the factory pool at fixture seed 261003 (tests/test_g5_part_d_cells.py,
tests/test_g5_readout_cells.py): neuter_reset equals reset bit for bit at T_in = 1, the carried pool differs
after a cue, and the boundary reset restores a fresh probe vector.

## AMD-2 -- two readings A2 left unstated, registered as rules

A2 says "Prospectively define scalar materiality per seed" and "Label vacuity likewise refuses its own
dependent reading". It does not say how a per-seed failure combines into a read over 8 paired seeds. The
campaign (2afc430, `g5_part_d_campaign.verdict`) applies these two rules:

- **R-a (scalar).** PD-R1 is **REFUSED** if the S0C1 RSTDP_BRAIN_SHUF receipt has f_material < VACUITY_FLOOR
  (0.20) on ANY accepted seed. PD-R1's BRAIN - SHUF conjunct is one paired contrast over all eight seeds, and
  a seed whose replayed stream moved no value by more than TIE_TOL contributes a difference that is not a
  time-shuffle. REFUSED credits nothing, exactly like NOT MET. It is printed as REFUSED so that a reader can
  tell an immaterial shift from a learning null. It is never grounds for a reserve replacement (A2).
- **R-b (label).** PD-R3's DELTA verdict is **REFUSED** if the S0C1 label shift f < VACUITY_FLOOR on ANY
  accepted seed, because DELTA's own control (DELTA_CTRL) is the label-shifted twin. PC's control (the
  neutered coupling) and SOM's control (SOM0) are not label shifts and are unaffected. RSTDP_D_SHUF and
  RSTDP_BRAIN_LABELSHUF are reported arms. Their vacuity is reported per seed and decides nothing.
- Wrong delivered replay (any delivered scalar != circular_shift(m)[i]) and missing, non-finite or
  wrong-length receipts HALT the cell as instrument failures (`g5_part_d_cells.scalar_receipt`), as A2
  states. A4's constructed ramp (m[i] = 0.5 + i*1e-9, i = 0..39) reads exact f = 1, f_material = 0,
  REFUSED. A 0/1 step stream reads material.

## AMD-3 -- source binding (A2: "Later source changes need another dated source-binding amendment before data")

**Bound scope.**
- A2's five files: adaptors, cells, reading, readout_cells and interaction_learning.
- `reservoir/recurrent_pool.py`, which AMD-1 makes part of the read.
- The brain factory's two functions, `engine/brain.py::reservoir_recording_seed` and `::make_reservoir`.
  Each is bound by its AST source segment, so an unrelated brain.py edit does not void the binding.

The campaign module is recorded in every run's provenance but is not bound, because its `SOURCE_BINDING`
constant cannot carry its own hash.

**LF sha256 at 8092784.** The raw bytes equal the LF bytes for every file (no CRLF in git).

| source | LF sha256 | A2 witness (fbb1f38e) |
|---|---|---|
| instruments/g5_part_d_adaptors.py | 36f88414222056e38f4893316b22fed38cd93f9448654be6724eb11ee5c24cab | matches |
| instruments/g5_part_d_cells.py | 82b695a2077310b1f4f1737f69590752d471f5f98f7fcb7d22df4306ce062172 | differs (this build) |
| instruments/g5_part_d_reading.py | 683f64fde1189956678398a76e02cf5d70689d552afe4886db289835d097407a | matches |
| instruments/g5_readout_cells.py | 129c048e3116a169a7b1a84b76307a4570830f80c1ecd5ae0aa59a938edd5bdd | differs (AMD-1 pool) |
| readout/interaction_learning.py | f75fd677ca89adc290e266e29549215b30c641c8a0aa4f842367a9ede3445e2e | differs (already on main f37dd1bf) |
| reservoir/recurrent_pool.py | 06e1b4375e6d2a6b38cea8514cf0ccfa2308c34871fddd3b1eb4b2b6bdeaeda2 | not witnessed |
| engine/brain.py::reservoir_recording_seed | ef25da061b3ad6f7d881eb6c2724930ad86e6ee1bb774c75661a373de498afc0 | not witnessed |
| engine/brain.py::make_reservoir | 8ed7a1d4972350c8873857f5de7da6639b10c70b12f7b8c55ebcf257a397dc9d | not witnessed |
| (provenance only) instruments/g5_part_d_campaign.py | 2f86b862531e131b664838aee609f8759be6a4474669570dc404e9948ab080d1 | -- |

**Owed and disclosed.**
- `interaction_learning.py` on main differs from A2's fbb1f38e witness. The R2/G9 changes after the
  amendment were not audited here for detached arithmetic parity. That stays UNVERIFIED (A6).
- The engine landing (draft PR 18) changes `interaction_learning.py` and `recurrent_pool.py`, and moves
  `g5_part_d_adaptors` and `taught_problems` into `readout/`. A binding written against main's bytes would
  be void the moment PR 18 lands. The binding therefore becomes effective only when these hashes are
  re-taken on the stack that will actually run the read, written into `SOURCE_BINDING`, and committed with
  this amendment. Until then the campaign refuses every registered block.

## 4. Items that are the owner's to rule (not reviewer readings)

1. **What "reads from the every-tick reservoir" means for D1** (AMD-1 (a)-(c)).
   - Option A (recommended): the factory twin as above. It is pre-data, needs no Brain or live lake, keeps
     every frozen arm and red, and is a small change.
   - Option B: drive a scratch Brain's own reservoir through its percept path (the wake percept, no
     boundary reset). This is a new D.1 design. It needs per-seed Brains, a percept for text turns, and a
     fresh reachability check of the S1 cells without the boundary reset. It is heavier and its own
     amendment.
2. **When the binding takes effect** (AMD-3). Option A (recommended): re-take the hashes after PR 18 lands on
   main and bind then. Option B: bind main's bytes now and re-bind after landing (two amendments).

R-a and R-b (AMD-2) are offered as reviewer-level readings of A2's own words. A reviewer who reads them as
changing a bar should send them to the owner.
