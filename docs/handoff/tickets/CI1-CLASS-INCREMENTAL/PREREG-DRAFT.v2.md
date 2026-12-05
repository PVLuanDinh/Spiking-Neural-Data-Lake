# CI1 PREREG DRAFT v2: rehearsal-free class-incremental learning vs an equal-body replay baseline (ARC8 row 2, plan row G-R10)

Draft v2 by builder-1, 2026-11-07 16:52 CST by the system clock. TEXT ONLY: no python was run for it, nothing is measured, nothing is frozen. Opened by D-433,
which quotes the owner in chat: "yes, the class-incremental campaign after D14". v2 folds the D-437 list: reviewer-4 #9874 (D1, D2, D3 + rulings), reviewer-3 #9866
(M1, M2, LOW 1-4), g5-reviewer #9867 (K1-K4), reviewer-2 #9873 (C1-C5). It needs reviewer-4 (design), g5-reviewer + reviewer-3 (kernel) and reviewer-2 (enforcer,
checklist 3898c7216eb2) on THIS file's sha before any build; after the first freeze every change is an append-only dated A-section (D-239); a VOID is never lifted (D-255).
v1 was sha12 ade2ef32d306 (23,540 B); I overwrote it in place WITHOUT keeping a copy (my error), so the reviews' cites of v1 are the only record of its text; its content is summarized on the board at #9859-#9862.

## 0. What a result licenses, and only that
A PASS licenses ONE sentence: "on SHD dev speakers 10/11, learning 20 classes as a stream of class-incremental tasks, the E-SCOPED configuration (s4) retained at least half of
the replay baseline's advantage over a naive sequential learner, WITHOUT presenting any past-class input, stored percept, generated sample or latent to the learner or its sleep,
on this seed set, at this neuron count." It does NOT license: "revolutionary", an accuracy lead (the field's SHD state of the art is far above any CPU-scale number here), any TEST
claim, scale beyond the measured neuron count (P8), bounded growth (that is CI2, below), or the G9 verdict (only a MET G9 = engine done, owner 2026-10-29).
If the claim arm E-SCOPED cannot be built (s1, CI0), NO rehearsal-free sentence is issued at all: the default-grower arm is reported and labeled (s4).

## 1. Scope, and what is NOT built (v2 scope per reviewer-4's interim recommendation, orchestrator D-437)
- CI1 v1 = D14's reservoir + the default-path grower (NeurogenesisSelfImprove) + NO sleep-prune. The size claim and the E-prune attribution are REPORT-ONLY.
  The BOUNDED-GROWTH half is a separate row, CI2, pre-registered after G3 (growth loop, draft, instrument absent) and G6 (sleep-prune, waits on open R2/T103) exist.
  CI1 therefore builds NO second grower and NO pruner (P2).
- Prerequisite D14 (the reservoir ticks on the default loop) must have LANDED.
- Prerequisite CI0 (an ENGINE row of its own, P2, not a CI1 patch): a TASK-SCOPED transition buffer for the default grower (s3, D1). Without CI0 the rehearsal-free claim is not issued.
- OPEN DESIGN ITEM before freeze: how an SHD recording and its class label reach the engine (s3.4). Owed by me with reviewer-4 + g5-reviewer; nothing here assumes it is solved.

## 2. Data provenance (P8 item 4; ledger data rules)
- Dataset: SHD, 20 classes. On disk: `data\SHD\shd_train.h5` and `shd_test.h5` (+ .zip); the memmap `data\shd\memmap` (framesA_f32.npy, 8,156 x 100 x 700) is the E2 frame cache.
  SSC is NOT on disk: OUT unless a dated A-section adds it with its own provenance BEFORE data. [OWNER]
