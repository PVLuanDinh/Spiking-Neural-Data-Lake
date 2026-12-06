# G1C-NEW v27 pre-data amendment, DRAFT r2 (2026-12-06): reopening step 3 through the widened input

Status: FROZEN 2026-12-06 (reviewers A and B signed r2.3 at 5e6eef8a; three folds after the signature are in section F, tagged [fold 1-3]; see FREEZE-v27.md). Earlier: r1 9fbe2de8 both CONFIRM WITH CHANGES, folds tagged [D1]-[D5], [B-M1], [B-M2], [B-L3], [A-C1], [A-C3]. Nothing in this file has been run. No real data was read to write it.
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
same for both arms and both legs. [D5, B] The normaliser can blunt the drive: a silent (0) channel normalises
below zero and relu sends it to 0, and a spike may saturate at the clip of 1. The known answers are unchanged
(pool-free and input-free); the positive control and the input-reach reading (B2 steps 1 and 2) go through the
same normaliser and clip, so a blunted drive shows up there first [D5, A].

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
because the input carries no memory. [A-C1] A PASS under (I) covers only this 700-wide map; it says nothing about
the brain's current 64-wide encoder or any other input map.

A7 (supersedes 0a items 10 and 11). Under (E), unchanged at the pinned width. Under (I), there is no trained input map.
c is solved on learner speakers {0,1,2,3,7,8} only (RIW section 2). Section 8 draws the 46 recordings from dev speakers
10 and 11. The 8(d) count is still made, and a planted overlap must still be detected.

A8 (supersedes 0a item 12). Run base: the brain-side widening commit, which must have PR 14's head as an ancestor. It
is not on origin/main. Under the P4c amendment, a result is claimable for main only after PR 14 and the widening land.

A9 (new, disclosed). **Readout width.** The 1b ridge reads x = [phi_{t-1}, 1], so it has N + 1 features from at most
99 prequential samples. At N 2048 that is about 20 times more features than samples. v27 keeps the registered readout
unchanged: changing it would make this a new test [D2]. Stated [D2a, B]: ridge penalty P = 1.0 I with 0 at the
bias (v26 1b); features are NOT scaled (phi is the raw mean fired mask in [0, 1]; the bias is 1). [D2b, B] Before
the A-section, Gate 2's plant (TAG 202) and oracle control (section 5) are re-run at the pinned N against v26's bar
(t > 1.7081; the oracle's TAG 202 and TAG 242 known answers to three decimals). A failure at the new width is a NEW
VERSION, not a tweak. [D2, A] Pool-side reading, decides nothing: the same ridge on a fixed 256-unit subset of pool
rows, drawn now as rng.choice(N, 256, replace = False) from numpy.random.default_rng(SeedSequence([262, N])) (TAG
262, unused by v26; two-element key only), sorted ascending, reported beside the reach check and Gate 2. At N 256 the
subset is all rows. The reach check in section B is what shows whether a frame-t signal
is visible through this readout at this width. Disclosed: the planning SD (0.0191) came from N 256 on another stream.
It is UNVERIFIED here too, and the SD pilot reports it.

A10 (new). The NULL-RECORD (v25 section 9) names units N at the pinned value. The 10x axis stays as v25 section 9
names it. Item 9's disclosure (Settled integrates 65 ticks against Carried's 1) is unchanged.

A11 (owed code, not built here). `g1c_real_pool.py` builds the Settled arm with `make_pool("lsm", PD_POOL_CONFIG,
...)` at the module's N_IN, and builds zero drives as `np.zeros(N_IN)`. At the run base, both must take
(n, n_in, k_in) from the brain's own reservoir, so that Carried and Settled are still one network in two forms. Section
6's red (i) and red (ii) are what catch a mismatch. This edit is made at the run base, because PR 14's `make_pool` has
no width arguments. It is a build item for the A-section, not a text change. [A-C3] It joins the build red list: a red-first test that
Carried and Settled are built from the brain's own (n, n_in, k_in), plus a planted width mismatch (Settled or the zero
drive at another width) that must red.

