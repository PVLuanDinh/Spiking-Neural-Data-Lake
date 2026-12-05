# DRAFT -- three dated PRE-DATA amendments for G5 Part D1 (2026-12-05)

**Status: DRAFT for cloud reviewers A and B. Not appended to `g5-readout-variants.md`.** When both reviewers
ack, the lead appends AMD-1..AMD-3 to the end of `g5-readout-variants.md`. That append adds lines and removes
none (the zero-removed-lines check). This file changes no frozen text, threshold, seed block or result.

Code these amendments describe: branch `claude/project-thread-2qdymg` (draft PR 25, UNCERTIFIED).
- 2afc430: the campaign instrument (A4).
- 8092784: the pool change (AMD-1) and the binding scope (AMD-3).
- Reviewer fold 1 (A and B on 8a814d0): the seed constants are bound by value, a behavioural pin is added,
  the twin-equals-factory red is added and the config is checked. Section 5.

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

**OWNER RULED 2026-12-05 04:56Z.** The reservoir research-and-debate round recommended (its item 1): yes, the
D1 test may measure on a factory copy of the reservoir, under conditions C1-C3 below. Luan's own words in
reply: "I approve all 3 as recommended". The recommendation text is the debate round's. The approval is
Luan's. The coordinator relayed both. Both reviewers found AMD-1 pre-data and its twins fair. AMD-1 still
needs its dated-amendment form (appended by the lead) and both reviewers' read of this final text before any
registered D1 block runs.

**Owner ruling.** On 2026-12-05 the coordinator's list asked, as item 5: "is the every-tick reservoir 'the'
reservoir ... Recommended yes". Luan's own words in reply: "I approve all as recommended". The question
text is the coordinator's. The approval is Luan's. The coordinator relayed the scope as follows: the problem
paths read from the every-tick reservoir, and their separate pools retire.

**What changes (mechanism, at 8092784).** `g5_readout_cells.pd_pool(seed, mode)`:
- The carried pool IS `engine.brain.make_reservoir(seed)`. That is the brain's own factory. It uses
  `make_pool("lsm", PD_POOL_CONFIG, 1_000_003 + seed, "carried", window=0)` and refuses a seed outside
  [0, 999,999]. Those are RESERVOIR_SEED_BASE = 1_000_003 and RESERVOIR_SEED_MAX = 999_999, registered here
  by value. A change to either is a change to every D1 pool and needs its own amendment.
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

**Owed on the live posed path (reviewer A, note 2; not settled by AMD-1).** The Brain-owned posed reader
(`readout/posed_problem.py`) still builds its own factory copy through `g5_part_d_cells._Drive`, a separate
pool on a production path. Luan's ruling of 2026-12-05 sets what is owed there: read a per-episode copy of
`brain.reservoir`, never the live pool, after measuring keep-state versus reset. This is row F32 with the
steps 6-8 thread. It is named here so it is not lost when AMD-1 freezes. AMD-1's claim (C2) never covers
that path.

**Three conditions from the research-and-debate round, APPROVED by the owner (see the ruling above).** They
bind every D1 read under AMD-1:
- **C1 (expiry on growth into the pool).** A D1 result read under AMD-1 holds only until growth into the pool
  (T117a) lands on main. After that, the result is re-read on the grown pool under its own dated amendment.
  It is not carried forward as-is.
  The trigger cannot be missed (reviewer B, low note): every persisted D1 record carries a fixed `expires`
  field in its provenance ("when growth into the pool (T117a) lands on main ..."). The D1 result template
  must carry the same field, and it is checked the way P8's NULL-RECORD expiry is checked, so a later claim
  citing an expired result fails until the result is re-read.
  Mechanical hook (reviewer A, note 1): `g5_part_d_campaign.record_citable(path)` re-hashes every bound
  source and refuses citation of a persisted D1 record if any differs from what the record captured. Growth
  into the pool changes `recurrent_pool.py` or the brain factory, so T117a's landing expires every earlier
  record. Any other bound change does too, which errs toward refusing (tests/test_g5_part_d_campaign.py pins
  it). Named owner: the integrator who lands T117a on main checks C1 at that merge and opens the re-read
  amendment. The result template carrying `expires` is owed with the D1 result, and it does not block
  appending AMD-1.
- **C2 (the claim, named exactly).** The licensed claim is "readouts on pools from the brain's factory at
  seeds 11410-11425". Any wording that drops "from the brain's factory" or names the live brain instance
  exceeds the claim.