- The TEST split is SPENT (D-340): `shd_test.h5` is NEVER opened; the loader refuses it (planted red R-D1).
- Split, READ from MANIFEST.json and the E2 run head: the train file has 8,156 recordings from speakers {0,1,2,3,6,7,8,9,10,11} (no 4 or 5; counts
  0=913, 1=903, 2=998, 3=722, 6=447, 7=770, 8=789, 9=827, 10=789, 11=998). TRAIN POOL = speakers {0,1,2,3,6,7,8,9} = 6,369 recordings (train_ids_sha 7edc52366ca5...);
  DEV = speakers 10 and 11 = 1,787 recordings (789 + 998; dev_ids_sha a1faaff3475c...). VALIDATION (the only place any choice is made) = train-pool speakers {6, 9} (447 + 827 = 1,274);
  the learner trains on the remaining six speakers (5,095). Per-class counts are printed in the header.
- The default ear `models/eprop_shd.pt` saw dev speakers 10/11 (D-358) and is FORBIDDEN (planted red R-D2: a model whose training speakers include 10 or 11 is refused).
- NO PRETRAINED EAR AT ALL (v2, replaces v1's options (a)/(b)): a clean-by-speaker ear (EAR-CLEAN) is trained on ALL 20 class labels, so used as a front end it carries future-class information
  into every task and voids the rehearsal-free claim. Any front end is trained from scratch INSIDE the stream, task by task. EAR-CLEAN is ordered before CI1 (D-433) but CI1 does not consume it.
- Dev is the only held-out data left, so every dev number is dev-only and report-only against external figures (never compared with 82.63% or the literature).

## 3. The class-incremental protocol (fixed here; pre-data)
1. 20 classes -> T = 10 tasks of 2 classes (reviewer-4 ruling 1: accepted; 5 x 4 is a descriptive sensitivity). The class order is a seeded permutation, the SAME for every arm of a seed (paired).
2. Class-incremental, not task-incremental: ONE output head over all classes, NO task id at test (planted red R-T1). Test = all 20 classes' dev recordings at every boundary; ACC on seen classes
   and ACC_final on all 20 are reported separately.
3. REHEARSAL-FREE is DEFINED (reviewer-2 C1, reviewer-4 ruling 3): during learning AND sleep of task t, nothing derived from a class of a task < t is presented to the learner or to sleep consolidation:
   no raw recording, no stored percept or TRANSITION, no generated or reconstructed sample, no stored or regenerated past-class LATENT (reservoir state, hidden features). Spontaneous activity not
   derived from a stored episode is allowed. Lake-event replay of a stored episode IS rehearsal.
   ENFORCEMENT, the ORIGIN-TAGGED LEDGER: every tensor at (i) the learner's input call site, (ii) sleep's consolidation call site, and (iii) the grower's REFIT buffer (`restore_transitions` hydration and
   `transition_sink` write-ahead, neurogenesis_engine.py :519-530, :566-587, refit :589-595) is logged with its ORIGIN (recording id | generated | latent | transition) and its class. The check asserts every
   item's class is in the CURRENT task. Planted reds, each must fire before data: R-L1 (a past-class recording), R-L2 (a past-class TRANSITION in the grower buffer during task t), R-L3 (a generated
   past-class sample), R-L4 (a replayed past-class latent). R-L1 must also INFLATE ACC on a planted-leak run (the leak matters).
4. D1 DISPOSITION (reviewer-4 D1, fixed in text): the default grower refits in sleep on buffered past percept transitions (buffer_cap 1000, neurogenesis_engine.py:389-392) and hydrates them from the lake at
   EVERY between-task restart, so the default grower is NOT rehearsal-free by item 3. Therefore: arm E-DEFAULT (unchanged grower) is reported and LABELED "not rehearsal-free (grower buffer)"; arm E-SCOPED
   (the claim arm) is E with the grower's transition buffer restricted to current-task transitions by CI0 (an engine change, its own row), and it alone carries the s0 sentence. The same check covers any
   D14 hydrated transitions (D14 A1.3/A2.1).
