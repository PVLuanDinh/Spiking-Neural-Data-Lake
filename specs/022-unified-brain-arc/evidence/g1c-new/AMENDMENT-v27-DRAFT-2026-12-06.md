# G1C-NEW v27 pre-data amendment, DRAFT r1 (2026-12-06): reopening step 3 through the widened input

Status: DRAFT for reviewers A and B. NOT frozen. Nothing in this file has been run. No real data was read to write it.
No registered seed was drawn. Author: thread "Prepare the step 3 carried-vs-settled reopen" (cloud, Opus 5.5), 2026-12-06.

Amends: PREREG-NEW v26, frozen sha256 `555fe10db5a77653c18f86b8c38e2910c0a2b8d24591f0d16e2189cad67020e8`
(copy on `claude/design-rows-docs-1205` at `docs/handoff/tickets/G1C-RETEST/PREREG-NEW-v26-DRAFT.md`; this sha was checked
on that copy). v26 0a and every v25 section it does not supersede stay in force. This amendment changes only what
section A below names.

Owner record, quoted:
- 2026-12-02: "Re-cut the test for the brain as built" (made v26).
- 2026-12-02: "Pause step 3 and go to step 4" (after the look-ahead finding).
- The reopen trigger (coordinator's record of Luan's Dec 2 choice, not a quote): reopen step 3 after the encoder/reservoir
  input-widening row, with a new version.

## 0. What this draft found before writing anything (read it first)

1. **No port is needed.** Every G1C-NEW instrument is already on the CI line. `claude/g1c-new-build` (926ff318) is an
   ancestor of PR 14's head (`claude/project-thread-gseyoc` 39ea306d). PR 14 also has `instruments/g1c_real_pool.py`
   (38bd392c, 0284f12e: real-pool arms, POOL-IR, ENCODER-IR, the section 5 synthetic recordings, both look-ahead legs)
   and its tests. The widening branch (`claude/project-thread-gbg03i`, PR 17) has byte-identical copies of the g1c files.
2. **Which branch the v26 text requires.** v26 0a item 12 pins the run base to PR 14's line (closing-record commit
   ce73e828, "NOT on origin/main"). So the instruments stay on the PR 14 line. The widening code (`w_in(seed, n, n_in,
   k_in)`, `make_pool(..., n, n_in, k_in)`, commit 9df8384d) is on PR 17. PR 17 branched from a7b52b6e, which is
   older than PR 14's encoder port. So the v27 run base is a commit that **contains both** PR 14's head and the
   brain-side widening. No such commit exists today. This draft branch is cut from PR 14's head and adds text only.
3. **The widening pilot does not widen the brain.** PREREG-RIW r1 section 6: the pilot (seeds 9600-9604, ending about
   15:00Z Dec 6) reports SDs and planted reds only; "means are not read for any decision". The confirmatory campaign
   (seeds from 9610, n0 from 6 to 30 per look) decides. RIW section 4 builds brain-side widening only at a cell where
   both P_c and A_c pass. So step 3 cannot reopen at 15:00Z. It can reopen only after (a) RIW decides, (b) the
   brain-side widening is built, and (c) this amendment is frozen.
4. **Widening might not fix the reach.** The Dec 2 miss was caused by the **input map**, not by the pool's size.
   T129 records it: the planted look-ahead reads t 0.270 through the 64-wide encoder (TAG 232, n 26, on 0284f12e). A
   drive that carries the category reads t 106.07. RIW's tie rule (section 4) picks "the smallest N, then the
   smallest N_IN". RIW expects (700, 256) to read INCONCLUSIVE, because its REF is unpaired. If (64, 2048) and (700, 2048)
   both pass, the rule picks **(64, 2048)**. RIW section 9 says the 64-input cells use the retired projection as an
   instrument arm only. So brain-side widening there would keep the brain's 64-wide encoder as its input. If that
   happens, the Dec 2 finding predicts the reach check fails again. Section B handles that case before any data.

## A. What v27 changes (each item supersedes the v26 0a item it names)

A1 (supersedes 0a item 1, the live pin). The pool is whatever `engine.brain.make_reservoir` builds at the v27 run base.
Its N, N_IN, k_in, recurrent in-degree, seed stream and config hash are read there and pinned in the A-section.
(T_in, lambda) must still be (1, 0.9). If they are not, v27 is not run as written. Unit of measurement stays kernel
ticks.