- **C3 (the seed the caller passes in).** In the D1 campaign the caller's seed is bound twice. Admission
  accepts only the registered cohort and reserve (11410-11417 / 11418-11425) once a binding exists. The
  behavioural pin (AMD-3) fixes each of those seeds' factory draws, so a different seed, or a changed seed
  offset, refuses. Outside the campaign, the Brain-owned posed reader passes its own seed to the same
  `_Drive`, and that seed is UNBOUND by this amendment. This is disclosed, and it is not covered by C2's claim.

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
- The brain factory's two functions, `engine/brain.py::reservoir_recording_seed` and `::make_reservoir`,
  and the two module constants they read, `RESERVOIR_SEED_BASE` and `RESERVOIR_SEED_MAX`. Each is bound by
  its AST source segment (the function, or the assignment statement), so an unrelated brain.py edit does
  not void the binding. `recurrent_pool.N_IN` (64) and `N` (256) are covered by the whole-file binding of
  `reservoir/recurrent_pool.py`.
- **Behavioural pin.** For every registered seed 11410-11425, the binding also holds the crc32 of
  `make_reservoir(seed)`'s draws {pre, w, w_in}, computed with `recurrent_pool._crc_arrays`. The source
  hashes are checked at admission. The pin is checked after the home is isolated, because computing it
  imports the pool graph. Either mismatch refuses a registered block.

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
| engine/brain.py::RESERVOIR_SEED_BASE | 514653d3700cddfdb380ba56a30c31c43d0279418bd5a886cfcea7cdb076970d | not witnessed |
| engine/brain.py::RESERVOIR_SEED_MAX | 6ad4ed12aa7e9b70dfd021bbc3c6040643b19a0d027ceae8cbac93c60799f21c | not witnessed |
| engine/brain.py::reservoir_recording_seed | ef25da061b3ad6f7d881eb6c2724930ad86e6ee1bb774c75661a373de498afc0 | not witnessed |
| engine/brain.py::make_reservoir | 8ed7a1d4972350c8873857f5de7da6639b10c70b12f7b8c55ebcf257a397dc9d | not witnessed |
| (provenance only) instruments/g5_part_d_campaign.py | 14f7165a7d0b96ae13f64d12bc390fffb1185f624b23428d68f01c02578f2e08 | -- |

Behavioural pin on this tree (seed: crc32): 11410 2667571426, 11411 1830760856, 11412 251179177,
11413 1209691562, 11414 3347589428, 11415 1282717324, 11416 4074521113, 11417 1670302535,
11418 3033985736, 11419 3450416256, 11420 3065907350, 11421 661302383, 11422 1463743368,
11423 2376685523, 11424 4183097036, 11425 1993776052. All sixteen differ.

**Owed and disclosed.**
- `interaction_learning.py` on main differs from A2's fbb1f38e witness. The R2/G9 changes after the
  amendment were not audited here for detached arithmetic parity. That stays UNVERIFIED (A6).
- The engine landing (draft PR 18) changes `interaction_learning.py` and `recurrent_pool.py`, and moves
  `g5_part_d_adaptors` and `taught_problems` into `readout/`. A binding written against main's bytes would
  be void the moment PR 18 lands. The binding therefore becomes effective only when these hashes are
  re-taken on the stack that will actually run the read, written into `SOURCE_BINDING`, and committed with
  this amendment. Until then the campaign refuses every registered block.

## 4. Items that are the owner's to rule (not reviewer readings)

1. ~~What "reads from the every-tick reservoir" means for D1~~ RULED 2026-12-05: option A with conditions
   C1-C3 (see AMD-1). The round's other items are outside this amendment: posed problems read the brain's
   pool through a per-episode copy, never the live pool, as a later build row; and keep-state versus reset
   is to be measured before that build. The original options, kept for the record:
   - Option A (recommended): the factory twin as above. It is pre-data, needs no Brain or live lake, keeps
     every frozen arm and red, and is a small change.
   - Option B: drive a scratch Brain's own reservoir through its percept path (the wake percept, no
     boundary reset). This is a new D.1 design. It needs per-seed Brains, a percept for text turns, and a
     fresh reachability check of the S1 cells without the boundary reset. It is heavier and its own
     amendment.