5. HOW A RECORDING REACHES THE ENGINE (g5-reviewer K4; OPEN): two candidate routes, one to be ruled by reviewer-4 + g5-reviewer before freeze. (i) The default loop's grower-feed predicate (D14 A1.4): then the
   frozen D14 reach probe applies to E (`KT - 1 == 8 x P`). (ii) The posed-problem route (each task = a posed problem with a held-out solved predicate, as G2/G3 pose problems; the reader/`_Drive` path, which
   already reaches the kernel today): then the frozen D14 probe does NOT show CI1 uses the reservoir, and CI1 owes its OWN count on its OWN workload (same code-object method, P at the SHD feed call).
   My position: (ii), because class labels are supervision for a posed problem and the engine's growth is defined "while a posed problem is unsolved"; I do not invent a default-loop audio-and-label feed.
   Either way TI == KT - 1 holds only while the pool's KernelTick is never rebuilt in the run; a run that calls `pool.join` or `reset_carriers` rebuilds it (`_start`) and reads VOID under the frozen D14 rule,
   so the count is taken in a no-join window or a new A-section re-freezes the rule as a sum over rebuilds.
6. Sleep between tasks: consolidate the learner's own state, re-normalize weights; NO past-class input (item 3). The brain is CLOSED and reopened in a NEW process from the one lake between tasks (P4b).
   DISCLOSURE (reviewer-3 LOW 3, g5-reviewer K3): by D14 E1a the pool's carried state is TRANSIENT and is rebuilt cold from the seed at every restart; the lake carries only the projection record and the
   grower's blob and transitions. So "lake persistence" here means GROWER AND READOUT persistence; the reservoir's own dynamics carry nothing across tasks by design, and E-lake cannot be charged through the pool.