## B. The planted-leak reach re-check (the reason this amendment exists)

B0. [B-M1] **Pin line first.** Before any B step, a dated line appended to this amendment names: the run-base commit,
the map shape (I or E) with its sha (c + normaliser sha under (I); encoder weight sha under (E)), N, N_IN, k_in, and
the pool config hash. Both reviewers confirm that line before B2 starts.

B1. **Seeds kept, not redrawn.** The Carried leg runs on TAG 232 (SeedSequence([232, i]), i = 1..26), the same 26
synthetic recordings it ran on in v26. Moving to new seeds after a miss would be seed-shopping. The pin change is the
declared cause, and it is written down before the re-check. [D1] No second TAG is ever used for this check: TAG
232 stays for every later reach re-check (for example after a further, wider input map). The oracle leg (c_t visible) and its no-leak reading
(TAG 242 known answers) are pool-free and unchanged. The build re-confirms them to three decimals.

B2. **Order. All of it runs on synthetic recordings only, before the A-section and before any CI-IN datum.**
1. Positive control (shows the harness can fire at this width), as FINDING-LOOKAHEAD-1202.md built it (draft PR 54,
   branch `claude/finding-lookahead-1202` e6b27390, `docs/handoff/g1c-retest/FINDING-LOOKAHEAD-1202.md`, "Localisation"):
   the same arms, shift, readout and t rule, with the input map's output replaced by a fixed pattern per category,
   rebuilt at the pinned N_IN, on the test-only TAG 9003 the finding used (not a registered stream). Leak leg must read
   MET (t > 1.7081) and the no-leak leg NOT MET (Dec 2 at width 64: 106.072 and 0.187). If not, that is a harness
   defect at the new width, fixed before the reach check. Under (I) the pattern stands in for u after the normaliser and
   clip [D5].
   **Pinned pattern rule (r2.3; the Dec 2 drawing code was not kept, PR 54 087951d4 README), any width:**
   `g1c_real_pool.readable_drive(cats, n_in)`: category c of 1b's 21 sets block c of 21 contiguous blocks of the n_in
   elements (n_in // 21 each, the remainder to the last block) to 1.0, all else 0. No RNG: nothing is drawn or picked,
   so the same rule holds at every width, which answers B(b) and A's condition. Why these values: amplitude 1.0 at
   density about 1/21 gives mean square 3/64 = 0.047 at 64 wide and 33/700 = 0.047 at 700 wide, which is r5's input-law
   target (1.73^2 / 64 = 0.047). Recordings: TAG 9003 synthetic recordings 1..26 (test-only, as on Dec 2).
   **Self-check (written before it was run):** binding = at the pinned N_IN, the leak leg reads MET (t > 1.7081) and
   the no-leak leg reads NOT MET. The Dec 2 lines in `docs/handoff/g1c-retest/LOOKAHEAD-READABLE-DRIVE-1202.out`
   (leak t 106.072, mean D 0.6395; no leak t 0.187, mean D 0.0008; u-leak acc 0.686) are the reference for direction
   only: the Dec 2 pattern is lost, so exact equality cannot be required, and the rebuilt rule's own width-64
   reading is recorded below as the new reference (section F).
2. Input-reach reading, reported beside, pool-free: the 1b ridge on x = [u_t, 1] (the input sees frame t) minus the same
   ridge on x = [u_{t-1}, 1], paired t over TAG 232. It decides no claim, but it routes B3's rows, so it has a bar
   [B-M2]: **MET iff the one-sided paired t over the 26 is above t_crit(25) = 1.7081**. Same normaliser and clip as
   step 1 [D5].
3. **The reach check:** the planted look-ahead Carried leg (Carried row after frame t+1 stands in for row t;
   `arm_d(..., look_ahead=True)`) through the pinned input map and pool, on TAG 232. **MET iff the one-sided paired t of D
   over the 26 is above t_crit(25) = 1.7081** (v26's bar, unchanged). One evaluation, no looks. The SD = 0 rule of v25
   section 3 applies.

B3. **Outcomes, all fixed now:**
| positive control | reach check | input-reach (beside) | reading | what happens next |
|---|---|---|---|---|
| MET | MET | any | the leak is reachable | v27 goes on to red (a) TAG 222 (and 2222 if needed) before the A-section, as v26 says |
| MET | NOT MET | MET | the input carries the frame-t signal; the arm path, pool or readout does not pass it on | [D3] arm-path reds (i) and (ii) run first, plus a named check against any defect they point to. Either fails: build defect, fixed before the A-section. Both pass and no named defect: recorded POOL FINDING "the input carries the frame-t signal and the pool or readout at N = [pinned] does not pass it on", reported with the 256-subset reading (A9); v27 NOT run; step 3 goes to the owner as in row 3. A fix needs a planted red that fails before it and a dated amendment both reviewers confirm; only then may the reach check repeat, on TAG 232 |
| MET | NOT MET | NOT MET | pin-caused, as on Dec 2: the input map does not carry 1b's category | v27 is NOT run. RUN-RECORD with the reason. Step 3 goes back to the owner (B4) |
| NOT MET | any | any | harness defect at the new width | fixed and re-pinned before the reach check. Never re-drawn on new seeds |

B4. **If the reach is pin-caused again** (expected if the brain keeps a 64-wide encoder, see 0.4), there are three
honest options. The owner rules on them later, not now:
- (a) Wait for an input map that carries the category (a 700-wide input, or step 4's wider encoder if it carries it).
- (b) A new test that defines categories in the input map's own space instead of the raw frame. That is a different
  question from v26's, so it needs its own pre-registration.
- (c) Close step 3 as not measurable through this brain's input, with a structural record (P8 amendment item 4: "a
  constant input" class). The reservoir is an owner-drawn P4d part and is never deleted on it.
Recommendation [D4, A+B]: (a) wait, bounded by step 4's owed 640-unit encoder retest or 2026-12-31, whichever comes
first; then (c), only if neither a 700-wide input nor the adopted 640-unit encoder reaches. The reservoir is never
deleted on it, and closing step 3 is the owner's call. (b) stays out. RIW's tie rule is not touched here; stated only:
a (64, 2048) pick keeps the 64-wide encoder and predicts row 3 of B3.

B5. **What this re-check does not cover.** A MET means a frame-t leak into the Carried path is visible through the
readout at this width. It does not mean a real one-frame carry (which is much weaker than a whole frame) is visible. Gate
2's plant and oracle (section 5) remain the measure of that, unchanged.

## C. Gating, unchanged from v26

- Freeze needs both reviewers. No re-freeze without both. The A-section follows v26 section 4 with A1-A11 folded in.
- No real data and no registered seed before the freeze. [B-L3] The reach check uses the fixed TAG 232 (B1), which is
  synthetic, and runs after the freeze and after the B0 pin line, as v26's planted case did. A dev-only feasibility read, if anyone wants one, uses a test-only TAG (as `test_g1c_real_pool`
  uses 9004) and is disclosed.
- Placement (v26 section 0): G1C-NEW was to run before CI1 v1's first run. CI1 calibration started before this
  amendment. The disclosed effect is that G1C-NEW's history reading reaches CI1 only after CI1's calibration. Nothing in
  CI1 depends on it (CI1 v6 has no pool-fed scored learner).

## D. Reviewer questions (r1, answered; folds above)

1. Is keeping TAG 232 right (B1), or should the reach check have its own TAG since 232 was read once under v26?
2. A9: keep the registered readout at N 2048 (author's choice), or treat N 2048 as a new version?
3. B3 row 2: is "build defect" the right word when the input carries the leak but the pool hides it, or is that a
   result about the pool worth recording on its own?
4. B4's recommendation.
5. Under (I), does the normaliser applied to synthetic frames (A2) change the known answers? The oracle's answers are
   pool-free and input-free, so the author expects not.

r1 answers: D1 keep TAG 232, never a second TAG (B1). D2 keep the readout, with A9's stated penalty, Gate 2 re-run at
width and the 256-subset reading. D3 row 2 reworded (B3). D4 recommendation per B4. D5 answers unchanged; normaliser
disclosure in A2. Outside this text (B's LOW 4): the RIW 64-wide cells measured the retired projection, so a widened brain
with the trained 64 encoder is a transfer gap; passed to the widening thread by reviewer B.

## E. Source file and what is still owed

- FINDING-LOOKAHEAD-1202.md: draft PR 54, `claude/finding-lookahead-1202` e6b27390,
  `docs/handoff/g1c-retest/FINDING-LOOKAHEAD-1202.md` (byte copy). Disclosed from it: TAG 232 has been read three times
  under v26 (untrained test encoder n 8; pinned encoder n 8; pinned encoder n 26, t 0.270 on clean 0284f12e). B1 keeps
  TAG 232 anyway: those reads were under the v26 pin, which v27 replaces, and they are the reason for this amendment.
- Carried from the finding [B(c)], disclosure only, no bar effect: on Dec 2, real SHD TEST-split frames (40 recordings,
  outside G1C-NEW's dev sample) were read through the production arms. Held-out category accuracy: raw frame 0.529, u
  (64-wide encoder) 0.218, pool 0.176 (majority 0.158). So under (I) it is already known that the raw 700-wide frame
  carries 1b's category; B2's readings are still made and decide as written.
- Owed: LOOKAHEAD-READABLE-DRIVE-1202.out (or the code that drew the per-category pattern), so step B2.1 can rebuild the
  pattern exactly at a new width. LOOKAHEAD-232-1202.out is not needed by this text.

## F. Rebuilt positive control, width-64 reading (2026-12-06, cloud, test-only TAG 9003, synthetic only)

Run on 65a30c63 (rule and binding committed before the run), N_IN 64, pool seed 0, n 26, Python 3.14t:
- leak: t = 71.626, mean D 0.6037: MET (Dec 2 lost pattern: 106.072, 0.6395)
- no leak: t = 1.702, mean D 0.0070: NOT MET (Dec 2: 0.187, 0.0008)
The binding holds, so the rule is the new reference at width 64. Disclosed for the reviewers: the no-leak t sits
0.006 below t_crit(25) = 1.7081. TAG 9003's categories are iid, so no real history exists there; a single draw near
the bar is within chance (about .05 above it). Nothing was re-run, re-seeded or changed after this reading. If the
reviewers want a margin for the no-leak leg, it has to be a new dated line before B0, not a re-draw of this one.
- Per-recording signs (same deterministic computation re-read for the counts, not a new draw) [fold 2]: leak 26 of 26
  recordings D > 0 (0 below, 0 ties), mean D 0.6037; no leak 12 above 0, 5 below, 9 ties, mean D 0.0070. Disclosed: the
  no-leak split leans positive (12 vs 5 among non-ties); this is the reading that tells chance from a systematic
  harness bias, and it is left to the reviewers, unchanged.
- No-leak margin (ruled 2026-12-06, no new rule) [fold 1]: at the pinned width a no-leak MET has about a 5% chance even
  with a sound harness. Under B2.1 it is still treated as a harness defect: the arm-path reds (i) and (ii) run first,
  and it is never re-drawn. Known cost, recorded: a chance MET could stall step 3 with no defect to find. The
  reviewers crossed during the debate (A moved to no margin, B to the margin); the tie fell to the default (no new
  rule). The losing position, recorded: a pre-data margin of t 2.787 on the no-leak leg for the pinned-width run, which
  would cut the false-block rate from about 1 in 20 to about 1 in 200, where without it a chance MET stalls step 3 with
  no exit.
- Pin [fold 3]: `readable_drive` is pinned by the blob sha of `src/snn_data_lake/instruments/g1c_real_pool.py`,
  `42192305099f60cea79ed5c270703c46b0fcf7b2` (commit 5e6eef8a). The 64-wide reference is leak t 71.626 / no leak t
  1.702 (above). B2 step 1 at the pinned width calls this same function, `readable_t`, unchanged, with n_in set to the
  pinned N_IN by the A11 build item.