2. ~~When the binding takes effect~~ RESOLVED at reviewer level (A and B, option A). The hashes and the pin
   are re-taken after PR 18 lands. The re-take comes back for review together with the diffs of every bound
   source between 8092784 and the landed stack (PR 18 changes interaction_learning.py and
   recurrent_pool.py). If D1 were ever run before PR 18 lands, the hashes and the pin are taken on that
   stack at that time.
3. Raised by the reviewers, going to the owner with item 1: the Brain's live posed reader
   (`readout/posed_problem.py`) reaches the same `_Drive`. It builds its own factory copy per posed actor,
   fed the text code and reset at episode boundaries, not the instance the brain rebuilds from the lake.
   Whether the live reader must read the running reservoir itself is a separate build row, not D1.

R-a and R-b (AMD-2) are offered as reviewer-level readings of A2's own words. A reviewer who reads them as
changing a bar should send them to the owner.

## 5. Reviewer fold 1 (2026-12-05, reviewers A and B on 8a814d0)

1. **Binding gap, FIXED.** RESERVOIR_SEED_BASE and RESERVOIR_SEED_MAX were outside both hashed function
   segments. Both are now bound as assignment segments, and AMD-1 states 1_000_003 by value. The behavioural
   pin covers the draws for all sixteen registered seeds. N_IN is covered by the file binding.
2. **Binding timing.** Option A, as in section 4 item 2.
3. **Twin red and config, ADDED.** tests/test_g5_part_d_cells.py: a constructor-built carried twin equals the
   factory pool bit for bit on a fixed five-turn input stream, `pd_pool(seed, "carry")` equals
   `make_reservoir(seed)`, and PD_POOL_CONFIG == carried_state_campaign.TUNED ({k 8, w 0.25, lambda 0.9,
   g 4, T_in 1}, the config the frozen D.1 and note (e) name).
4. AMD-2 confirmed as a reviewer-level reading: it can only refuse, never credit.

## AMD-4 (DRAFT 2026-12-05) -- the fresh D1 dev block A1 says is owed

**Basis in the frozen text.** The 2026-10-15 amendment, A1: "D1 dev 11400-11407 is EXPOSED ... No fresh D1 dev
block is allocated here. A prospective registry-backed dev disposition is owed before dev execution; exposed
seeds cannot silently become fresh again." A4: "A1's dev disposition ... precede any D1 block" and "D1 cost
remains UNMEASURED; measure the complete configured dev campaign including certification/persistence/stamps".
Section 4 holds "Part C / D amendments 11400-11479" for assignment by their own amendments. Inside that range no
8 consecutive seeds are free: 11400-11407 is exposed, 11410-11425 is D1, 11430-11455 is D2, 11456-11463 and
11472-11479 are spent, and 11464-11471 is PD-P2. Only 11408-11409 and 11426-11429 remain.

**Proposed block (inside G5's 11000-11999; none of it in any set of section 4, the D amendments or Part E's E.6).**

| set | seeds | use |
|---|---|---|
| D1 dev | 11510-11517 | the D.5 dev uses (reach and vacuity, feature and window sanity) on the AMD-1 factory pool, plus A4's measured cost of the complete configured campaign (certification, persistence, stamps). EXPOSED after use, never confirmatory |
| D1 dev reserve | 11518-11525 | whole-seed replacement on an instrument failure only (section 4's rule, the campaign's ordered ledger) |

- **Grep, 2026-12-05,** over src/, tests/, specs/, tools/ and docs/ (git grep, tracked files), digit-bounded:
  - positive control `\b4242\b`: 30 files;
  - `\b1151[0-7]\b`: only `tools/g4_t3_campaign.json:9639` (a float, 11511.43...) and `tools/t078_attention_schema.json`
    (decimals 0.11511 / 0.11516 / 0.11517). None is a seed;
  - `\b1152[0-9]\b`: only the same two JSON files (11526.98... and decimals 0.11522 / 0.11528). None is a seed;
  - the adjacent sets 11500-11507 (spent, clean PD-P1) and 11600-11699 (Part E) do not overlap.
- **Range check (AMD-1).** All 16 seeds lie inside the brain factory's [0, 999,999]. Their factory-pool draws differ
  pairwise, and they are added to the campaign's behavioural pin (`REGISTERED_POOL_SEEDS`; crc32 on this tree:
  11510 3214576453, 11511 1987528265, 11512 4124453716, 11513 336834002, 11514 144655639, 11515 4132109368,
  11516 112669534, 11517 3461884860, 11518 2025497830, 11519 3970964285, 11520 795206401, 11521 1445602659,
  11522 4224535204, 11523 3788171530, 11524 3433813433, 11525 593473404).