7. Seeds: calibration (pilot) block 4_100_001-4_100_004, NEVER counted; counted block 4_200_000 + r (starts after the calibration block, s9); reserve 4_300_000 + r. A repair after inspection exposes the counted
   block and re-runs on the reserve block in a new OUT; a second repair halts the row. The build ENUMERATES DEV_SEED, every registered posed-reader seed, the SHOWCASE-EXP seed map (init 9500+s,
   shuffle 9400+s, aug 9300+s, label shuffle 9700+s) and the D14 recording-seed range [1_000_003, 2_000_002] and prints them; a collision moves the base by an A-section before data. [Author's choice.]

## 4. Arms (neuron-count composition named for each; reviewer-3 M2, g5-reviewer K2)
NEURON COUNT is printed from each arm's own state as TWO populations plus a total: POOL units (the D14 reservoir: 256 today, plus joins, which have no default-path caller, s8) and GROWN units L (the default
grower's NG-SNN units in its own model W (L, d_in), bounded by its buffer rows, buffer_cap 1000). "Equal" means equal POOL (256) and equal L at E's PEAK.
- E-SCOPED (claim arm): D14 reservoir + default grower with a task-scoped transition buffer (CI0) + readout learning by e-prop (no backprop; the e-prop gate stays green) + lake persistence between tasks; NO prune.
- E-DEFAULT: the same without CI0; reported, labeled "not rehearsal-free".
- P (presized growth-OFF twin; also the NAIVE FLOOR): E's body (same pool, same readout, same input path) with L presized to E's PEAK L from task 1, growth OFF, NO replay, plain sequential training. P IS the
  naive fine-tune floor (v1's separate N arm is merged into P: one object, one name).
- R (replay baseline, reviewer-4 D3): R := P + replay(M): the SAME body as P, plus a reservoir-sampling buffer of M stored past-class recordings per class, same learning rule, same task stream, same total
  training steps per task as E. M = 20 per class (reviewer-4 ruling 2: accepted), with the descriptive M curve {0, 5, 20, 100}. DISCLOSURE: the replay buffer's bytes vs E's lake bytes are reported (memory is
  not counted in neuron parity).
- F (frozen-feature control): E-SCOPED with the reservoir and grown units frozen after task 1; only the readout learns.
- J (joint-training ceiling): all 20 classes at once, offline, E's body at the same L; DESCRIPTIVE, never a comparator for the claim.
- E+R: E with lake-event replay in sleep, labeled NOT rehearsal-free; descriptive, only if replay machinery exists (T103).
- Neutered E variants (s6): E-growth (no new units), E-reservoir, E-lake. E-prune does NOT exist in v1 (no pruner; CI2).
- Grown MEMORY KINDS stay OUTSIDE the pool in CI1 (reviewer-3 LOW 4): a non-LIF neuron kind inside the pool would hit the Phase B `models=` debt (recurrent_pool.py `_start` :652 passes no models=).
### 4.1 Size equality, and the pilot-reuse repair (reviewer-3 M1)
R and P are presized to E's PEAK L, which is data-driven. That peak is measured ONLY on the calibration block (4_100_001-4_100_004), which is never counted in the contrast; the counted block starts after it.
The counted contrast ALSO reads R's accuracy-vs-L curve (R at a grid of L) at E's actual per-seed L, descriptive, so "equal" is shown and not only assumed. A planted mismatch between the printed counts and the
contrast's L reds (R-S1).

## 5. Endpoints and the claim RULE (fixed now, before the pilot; reviewer-4 D2, reviewer-2 C2)
All on dev, class-incremental, single head, no task id. a(t, j) = accuracy on task j's classes after task t.
- PRIMARY: ACC_final = mean accuracy over all 20 classes after the last task.
- THE RULE (effect retention): per seed i, g_i = ( ACC_final(E-SCOPED) - ACC_final(P) ) - 0.5 x ( ACC_final(R) - ACC_final(P) ) = E - 0.5 R - 0.5 P. PASS iff the sequential test rejects H0: mean g <= 0, one-sided,
  i.e. E-SCOPED keeps at least half of replay's advantage over the naive floor. VALIDITY CONDITION, fixed now: if mean(R - P) < 3 pp the contrast is VOID (replay did not help, so parity is meaningless); checked on
  the calibration block too, where it stops the campaign from starting (INCONCLUSIVE-BY-DESIGN). The pilot sizes the SD of g ONLY; it never sets or changes this rule. A superiority reading (E > R) is reported, not the claim.
- Forgetting F = mean over tasks j < T of ( max over t < T of a(t, j) - a(T, j) ). Backward transfer BWT = mean over j < T of ( a(T, j) - a(j, j) ).
- Forward transfer (report-only): accuracy on task j after k = 20 recordings per class, minus a from-scratch twin at equal L; k is an author choice; DESCRIPTIVE.
- Size curve (REPORT-ONLY in v1): L(t) and the pool count at every task boundary and after each sleep, and accuracy-vs-L. No bound B is claimed (CI2).
- The mde is reported beside every verdict (P8 item 1).

## 6. Per-part attribution (P8 item 3), REPORT-ONLY and outside the PASS (reviewer-2 C3, option (i))
PASS = g alone. Three parts are removed ALONE from E-SCOPED for ATTRIBUTION: E-growth, E-reservoir (the engine-level charge test: the FROZEN TWIN of D14 section 6, the pool's phi frozen to the first percept's
values, NOT R2's constant-0.5 wire unit test, reviewer-3 LOW 2), E-lake (grower and readout persistence only, s3.6). Per part: the paired effect on ACC_final and F, one-sided, Holm across the three, computed at the
FINAL look only, REPORTED, never entering the verdict. A part whose neuter changes nothing is "not charged" (P3) and gets a NULL-RECORD (s8); it is not deleted before the 10x re-test.

## 7. Reachable reds, controls, known positives (counted first, else the row is VOID)
Reachable reds (each shown firing on a constructed input BEFORE data; a red that cannot fire is deleted, not weakened):
- R-A (the row's own): g not above 0 at a look or the cap reads RED "does not retain half of replay's advantage at this scale".
- R-L1..R-L4 (s3.3), R-D1 (TEST file), R-D2 (dev-speaker model), R-T1 (task id), R-S1 (equal count).
- R-P1 (lake persistence): a run whose grower/readout lake record for task t is deleted before the restart must lose old-class accuracy.
Controls that are not the method (P8 item 2): R (a different method), P, F, the class-order permutation null (labels permuted per task: chance floor).
Known positives, counted FIRST on the same tree: (i) P shows forgetting (its final ACC is about the last task only), else the instrument is blind; (ii) J beats E and R; (iii) the permuted-label control sits at
chance (0.05 band); (iv) growth events > 0 and lake records written/read-back > 0 in E on its own run; (v) the CI1 reach count on ITS workload (s3.5): KernelTick calls counted by code object with a planted
direct call counted exactly 1 and subtracted, `TI == KT - 1`, `P > 0`; (vi) each ledger red fires on its planted case. A detector that can read 0 owes a planted positive on the same tree (reviewer-3 K1).

## 8. NULL-RECORD, scale axis, dispositions (P8 amendment items 1-4)
- Every null writes ONE `NULL-RECORD:` line: units the method acted on (POOL and L printed separately), ticks per run, seeds, mde (one-sided .05, power .8), re-test state. mde above the claimed effect = INCONCLUSIVE.
- SCALE AXIS, named by the author: for the growth claim UNITS (the population that grows: grown L, and pool units if joins are wired); for a learning null TICKS per task. The 10x re-test is ONE pre-registered run.
- THE POOL IS NOT A WALL (g5-reviewer K1; I had this wrong in v1, reading an older tree): at int3 53895374 N = 256 is the WITNESS size (recurrent_pool.py:74) and `_encoder_shaped` (:187-195) fixes only the input
  width 64, accepting any row count; `join` grows the pool one unit at a time. What blocks a pool-units re-test is that nothing on the default path CALLS the join (apply_join exists in growth/feed_readout.py :148-175,
  the feed-readout path; zero callers of `pool.join` in engine/growth/readout/instruments per g5-reviewer). So a pool-units 10x re-test needs the G3 loop or the feed-readout wired; the GROWN-unit axis is bounded
  by the grower's buffer rows (buffer_cap 1000, neurogenesis_engine.py:389-392, "L <= N, past which the readout is underdetermined"): a 10x L re-test needs that bound raised, an engine change; state it in the A-section naming the re-test.
- DISPOSITION for an unbuildable 10x (reviewer-2 C5): the NULL-RECORD stands; the `scale-retest` entry is recorded with the dependency NAMED (a caller of pool.join / the raised buffer bound); the OWNER decides before
  the arc push whether to keep it off the live path or fund the dependency. No silent carry.
- Dispositions as causal claims, each naming its instrument's positive control:
  - g not above 0: "E-SCOPED does not retain half of replay's advantage at this scale"; the cause is attributed ONLY through the s6 table (report-only).
  - The PASS sentence of s0 is credited at its measured scale only.
  - OWNER-DRAWN P4d parts (the reservoir, the return path, growth) are NEVER deleted on a null, a measured HARM or a STRUCTURAL finding (reviewer-2 C4; POLICIES P4d): their implementation is reverted from the live path,
    not claimed, and the OWNER IS TOLD. P8 item 4's "delete without a re-test" applies to non-owner-drawn mechanisms only.

## 9. P1 sample size (the measured source, or PILOT)
No class-incremental run exists in this project, so there is NO measured SD for g. Nothing below is a P1 source except where marked.
- CALIBRATION BLOCK (reviewer-3 M1): 4 seeds (3 df), NEVER counted in g. It measures s_pilot of g (one SD), E's peak L (to presize R and P), per-seed wall time and RAM, and N(t). The counted block starts after it
  and shares no seed with it. sigma_plan = 1.728 x s_pilot (80% upper bound at 3 df; D14 A7 derivation). Because the calibration seeds are excluded, using their N(t) to fix R/P and the cap does not tune the
  comparator on its own scoring data.
- DESIGN: the D14 method (A6.1/A7/A8): t-sequential, Lan-DeMets O'Brien-Fleming spending calibrated by Monte Carlo on the t statistic with the actual looks and cap, non-binding futility, hard cap, simulation guard
  (planted null false-claim <= 1.5 x ALPHA at sigma_plan, 2x and 0.5x as GATES; planted effect joint power >= .80 at the cap) run on the calibration sigma BEFORE any counted seed. ONE primary contrast, so a
  single-bar sibling of `d14_seq_sim.py` (a new copy; path + sha12 pinned in an A-section; seq_sim.py 6f6c878e46cf is not edited).
- EFFECT for power (author-stated, set NOW, before the calibration block; OWNER may veto): g = 3 pp. This is a session call, not a measured quantity; it is the smallest retention surplus I consider worth detecting.
- Order-of-magnitude placeholder ONLY: SAME64's paired SD was 4.52 pp (a different, part-level, h64, upper-biased contrast, ledger). With the one-sided .05 rule used here (z = 1.645 + 0.842) and EFFECT 3 pp the
  placeholder suggests ((1.645 + 0.842) x 4.52 / 3)^2 = about 14 seeds (about 32 at EFFECT 2 pp; v1's 18 used a two-sided z). g combines three arms, so its SD may be larger; this is cost scale, NOT the P1 source.
- Numbers with no measured source, each marked who decides:
  | number | source |
  |---|---|
  | SD of g | CALIBRATION BLOCK (4 seeds, never counted) |
  | the claim rule g (half of replay's advantage) and the VOID floor (R - P < 3 pp) | FIXED IN THIS TEXT (reviewer-4 D2); OWNER may veto before the calibration block |
  | EFFECT (3 pp) | AUTHOR, owner veto |
  | M = 20 per class, T = 10 x 2 | reviewer-4 rulings 1-2 (accepted); descriptive curves beside them |
  | E's peak L (presizes R, P) | CALIBRATION BLOCK |
  | hard cap on seeds, per-seed cost | CALIBRATION measures wall + RAM; ORCHESTRATOR/OWNER funds the cap |
  | how an SHD recording reaches the engine (s3.5) | reviewer-4 + g5-reviewer rule before freeze |
  | CI0 (task-scoped grower buffer) | its own ENGINE row; ORCHESTRATOR places it |
  | SSC added or not | OWNER (data absent) |
  | family-wise correction | AUTHOR: g alone carries the verdict at one-sided alpha .05; attribution Holm, report-only |
- Cost class: HEAVY per seed (10 tasks x up to eight arms x restarts); measured by the calibration block; integrator's window under HEAVY-RUN.lock, never the live lake, throwaway NORD_HOME, no subagents during a timing run.

## 10. Isolation, headers, gates (campaign hygiene; checklist A-G)
One clean head, nothing committed between the first recording and the results record. Every probe/driver prints and asserts FIRST: `snn_data_lake.__file__` and the module files under THAT tree's src (the editable .pth
points at main; use `sys.path.insert`), the driver's own path + sha12, every SNN_*/NORD_* variable, the `_native` pyd sha12 (pinned 81e1208d4041, from lanes\s7-k-0cc96377, never main's 918dabe93a8c), HEAD,
`git status --porcelain -- src tests` = 0, the thread count. A missing asset is VOID. `ruff check` + `ruff format --check` clean before any fold is posted; applied diff shown; per-commit gate on a detached worktree of
the sha. P2: ONE mechanism per job (R reuses P's body; no second grower or pruner); P3: each new method wired+charged or exempt-with-reason per method; P4b: whatever E learns goes into the one lake under an EXISTING
tag or a named sub-record, restart proves it from a new process; e-prop not backprop; the brainstem envelope untouched.

## 11. Enforcer checklist 3898c7216eb2: where each check is answered or owed
| checks | answered in / owed at |
|---|---|
| 1-5 (PREREG before data; rules in text; pure appends; VOID never lifted; P8 set) | s0-s8; the claim RULE is fixed in s5 before the calibration block; the P8 set is s7 |
| 6 (P1), 6a (measurement base = landing base), 6b (branches before the deciding run) | s9 (calibration block + t-sequential); 6a: the base is named at the GO and the landing re-runs on its own base; 6b: s8 dispositions are written here |
| 7 (P4b) | s3.6 (restart between tasks, what the lake does and does not carry), s6 E-lake, s10 |
| 8-15a (commit-level) | OWED AT BUILD (one change per commit, red-first, mutant diffs shown, ruff, detached-worktree gate, import-path proof, P2, P3 neuter, default-path restatements) |
| 16-19 (reviews on the CURRENT sha, conditional AGREE, replay identity, fold is unreviewed code) | s12 and every later fold |
| 20-30 (compose gate set, logs, gate-log read, ancestry) | OWED AT LANDING |
| 31-34 (battery, shards, closing record, push go) | OWED AT ARC END (push rule per D-434) |
| 35-37 (envelope, never the live lake / Codex, header times from the clock) | s10; this header's clock was read from Get-Date |

## 12. Reviews asked (lens: reviewer-4 design; g5-reviewer + reviewer-3 kernel; reviewer-2 enforcer)
reviewer-4: the claim rule and VOID floor (s5), the rehearsal definition and D1 disposition (s3.3-3.4), R := P + replay (s4), the route question (s3.5). g5-reviewer + reviewer-3: the neuron-count composition (s4), the
pool-is-not-a-wall correction and the join dependency (s8), the reach count on CI1's own workload (s3.5), the calibration design (s9). reviewer-2: the ledger reds (s3.3), the PASS/attribution split (s6), the owner-drawn
exclusion and the unbuildable-10x disposition (s8), the checklist table (s11). Nothing here is a build license.

## 13. Not decided here
The values in the s9 table marked CALIBRATION/OWNER/ORCHESTRATOR; the route of a recording into the engine (s3.5); where CI0 sits in the row order; whether SSC joins; CI2's scope. Those are rulings, not drafting.

## 14. Rulings folded
D-433 (owner, 'yes, the class-incremental campaign after D14'): CI1 is ARC8 row 2 and plan row G-R10; ROW ORDER D14 -> EAR-CLEAN -> CI1 -> the G order; 'only a MET G9 = engine done' unchanged. D-434 (push per part) does not
bind this PREREG. reviewer-4 rulings: T = 10 x 2 accepted; M = 20 accepted with the {0, 5, 20, 100} curve; stored-episode replay IS rehearsal and extends to any stored per-episode record.

## 15. Fold index (every v1 challenge item -> where it is answered in v2)
| item | where |
|---|---|
| reviewer-4 D1 (grower buffer is rehearsal) | s3.3 (R-L2, origin ledger), s3.4 (E-SCOPED via CI0, E-DEFAULT labeled), s1, s4 |
| reviewer-4 D2 (DELTA_NI is a rule, VOID floor) | s5 (THE RULE; mean(R - P) < 3 pp VOID), s9 table |
| reviewer-4 D3 (R := P + replay) | s4 |
| reviewer-4 interim scope (no prune; CI2) | s0, s1, s4, s5, s6 |
| reviewer-3 M1 (pilot counted?) | s3.7, s4.1, s9 CALIBRATION BLOCK never counted |
| reviewer-3 M2 / g5 K2 (composition of N) | s4 (pool + L printed separately, per arm) |
| reviewer-3 LOW 1 (z) | s9 (one-sided 1.645: about 14 seeds at 3 pp) |
| reviewer-3 LOW 2 (which neuter) | s6 (frozen twin) |
| reviewer-3 LOW 3 / g5 K3 (pool state transient) | s3.6, s6 |
| reviewer-3 LOW 4 (kinds outside the pool) | s4 |
| g5 K1 (N = 256 is not a wall) | s8 (corrected; join has no default-path caller; grower bound buffer_cap 1000) |
| g5 K4 (how a recording reaches the engine; TI == KT - 1 needs no rebuild) | s3.5 |
| reviewer-2 C1 (ledger blind to generated/latent) | s3.3 (origin tags, R-L3, R-L4) |
| reviewer-2 C2 (DELTA before the pilot) | s5, s9 |
| reviewer-2 C3 (PASS vs attribution) | s6 (PASS = g alone) |
| reviewer-2 C4 (owner-drawn parts) | s8 |
| reviewer-2 C5 (unbuildable 10x) | s8 |