A2 (supersedes 0a item 2, the drive). u_t = the brain's own input map at the run base, applied to `stretch_frame`
frames (100 per recording, 700 channels, unchanged). The A-section names which input map the brain has. There are
three registered shapes:
- (I) identity width 700: u = clip(c * relu(xn), 0, 1) (RIW's input law at N_IN 700). c and the normaliser
  (`norm_agn.npz`, sha bd03c186...) are pinned. The map has no memory.
- (E) a trained encoder of width N_IN (the current 64-wide seed-9300 encoder, or a wider one if step 4's 640-unit
  retest is adopted). Its weights are pinned the way 0a item 11 pinned them.
- (P) anything else. v27 is not run as written. A new version is needed.
Categories (1b) are computed from the raw 700-channel frame, as before. Synthetic recordings (section 5) go through the
same map. Disclosed: under (I), synthetic binary frames are scaled by real-speaker normaliser statistics. That is the
same for both arms and both legs.

A3 (0a item 3 kept). The drive is still defined at the pool: computed once per recording, byte-identical for both arms,
zero drive is u = 0. Under (I), the impulse frame is the first frame with a non-zero u. Primary zero-start and warmed
readings are unchanged.

A4 (supersedes 0a item 4's numbers, not its criteria). The delay-line controls are re-run at the pinned N before the
freeze (they run on KernelTick, not on data). Sparse unit counts round(10 N / 256) and round(4 N / 256) use v26's
floor(x + 0.5) rule. v26 checked the bracket for N 101 to 20,000, which covers 256 and 2048. The sub-threshold weight
(0.854 x threshold at T_in 1) is unchanged. The registered pass criteria are unchanged.

A5 (supersedes 0a item 7). ENCODER-IR is run under (E) exactly as v26 says. Under (I) the map has no memory, so
d_enc(L) = 0 at every L by construction. The harness checks this with one twin pair and reports "ENCODER-IR: memoryless
input map". It is not a reading.

A6 (supersedes 0a item 8, the claim). Under (E), the 0a item 8 wording stands, with "this encoder realization". Under
(I), a PASS licenses only: "carried POOL state improves prospective prediction of the next frame's category through this
fixed decoder on the CI-IN stream, for this one pool realization at N = [pinned], N_IN 700". There is no encoder clause,
because the input carries no memory.

A7 (supersedes 0a items 10 and 11). Under (E), unchanged at the pinned width. Under (I), there is no trained input map.
c is solved on learner speakers {0,1,2,3,7,8} only (RIW section 2). Section 8 draws the 46 recordings from dev speakers
10 and 11. The 8(d) count is still made, and a planted overlap must still be detected.

A8 (supersedes 0a item 12). Run base: the brain-side widening commit, which must have PR 14's head as an ancestor. It
is not on origin/main. Under the P4c amendment, a result is claimable for main only after PR 14 and the widening land.

A9 (new, disclosed). **Readout width.** The 1b ridge reads x = [phi_{t-1}, 1], so it has N + 1 features from at most
99 prequential samples. At N 2048 that is about 20 times more features than samples. v27 keeps the registered readout
unchanged: changing it would make this a new test. The reach check in section B is what shows whether a frame-t signal
is visible through this readout at this width. Disclosed: the planning SD (0.0191) came from N 256 on another stream.
It is UNVERIFIED here too, and the SD pilot reports it.

A10 (new). The NULL-RECORD (v25 section 9) names units N at the pinned value. The 10x axis stays as v25 section 9
names it. Item 9's disclosure (Settled integrates 65 ticks against Carried's 1) is unchanged.

A11 (owed code, not built here). `g1c_real_pool.py` builds the Settled arm with `make_pool("lsm", PD_POOL_CONFIG,
...)` at the module's N_IN, and builds zero drives as `np.zeros(N_IN)`. At the run base, both must take
(n, n_in, k_in) from the brain's own reservoir, so that Carried and Settled are still one network in two forms. Section
6's red (i) and red (ii) are what catch a mismatch. This edit is made at the run base, because PR 14's `make_pool` has
no width arguments. It is a build item for the A-section, not a text change.

## B. The planted-leak reach re-check (the reason this amendment exists)

B1. **Seeds kept, not redrawn.** The Carried leg runs on TAG 232 (SeedSequence([232, i]), i = 1..26), the same 26
synthetic recordings it ran on in v26. Moving to new seeds after a miss would be seed-shopping. The pin change is the
declared cause, and it is written down before the re-check. The oracle leg (c_t visible) and its no-leak reading
(TAG 242 known answers) are pool-free and unchanged. The build re-confirms them to three decimals.

B2. **Order. All of it runs on synthetic recordings only, before the A-section and before any CI-IN datum.**
1. Positive control (shows the harness can fire at this width): the Dec 2 category-carrying drive, rebuilt at the pinned
   N_IN, on TAG 232, through the Carried leg. It must read MET (t > 1.7081). If it does not, that is a harness defect at the
   new width, to be fixed before the reach check. Its exact construction is copied from FINDING-LOOKAHEAD-1202.md (on
   Luan's machine, `lanes/tickets/G1C-RETEST/`, not in git). **Owed: that file goes to both reviewers before r2.**
2. Input-reach reading, reported beside, pool-free: the 1b ridge on x = [u_t, 1] (the input sees frame t) minus the same
   ridge on x = [u_{t-1}, 1], paired t over TAG 232. It decides nothing. It says whether a miss in step 3 is the input
   map's fault or the pool's.
3. **The reach check:** the planted look-ahead Carried leg (Carried row after frame t+1 stands in for row t;
   `arm_d(..., look_ahead=True)`) through the pinned input map and pool, on TAG 232. **MET iff the one-sided paired t of D
   over the 26 is above t_crit(25) = 1.7081** (v26's bar, unchanged). One evaluation, no looks. The SD = 0 rule of v25
   section 3 applies.

B3. **Outcomes, all fixed now:**
| positive control | reach check | input-reach (beside) | reading | what happens next |
|---|---|---|---|---|
| MET | MET | any | the leak is reachable | v27 goes on to red (a) TAG 222 (and 2222 if needed) before the A-section, as v26 says |
| MET | NOT MET | MET | the pool or arm path hides a frame-t signal the input carries | build defect, investigated before the A-section. Arm-path reds (i) and (ii) run first. Not a VOID, no datum yet |
| MET | NOT MET | NOT MET | pin-caused, as on Dec 2: the input map does not carry 1b's category | v27 is NOT run. RUN-RECORD with the reason. Step 3 goes back to the owner (B4) |
| NOT MET | any | any | harness defect at the new width | fixed and re-pinned before the reach check. Never re-drawn on new seeds |

B4. **If the reach is pin-caused again** (expected if the brain keeps a 64-wide encoder, see 0.4), there are three
honest options. The owner rules on them later, not now:
- (a) Wait for an input map that carries the category (a 700-wide input, or step 4's wider encoder if it carries it).
- (b) A new test that defines categories in the input map's own space instead of the raw frame. That is a different
  question from v26's, so it needs its own pre-registration.
- (c) Close step 3 as not measurable through this brain's input, with a structural record (P8 amendment item 4: "a
  constant input" class). The reservoir is an owner-drawn P4d part and is never deleted on it.
Recommendation (author, for the reviewers to argue): (a) if RIW chooses a 700-wide cell, otherwise (c). (b) answers a
question nobody asked for.

B5. **What this re-check does not cover.** A MET means a frame-t leak into the Carried path is visible through the
readout at this width. It does not mean a real one-frame carry (which is much weaker than a whole frame) is visible. Gate
2's plant and oracle (section 5) remain the measure of that, unchanged.

## C. Gating, unchanged from v26

- Freeze needs both reviewers. No re-freeze without both. The A-section follows v26 section 4 with A1-A11 folded in.
- No real data and no registered seed before the freeze. Reach-check seeds are synthetic and are drawn after the freeze,
  as v26's planted case was. A dev-only feasibility read, if anyone wants one, uses a test-only TAG (as `test_g1c_real_pool`
  uses 9004) and is disclosed.
- Placement (v26 section 0): G1C-NEW was to run before CI1 v1's first run. CI1 calibration started before this
  amendment. The disclosed effect is that G1C-NEW's history reading reaches CI1 only after CI1's calibration. Nothing in
  CI1 depends on it (CI1 v6 has no pool-fed scored learner).

## D. Open for reviewers (r1)

1. Is keeping TAG 232 right (B1), or should the reach check have its own TAG since 232 was read once under v26?
2. A9: keep the registered readout at N 2048 (author's choice), or treat N 2048 as a new version?
3. B3 row 2: is "build defect" the right word when the input carries the leak but the pool hides it, or is that a
   result about the pool worth recording on its own?
4. B4's recommendation.
5. Under (I), does the normaliser applied to synthetic frames (A2) change the known answers? The oracle's answers are
   pool-free and input-free, so the author expects not.
