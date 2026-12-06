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
