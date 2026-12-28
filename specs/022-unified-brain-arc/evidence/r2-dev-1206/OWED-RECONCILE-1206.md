# R2 / T103: owed list reconciled against the landing head (2026-12-06, pre-data)

Record only. Changes no bar, seed block, decision rule or design of `../r2-typed-replay-hydration.md`. Reads its D3 list
(owed before any 15010-15067 seed) against the landing branch `claude/project-thread-1sesx2` @ 223940e7 (PR 18).
No seed outside the dev block was read. No seed run of the instrument was made here (those go to the owner's machine).
Cloud box: Linux, 4 cores, Python 3.14t, `uv pip install -e .[dev]`.

## 1. The two "missing" branches are already on the landing head (territory over map)

The Dec 6 census said `claude/r2-instr-fix-1029` (64ce1ac4) and `claude/circadian-p4b-1029` (bcdd1fff) are not ancestors of
the landing head. True as ancestry, but their content landed as rebased copies:

- `git cherry 223940e7 <branch>`: r2-instr-fix 34 of 35 commits patch-equal on the landing head; circadian-p4b 82 of 82.
- The one non-equal commit is 6fd1344e (the discriminating finding (iii) red, blob 1370e287). The landing lineage stacked
  circadian-p4b on the older b311e78d red (5cb86d85) and then carried circadian's own evolved copy of the same test, with the
  xfail removed after the fix (1e63734d). So the pinned blob never sits in landing history; its job is covered by 5a below.
- Every file either branch touches is equal on the landing head or differs only by later landing work (e.g. replay_hydration:
  `GRADIENT_CLAIM` b4c0a3a9, the G67 chrono fix c6c71ee6, the GAP7 import move 18bd3066).

Nothing needs merging. A draft branch cut from PR 18 carries only this record and its logs.

## 2. D3, item by item

| D3 item | state at 223940e7 | where it goes |
|---|---|---|
| 1. instrument review status (D1 item 6) | OWED. Last reads: enforcer AGREE #7296 on round 8/9 (64ce1ac4), CLOSED #7297, #7334. Three later commits (b4c0a3a9, c6c71ee6, 18bd3066; +18/-4 lines) were never read by a panel. | cloud reviewers C+D (code) |
| 2. static review + landing of the D amendment | OWED. D1-D2.1, D1.2-D1.4 are on the landing head, marked "Not Codex-reviewed" / draft. | cloud reviewers A+B (design/policy) |
| 3. dev-seed run 15000-15007 of the fixed instrument, R2-c4 positive controls first; D1 item 4 `_sleep_tick` equivalence (route b) | OWED, machine. | owner's machine, heavy-run lock |
| 4. constructed reds of 2.4 + R2-c7 reds, torn/landed arms under the resident cache, on dev seeds | OWED, machine. Same campaign as 3. | owner's machine |
| 5. re-measure K0/K1 lake bytes and event sizes | OWED only before any of those figures is quoted; no bar rests on them (D1 item 1). Off the critical path. | with 3, optional |
| 5a. finding (iii) red shown FAILING on the fix's parent, recorded pytest log, --runxfail | DONE here (section 3). | - |
| 5b. K1g (R2-c7) arms on dev seeds, each 2.10 red fires | OWED, machine. Same campaign as 3 (the dev block runs R2_ROLES + P3_ROLES). | owner's machine |
| 5c. chrono_clean / C1 / twin_K3 amended for a restoring clock, landed with the fix | LANDED: r2-instr-fix rounds 4-9 (72730e93 .. f3a4c07f) + c6c71ee6 (G67). The dev-run reading (CHRONO and MOTOR fire only when planted) is part of item 3's campaign. | owner's machine (reading) |
| 6. confirmatory P1/P2/P3 | blocked on 1-5b. | later |

## 3. What ran here (logs beside this file)

- 5a, red on the unfixed base: blob 1370e287 at 6fd1344e (r2-instr-fix, the commit that lands it, no circadian fix), with
  `--runxfail`, dev seed 15000: FAILED with `AssertionError: restored clock is not the twin's at the cut` at :128 (step 0 vs
  the twin's 6). That is one of the two messages 5a names. `5a-runxfail-6fd1344e.log`, first line = the command. Note: the
  native crate under `native/` is byte-equal between 6fd1344e and 223940e7, so the module built for the landing head was
  copied into the 6fd1344e worktree.
- Same blob against the landing head (fix present), `--runxfail`: PASSED. `5a-green-on-landing.log`.
- Instrument `--selfcheck` at 223940e7: OK. `selfcheck-landing.log`.
- The instrument's own unit tests, never run before (the r2-instr-fix commits say "red/green queued"): 377 non-pool tests of
  `tests/test_replay_hydration_instrument.py` + `tests/test_r2_instr_fix.py` pass; the 8 pool tests (real restarts in private
  homes: K1, K4, cursor red, O_rng, FAILWRITE, bout kill, PARTIAL, torn survivor path) pass. The coverage line in the non-pool
  log is the subset's, not a failure of any test. These are a smoke of the instrument, not the battery and not a seed run.

## 4. The dev-seed campaign (D3 items 3, 4, 5b, 5c reading), as a run spec

- Tree: the draft branch head (= 223940e7 + this record; instrument blob 34d93fab, sha256 942f7af6...71e1). Pin it: the
  campaign stamps the instrument's sha256 and the src head into `verdict.json`.
- Base tree for the I arms: a checkout at e1b3ae3c (`_check_base` refuses any other head).
- Command (from the repo root, PowerShell, heavy-run lock held):
  `$env:PYTHONUTF8=1; $env:PYTHONPATH="src"; python src/snn_data_lake/instruments/replay_hydration.py --campaign <OUT> --seeds 15000,15001,15002,15003,15004,15005,15006,15007 --base-src <e1b3ae3c checkout>/src`
  (`--workers 1`, the default: each seed's 111 processes are serial; 90 R2 roles + 21 P3 roles + 6 base roles per seed).
- D1 item 4 (route b): the dev RUNBOOK's item 3 step 4 (`lanes/engine-1024/r2-devprep-row/RUNBOOK.md`, `r2dev-item3.ps1`,
  `r2dev_read.py equiv`; out of git, on the owner's machine) with `--base-src` = the tree of f2534a94's parent.
- Read: `verdict.json` + `per_seed.json`. The R2-c4 positive controls and every red must fire on every dev seed; a red that
  fires on no seed halts the arc (R2-c3, P8); CHRONO and MOTOR must not fire on clean code.
- Size, PROJECTION: the pool tests ran 2-6 processes in 11-67 s on this box, so about 10-25 s per process; 8 x 117 processes
  is about 3-7 h on one core.
- Seeds: R2's own block 15000-15999 (2.6); dev 15000-15007 are already exposed. Board confirmation goes through the coordinator.

## 5. Conditions written before the dev run is read (cloud reviews of 2026-12-06, pre-data)

Reviews: C and D CONFIRM the instrument at 3bc68282 (blob 34d93fab) for the dev-seed campaign on 15000-15007 (D3 item 1 /
D1 item 6 closed). A CONFIRMS section 2's table, D3 5a MET, and D1-D2.1 / D1.2-D1.4 as consistent and bar-neutral. B pending.

1. (A, ruling) R2-c7's reds (CROSS, O_buf, DUP, REORDER, HELDOUT, MISSING, WIDTH, VOCAB, INSTRUMENT) must fire on EVERY seed,
   as R2-c3 tightens 2.4's reds. This settles D2.1's open row (shape B, pass probability q^8; the any-seed reading is not used).
   A dev seed where one of them does not fire is INVALID for P3, never a mechanism null. The instrument already reads it this
   way (D1.3(b): "a K1g red that fires on no seed halts P3"; per-seed c7_seed).
2. (D) The result line states, per seed, that pre_K2 completed before any CHRONO or MOTOR red is counted; a seed whose pre_K2
   did not complete counts neither red (incomplete, INVALID), never a fire.
3. (C) The run record names the tree 3bc68282 and the instrument blob 34d93fab (sha256 942f7af6...71e1), the base checkout's
   path and its commit e1b3ae3c. Commit ids, checked on origin 2026-12-06: the three post-review instrument changes on the
   landing head are b4c0a3a9 (GRADIENT_CLAIM), c6c71ee6 (G67) and 18bd3066 (GAP7 move), all ancestors of 3bc68282;
   64ce1ac4 is the tip of claude/r2-instr-fix-1029 and is not an ancestor of the landing head (its content is, section 1).
4. (C) Any dev K3 difference is read by its half (`c6_k3_split`: rows 1..R vs R+1..R+6) and attributed before any P2 seed.

## 6. Reviewer B's read of 3bc68282 and the rulings it adds (2026-12-06, pre-data; A agrees on item 1)

B: 5a MET as worded, with the disclosure of section 3 (native module built on the landing head and copied in, crate
byte-equal; run on cloud Linux 4 cores, not the owner's machine). Board (SEEDS.md line 35): R2 (T103) holds 15000-15999;
dev 15000-15007 exposed by design; no counted seed 15010-15067 ever read (test mocks only).

Gaps section 2's table omitted, now listed (each was an integrator ruling owed in D1.3(c)/D2.1; B rules them, stricter where
unsure, per P8):

1. R2-c7's reds fire on EVERY seed (= section 5 item 1).
2. R2-c8's reds (O_bout, SLEEPDIGEST, CTXREAD, BOUTDIGEST, BOUTPROGRESS) join BOTH P1 and P2, as D1.3(c)(b) already reads.
3. Per-part role subsets: every seed may run every role, but a part's verdict reads only its own arms (as `verdict()` already
   does through `PART_BARS` and `check_seeds`).
4. P2's load-bearing arm is `twin_K3`: its failure makes the K3 arms INVALID for that seed (D1.3(d)), never a fire.
5. P3's load-bearing arm is `K1g_POS`, not `O_buf`. O_buf is a red: an O_buf that does not fire reads as a red that did not
   fire (R2-c3 / halt), never INVALID. A K1g_POS that does not move (`c7.control` False in per_seed.json) means the
   construction is wrong and that seed is INVALID for P3. As built, `verdict()` marks a P3 seed INVALID only for incomplete K1g
   arms ("which P3 arm is D4's load-bearing one is OWED"), so for the dev run this reading is applied harness-side from
   per_seed.json; the code change to `verdict()` is owed before any P3 seed (15050-15067), with C+D.
6. The dev campaign also names, as dev-run facts to record (not bars): MINOR-1, which guard (shared reader or
   `_percept_refusal`) refuses each planted percept kind; MINOR-4, the restored grower's `observed`/`live_n` read relative to
   the twin's, not to 0.
7. K3_phase: D1.4 item 7 says K3_phase is refused as not-applicable "until claude/circadian-p4b-1029 lands". It has landed
   (section 1; `Brain._restore_circadian` at engine/brain.py:792, :5539 on 3bc68282). So on this head K3_phase is a real
   cross-check of the brain: the instrument scores it whenever pre_K3's `flushed_step` is set (replay_hydration.py :552-574,
   :2537), and a not-applicable K3_phase on a dev seed is now itself a finding to report (pre_K3 flushed no clock). C+D to
   confirm the instrument reads it that way.

Landing: B and A agree D1-D2.1 / D1.2-D1.4 are bar-neutral and append-only with the D1.4 corrections, and may land frozen with
sections 5 and 6 of this record as their fold, dated before any 15010-15067 seed.

Built 2026-12-06 (after section 6): `verdict()` now marks a P3 seed INVALID when `c7.positive_control` is False (item 5), red
first: `tests/test_r2_instr_fix.py::test_p3_a_still_positive_control_makes_the_seed_invalid_never_a_red` failed on the old
`verdict()` and passes; the two instrument test files (378 non-pool) and `--selfcheck` pass; ruff clean. This moves the
instrument blob past C+D's 34d93fab, so C+D re-confirm the one-hunk diff before the dev run. The dev block's own verdict keeps
the I_K2 rule; for the dev run the K1g_POS reading is still read per seed from per_seed.json.

## 7. Run record pins and the counted-seed read plan (2026-12-06, pre-data)

C and D CONFIRM the e406196d diff and the K3_phase reading. The dev run uses tree e406196d, instrument blob 6f039720, base
e1b3ae3c (D did not verify the base checkout's contents; the instrument's `_check_base` refuses any other head). K3_phase's
meaning depends on the clock fix: the circadian-p4b fix in this tree is 1e63734d ("finding (iii) -- the clock phase rides
_T_STATE as one named sub-record"), with its rounds 2-5 after it, all ancestors of e406196d.

Counted seeds, only after the dev run's reading is recorded with every dev red firing and no INVALID dev seed explained away
(D3 item 6, registered order and blocks, each block read ONCE; nothing here changes them):

1. P1: `R2_CONFIRMATORY_GO=P1`, `--campaign <OUT_P1> --seeds 15010,...,15017 --base-src <e1b3ae3c>/src`. Verdict lines
   R2-c1..c4, R2-c8, FAILWRITE. Reserve 15020-15027 only per the reserve rule (more than 2 INVALID halts, D4).
2. P2: `R2_CONFIRMATORY_GO=P2`, seeds 15030-15037 (reserve 15040-15047). R2-c6 with K3_phase as a real cross-check; any K3
   difference read by its half (c6_k3_split) first.
3. P3: `R2_CONFIRMATORY_GO=P3`, seeds 15050-15057 (reserve 15060-15067), no base arms. R2-c7; a still K1g_POS makes that seed
   INVALID (built at e406196d).
Each block needs its own coordinator route on the owner's machine under the heavy-run lock, from the same tree pins as the
dev run unless a dated amendment says otherwise, and the result record names the part, tree, blob and base.

## 8. After the first cloud dev run: fixes F2 and F1, and the re-run (2026-12-07, reviewers A-D rulings of 09:37Z)

The first cloud dev run (RESULT-DEV-CLOUD-1207.md, tree 4e20d5e9's instrument) stays on record as read: NOT MET, halted on
F1 and F2. Its 8 seeds are spent as dev seeds; nothing below re-reads them.

F2 (real persistence bug, reviewers ruled fix now; first live restart on it rides the next live-restart ask to the owner).
The night persist block flushed growth before prototypes, so a kill between the two left growth rows naming a category the
lake never got. Commit 8bdcdc4a swaps the order to circadian, reservoir, prototypes, growth, coverage, and makes the same
swap in `Brain.close()` (disclosed: the ruling named the night block; close() had the same order and the same hazard).
Reds in tests/test_r2_flush_order.py (child-process kills, seed 15000, 3 planted recruits): (a) kill after prototypes,
before growth, after growth: restore refuses nothing and the prototype set and unit count equal the uninterrupted twin;
(b) kill after both flushes: lake bytes equal; (d) orphan prototype (killed before growth) trips no growth-keyed guard
(fault None, feed refusals 0). red-old-order.log (3 fail on the old order) and green-new-order.log (5 pass) beside this
file under f2-fix/. Red (c) is in the instrument: K1g arm with deterministic planted recruitment (pre_K1gP, twin_K1gP,
res_K1gP; K1G_PLANT = 3; commit e970b854); R2-c7 now also requires res_K1gP percept-equal to twin_K1gP with planted
recruits > 0, no fault, no refusals ("K1g_planted"); a seed with no planted recruitment is never a pass. Its two reds were
written together with the code (disclosed). OWED (record only, not built): journal prototype recruitment as a learner
event, so a lost prototype is visible to replay rather than only to flush order.

F1 (question: does any real path deliver a REORDER or MISSING plant to the reader guard past the checkpoint binding?).
Answer from code: YES for both, so the off arms were re-constructed there and no amendment or P3 disposition is needed.
- MISSING: the off arm was refused by the checkpoint's canonical prefix digest only because the instrument's neuter padded
  a `target` into kinds whose slot has none (sleep, percept), changing a covered event. `_has_target` limits the pad to
  kinds whose KIND_SPECS slot carries a target; the missing-field plant then reaches the reader.
- REORDER: the plant sat below the saved cursor, so hydrate routed it cache-only and the final-cursor check refused it
  before the reader guard. A real reorder can only land in the uncovered tail after the canonical prefix, so the plant now
  goes there: learner lakes use an unused id at seq+1 with a tail percept at seq+2; K1g lakes (no teach events) write a
  later percept and then the planted one with a broken pseq chain. `_percept_red` now returns the rows (plant last).
Commit 606261db (instrument blob cc473d0a). Checked on seeds 15000 and 15001 before the re-run: REORDER and MISSING
guard_on_ok, guard_on_refused, guard_off_flagged all true for learner and K1g; res_K1g and res_K1gP equal their twins.
Instrument, F2 and earlier R2 test files: all pass at 606261db (cloud).

Re-run: all 8 dev seeds 15000-15007, same crash-safe driver and conditions as section 5, tree 606261db, blob cc473d0a,
base e1b3ae3c, platform key cloud, OUT dev-1207-cloud-2/. This is a second dev reading, labelled "dev, cloud platform,
re-run after F1/F2". Pins for the counted blocks in section 7 move to this tree by this dated line (the section 7 rule
"same tree pins as the dev run unless a dated amendment says otherwise"); counted seeds still wait on the reviewers and Q2.

## 9. Reviewer A+B rulings on the re-run (2026-12-07, 11:30Z): record fixes and the counted-seed order

Kill points between the flushes in the new order (circadian, reservoir, prototypes, growth, coverage) and the red that
covers each:
- after `_flush_prototypes` returns, before `_flush_growth` starts ("after_prototypes"): red (a).
- inside the growth flush before its rows land ("before_growth"; the lake holds prototypes with no growth naming them):
  red (a) and red (d) (orphan prototype trips no growth-keyed guard).
- after `_flush_growth` returns, before coverage ("after_growth"): red (a) and red (b) (lake bytes equal the twin).
- the instrument's real-session kill at the end of `_flush_growth` (K1g `kill_growth`) with recruitment actually in the
  killed session: K1gP arm (red (c)), on every dev seed of the re-run.
A kill before `_flush_prototypes` loses both the night's prototypes and its growth together (the order guarantees no
growth row without its prototypes); that point was already covered by the K1g arms' clean-session-1 restore.

Resume byte check: in the re-run every reclaim killed jobs before any row was written, so no launch started with rows and
the built-in pre-read check had nothing to check; the after-read check (15000 base, byte identical) was therefore moot as a
guard on this reading and is kept only as a driver self-test. Counted blocks run it BEFORE the read (below).

OWED before the first live restart on this build: journal prototype recruitment as a learner event, so a lost prototype
is visible to replay, not only prevented by flush order. Owner: this R2/T103 thread (PR 55 branch); design note by
2026-12-09, build with reds before the live-restart ask; the live-restart ask names it.

Counted-seed order (A and B combined, stricter form):
1. Seed 15000 on the owner's machine, tree a92ccd42, base e1b3ae3c, platform key of that machine, before ANY counted
   seed. It must pass every criterion; its row is byte-diffed against the cloud 15000 row (exact bytes not required, BLAS);
   any criterion that flips between machine and cloud stops the counted blocks.
2. Then P1/P2/P3 (15010-15067, section 7 order and reserves) may run in the cloud on a92ccd42, keyed platform=cloud:
   partial seed reruns whole, completed seed never rerun, nothing read until all seeds finish, resume byte check before
   the read, every rerun listed.
3. Counted runs on the owner's machine, and any statement about the live brain, need a full machine dev run first
   (queues behind the heavy-run lock; does not hold the cloud result).

Wording ruling (A+B, 2026-12-07 11:47Z, after the seed 15000 byte-diff, machine-15000-diff/BYTE-DIFF-1207.md):
- R2-c7 reads "equality on the same platform" wherever this record or its results say R2-c7 or exact equality. Cloud K1g
  bytes are cloud evidence; the owner's machine has its own bytes, each exact within its platform.
- A live-restart claim leans either on blocks run on the owner's machine, or on "15000 check: criteria
  platform-invariant on 1 seed", stated as exactly that.
- Counted blocks run on the pinned tree a92ccd42 unchanged; the driver's --read label is hard-coded ("dev, cloud
  platform") and each row's platform key is the authority; each block's record names its platform. The label fix lands
  after P3 or with the next pinned driver.
- Owed (B), routed by the coordinator to the shared-pool growth thread: the grower refit diverges discretely across
  platforms, so a lake replayed on another machine diverges after its first refit; find the first differing value inside
  the refit, then pin that kernel or state replay as same-platform only. Until then every replay or restore claim here
  says "same platform".
- P1 launch disclosure: a first P1 launch at 11:47Z ran about one minute from a working checkout (python -I ignored
  PYTHONPATH; same instrument blob, but brain.py held uncommitted edits; stamp ff89c35d) and was voided before any row;
  its logs are kept out of the read. P1 relaunched 11:49Z from a clean a92ccd42 worktree (python -P).

- DATED 2026-12-07 ~23:15Z (PR 59 trace, A+B): the owed row (B) above is retitled "R2 seed 15000 cross-platform
  divergence: refit not implicated (trace f3bedaee); sources = libm exp + perception tier". R2 rows now record the
  perception tier and asset shas; comparisons refuse unequal or unnamed ones (BYTE-DIFF-1207.md dated correction).

## DATED 2026-12-11 ~14:20Z: pointer from the one-grower restart-state work (PR 23 4d519afa9)

Source: PR 23, specs/022-unified-brain-arc/evidence/grower-restart-state-DESIGN-1211.md, sections 5, 8.1 and 12.
- T103's cloud MET sign at a92ccd42 stands for THAT tree only. That tree has no one-grower T5, so the grower restart bug
  found on PR 23 did not exist there.
- RS4 is green at PR 23 e686a8020: cloud platform, dev seed 15000, flag off, run with this record's driver and
  instrument blob 7b8f5def. A+B signed it as a dev cloud reading (not counted).
- Carrying the T103 sign to the landing branch or to live still needs the same RS4 run on the machine tier (win32) at
  the landing head. RS4 with the full_history flag on runs after PR 69.
- Reviewer B: blob 7b8f5def predates A12.6 (it has K1g_POS, half-rotation, and no K1g_PERM arm). Any counted R2 run at
  a PR 23 pin must use the A12.6 instrument. The machine counted run in MACHINE-COUNTED-RUN-SPEC-1208.md is pinned to
  a92ccd42 (tree a2d0791e), not to a PR 23 pin, so it keeps 7b8f5def, and its claim covers that tree only.
  Correction dated 2026-12-11 ~14:30Z: that run already ran on Dec 8; its seeds 15010-15067 are SPENT (machine
  SEEDS.md line 126; P1 PASS, P2 RED c3, P3 NOT MET). See the spec's dated correction.
- R2-c7 definition (design sec 8.1): "R2-c7's twin is the uninterrupted run with a session boundary at the kill point:
  a restart starts a new session, and no transition pair is formed across it."