- **Admission.** A dev run goes through the same admission as any registered block: the lead's written go, a
  source binding that matches the working bytes, and the behavioural pin. A dev read decides no hypothesis: its
  verdict is printed and recorded as a dev diagnostic, never as PD-R0..R3.
- **Owed and not doable from the cloud.** The canonical board SEEDS.md and the external registry are not in the repo
  (A1: "canonical board SEEDS.md ... not audited"). Someone with the board must grep it for 11510-11525 and claim
  the block there before any dev run. If the board shows any of these seeds as used, this amendment is void and a
  new block is drafted.
- **What it does not change.** D1 confirmatory 11410-11417 and reserve 11418-11425 stay held. 11400-11407 stays
  exposed and on the spent ledger. No seed is run by this amendment.

### AMD-4 review folds (2026-12-05; reviewers A and B both CONFIRM, pre-data, reviewer-level)

- **Board claim (reviewer A condition 1, reviewer B condition).** Grepped and claimed 2026-12-05 08:26Z on Luan's
  machine: `memory/archive/sndl-board-live/SEEDS.md` line 46 (the board is not committed on its own; file sha256
  9fddce64872dc375ff51e0c0f698ac0ae5158feb47d0e057d83b708323c47849, 46 lines). SEEDS.md had no hit for
  11510-11525; the only hits anywhere were board message ids written "#115xx" (D14-EVIDENCE.md:37,98,
  PREREG.md:637) and the float/decimal JSON values above. The line, verbatim:
  `| 11510-11517 (dev), 11518-11525 (reserve) | G5 (T113) Part D1: fresh D1 dev block per AMD-4 (specs/022-unified-brain-arc/evidence/g5-d1-amendments-DRAFT-1205.md on PR 25, branch claude/project-thread-2qdymg b270b99b); reserve = whole-seed replacement on an instrument failure only | CLAIMED 2026-12-05 08:26Z, inside G5's own block 11000-11999; board grep 11510-11525 clean (hits were message ids #115xx only); both reviewers confirmed AMD-4 pre-data |`
  In code: `DEV_BOARD_CLAIM` carries file, line, time and sha256; while it is None, admission refuses every seed of
  11510-11525. If a later board read shows any of these seeds used before 08:26Z, this amendment is void.
- **"Decides no hypothesis" is mechanical (reviewer A condition 2, reviewer B addition 2).** `verdict()` refuses
  (CampaignRefused) any record set holding a seed of 11510-11525, so no PD-R0..R3 can be written for one; a dev run
  writes only `dev_diagnostic()` (certificate + per-arm report, no PD-R key), and `result_text()` refuses a
  diagnostic (it carries no claim). A dev block never mixes with other seeds; its cohort is 11510-11517 and its
  reserve 11518-11525 drawn strictly in order, only on an instrument failure (the campaign's ordered ledger).
  Reds: `test_a_dev_seed_never_reaches_a_registered_verdict`, `test_a_dev_block_is_refused_until_the_board_claim_is_recorded`,
  `test_a_dev_run_writes_only_a_diagnostic_and_exposes_every_seed_it_touched`.
- **EXPOSED on first use (reviewer A condition 2).** A dev run's record carries `exposed_on_use` (every accepted seed
  and every seed that failed and was replaced). Those seeds enter the campaign's `EXPOSED` ledger by a dated commit
  after the run, and admission refuses any seed in `EXPOSED` exactly as it refuses `SPENT`.
- **Part E stays off this block (reviewer B addition 1).** S.1 row 6 option (b) lets Part E widen into
  11480-11599; any such widening excludes 11510-11525. When AMD-4 is appended to the frozen plan, the block is
  entered in G5's section 4 seed ledger beside the other held sets: "D1 dev 11510-11517 (EXPOSED after use), D1 dev
  reserve 11518-11525 (AMD-4)".

## AMD-5 (CONFIRMED by A+B at 5982fc53, folds below; appended to the frozen plan): the label arms' reader limit, the D1 confirmatory hold and the dev pause

