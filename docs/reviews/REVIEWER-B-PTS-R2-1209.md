# Reviewer B: PTS policy amendment r2 (selection replaces the full battery before main), 2026-12-09 ~23:10Z
Read in full: /mnt/project-files/POLICIES-AMENDMENT-DRAFT.md (r2) and FINDINGS-20261209T225921-e60b.md (pass P4).
Not read: the runner, always_run.py, the P2 per-test times. Luan's ruling ("Test selection replace it there too") is taken as settled; this review is about the conditions and timing only.

Verdict: CONFIRM WITH CHANGES for the text. On timing, B recommends building and shadowing now, and switching the main gate after the pool-stage parallel cut.

## Findings, ranked
HIGH 1. Condition 1 is not met by P4 as run. P4 ran traced (--testmon with collection on), and it produced one extra failure (test_main_is_fast). The rule gates main with --testmon-nocollect. The first instance must be re-run in that exact form: database from 85e15f180, selected failures equal to the full run's failures at 65b9de7ab, the wall time measured, and the run recorded in the evidence file. "Should not recur" is a prediction, not the count the landing order requires.
HIGH 2. The always-run rule misses tests that read source as text. This repo has many static reds that do this: AST site registries, REACH_PATH_PIN function hashes, dormancy gates, and source-text pins. testmon tracks executed lines, not files opened or getsource'd, so it will not select those tests when the source they read changes. Replace "listed a source-tree root" with this: during the full battery, record per test (with sys.addaudithook "open" events plus inspect/linecache reads) every repo file opened other than by import. Any test that opens a tracked file is always-run. Add a red: edit one line inside a pinned function that the pin test never executes, and that test must be selected.
HIGH 3. Make the full-run trigger an allowlist. A selected run is allowed only when every changed path is a .py file under src/ or tests/ (other than conftest.py and the brainstem files), or a path the existing docs-only rule covers. Every other path forces the full battery. The current denylist (npz, json pins, models/) misses yaml, csv, txt and toml fixtures, and any new asset kind. Red: a changed .txt fixture that a test reads forces the full battery.
MEDIUM 4. The certification record. A selected battery's closing record must say "SELECTED" and give the database sha and parent commit, the always_run.txt sha, and the selected and deselected counts. The next full battery then appends the miss check to that record. Otherwise the opening check and later audits cannot tell a selected gate from a full one.
MEDIUM 5. Coverage floor. If a periodic full battery finds the floor broken, main landings are refused until it is restored, and the main heads landed since the last full battery are named. Today the draft says only where the floor is checked.
MEDIUM 6. Reds owed for testmon behaviour this rule relies on:
- a test that is new since the database was built is selected;
- a test that failed in the database's run is re-selected;
- a deleted or renamed module selects its dependents;
- a database built on another platform or Python is refused.
LOW 7. A MISS found by a later full battery may come from a later landing. Keep the conservative rule (suspend first) and attribute afterwards by re-running the deselected test at the selected landing's tree.

## Q1: the always-run definition
Mostly right: child Python processes, non-Python binaries, brainstem, boot, journal and lake persistence, and pins for test_r1_port and test_so101_arm. Change it per HIGH 2 (file reads, not just a listed root). A git spawn that reads working-tree content (diff, show HEAD:, ls-files) counts as a file read. A spawn that only reads a fixed old sha does not. A test added since the last full battery that spawns children is run anyway (testmon selects unknown tests). Its later changes are blind only until the next full battery, which N bounds. Acceptable; state it.

## Q2: N = 5
Acceptable as an upper bound, with two additions:
(a) a time bound as well as the count: at least one full battery per 7 days while any selected landing is unchecked;
(b) free recall evidence on every full battery. Before each full battery runs, compute the would-have-selected list from the current database (selection only, no run, close to zero cost). Record whether every failure of the full run was in that list. This turns each full battery into a recall data point. It is the only way past the n=1 evidence (FINDINGS: 4 events bound recall only above ~47%; one event bounds almost nothing). If any would-have-missed event appears, that counts as a MISS under condition 5.
Replaying the three other historical RED batteries is optional, because each needs a collecting baseline at its parent (~121 min).

## Q3: adopt now or wait
B = build the runner and shadow now; switch the main gate after the pool-stage parallel cut.
Reason (from the draft's own numbers): on a main-sized compose the selected battery is ~67 vs 72 min. The collecting full battery costs 121 min. If the periodic full battery sits on the landing path, 5 landings cost 4x67 + 121 = 389 min against 5x72 = 360 min: slower, not faster. It saves time only if the collecting full battery runs off the landing path (idle queue), and even then about 5 min per landing. The pool stage (45 min, all always-run) is the lever, and the parallel cut speeds up full and selected batteries alike.
If Luan wants the switch now anyway, it is acceptable on two conditions: HIGH 1-3 are closed, and the collecting full battery runs only in idle time, never as a landing's gate. Tell Luan plainly that the saving at adoption is about 7% on large composes.