Appended 2026-12-05 by the G5 build session, as an append-only addition. Every byte above this heading is
unchanged (zero-removed-lines: the previous file is an exact byte prefix of this one). It adds an instrument-limit
line to every D1 record, holds the D1 confirmatory block and pauses dev runs; it changes no reader, arm or threshold.
- **Authority.** This amendment stands on both reviewers' confirmation: cloud reviewers A and B both CONFIRMED it
  (pre-data, reviewer-level) at 5982fc53 on branch `claude/project-thread-2qdymg`, with the text fixes folded here.
  It is appended under Luan's standing approval of 2026-12-05 08:47Z for amendments that have been through both
  reviewers. The draft and its review record are in g5-d1-amendments-DRAFT-1205.md in this directory.
- **The finding it rests on.** Reviewers C and D, PR 33 branch `claude/project-thread-mk8trc`,
  `docs/handoff/phase-b/widening/RESULT-1205.md` at cd4a1ec5: the rank-coded learner that reads the reservoir gets
  binary features (one tick of `pool.percept`), so its rank code is almost all ties broken by index; 12-13 lines carry
  95% of the drive after teaching at 256, 1,024 and 2,048 inputs alike.

### AMD-5.1 Which D1 arms read through it (checked on this branch, from the code)

- Every label-neuron arm (`g5_part_d_cells.LABEL_ARMS`: RSTDP_D, RSTDP_NOTUNE, RSTDP_BRAIN, RSTDP_BRAIN_PRODNEUTER,
  RSTDP_BYPASS, RSTDP_BRAIN_SHUF, RSTDP_D_SHUF, RSTDP_BRAIN_LABELSHUF, RSTDP_D@reset / @neuter_carry / @neuter_reset,
  EXPANSION_H, EXPANSION_H_TEXTS) builds `SpikingInteractionLearner(labels, n_in, seed=seed)` through `_learner`
  (`g5_part_d_cells.py:273-276`), with defaults: n_in = the path width (PD_H = 256 on pool paths), t_post = n_in = 256.0
  (`interaction_learning.py:399`), tau 8.0, lr 0.06, w0 0.3, input `rank_code(x)` (ties broken by index). The posed
  reader (`readout/posed_problem.py:103`) is the same learner. The adaptor arms (DELTA, PC, SOM and their controls) are
  not.
- **The limit is not equal across arms.** Pool arms feed the reader exact 0/1 values (`pool_features` at TUNED T_in =
  1; measured on fixture seed 261003, carry / reset / neuter_reset, 12 texts: values exactly {0.0, 1.0}, 29-62 of 256
  active). EXPANSION_H feeds graded values (378 distinct on 3 texts) with about half at zero, so it carries the same tie
  block in a smaller form. Contrasts inside D1 between those arms (pool arms against EXPANSION_H, and so the
  stateless-S1 certificate and the H64 expansion certificate read beside them) are tilted by the reader, not only the
  absolute numbers.
- **The positive control does not clear it.** PD-P1 (`g5_readout_cells.pd_p1_arm`, :663) reads planted classes through
  the same learner on the same binary pool features. A positive control passing through this reader does not show the
  reader is adequate.

### AMD-5.2 What changes (mechanical, instruments/g5_part_d_campaign.py)

- **Limit line.** `INSTRUMENT_LIMIT` is written into every D1 record's provenance (P8): results are read as this
  instrument's, not as the reservoir's capacity, citing the finding above. The frozen reader is unchanged.
- **Confirmatory hold.** `READOUT_HOLD` makes `admit` refuse every non-dev block (D1 confirmatory 11410-11417 and its
  reserve 11418-11425) even with the lead's go and a matching source binding. Lifting it needs a dated amendment that
  names the readout-encoding row's decision (cloud thread "Redesign how posed problems read the reservoir") and says
  what is re-done: any D1 pilot, dev or sizing number taken through the old reader is void for a new reader and is
  re-taken through it.
- **Dev pause.** `DEV_PAUSE` makes `admit` refuse dev runs that spend 11510-11525 (16 seeds, each EXPOSED on first use;
  a read through a reader about to be redesigned would have to be taken again). Work that spends no dev seed continues:
  fixture-seed checks, timing, plumbing, and the adaptor arms' own development. The pause is reversible; a paused dev
  block resumes unchanged.
- **What it does not change.** No seed is run or spent by this amendment; the seed ledgers of section 4, D.5 and
  AMD-4 are unchanged. Draft PR 25: UNCERTIFIED, NOT TO MERGE.
