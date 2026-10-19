# Lane battery-cache-1017 -- run_selfchecks --carry: measured, narrowed, re-measured

Branch `claude/battery-cache-1017` (worktree `D:\AI-project\lanes\battery-cache-1017`), base 06744945, one code commit c52c7ca9.
Owner order: cut the selfchecks battery time further (the "~20 min from cache invalidation" row). Envelope v3 (51f65d18) was already built; nothing had been re-measured since.

## 1. Baseline, measured (before any change)

Method: `run_selfchecks.py --carry` on the worktree, lane-private store (`USERPROFILE` redirected to `C:\Users\vinhl\AppData\Local\Temp\bc1017\home`, so the owner's `~/.snn_data_lake` store is never written), one `resource:timing` claim per run, logs under `C:\Users\vinhl\AppData\Local\Temp\bc1017\logs\`. The store was COLD for the worktree (0/400 keys matched the owner's store), so a full warm run came first. Invalidated-verdict counts and projected minutes also come from a DRY measurement through the cache's own `file_text_overrides` seam (no tree edit, no battery): `scratchpad/state_dry.py`, JSONs under `...\bc1017\states\`.

| state | edit replayed | real wall | invalidated / 400 | carried | recorded live min re-run |
|---|---|---|---|---|---|
| warm (cold store) | none | 37.5 min | 400 (all live) | 0 | -- |
| S1 no edits | none | 34.5 s | 1 (the pre-existing FAIL, see sec. 6) | 399 | 0 |
| S2 task diff (fcdfa7f6: dormancy_gate.py + root `__init__` REGIONS row + runner tier row) | 3 files to their pre-commit bytes | dry | 206 | 194 | 32.2 |
| S3 src leaf edit (`reasoning/free_energy_control.py`, nobody imports it, 0.1 s) | one appended comment | 29.5 min, repeat 22.3 min | 199 (197 scanner + 1 data + 1 closure) | 201 | 32.0 |
| S4 tests-only edit (`tests/test_g8_move_gate.py`) -- 83 of the last 200 commits touch no src | one appended comment | dry | 197 | 203 | 32.0 |

Every real run reports 399/400 with the same FAIL (`gates.envelope_hash_gate`, sec. 6); the summary line of each log is the source of the carried / live counts.

## 2. Fan-out ranking (which inputs invalidate the most verdicts)

Per input, the registered modules whose key carries it (store minutes beside):

| rank | input | modules | min |
|---|---|---|---|
| 1 | tree: the whole tracked surface (every scanner) | 197 | 32.0 |
| 2 | closure: src/snn_data_lake/infra/_mathutils.py | 158 | 25.9 |
| 3 | closure: substrate/binlog.py | 155 | 23.6 |
| 4 | closure: substrate/lake_segments.py | 154 | 23.6 |
| 5 | closure: substrate/lake_bridge.py, lake_engine.py, home.py, lake_migrate.py, sleep/lake_consolidation.py (each) | 153 | 23.6 |
| 6 | data: tools/lake_append_baseline.json | 153 | 23.6 |
| 7 | env: $PYTEST_CURRENT_TEST | 153 | 23.6 |
| 8 | roster: root `__init__` REGIONS/TIER tables | 151 | 24.8 |
| 9 | closure: growth/lif_neuron.py | 129 | 21.9 |
| 10 | closure: brain_atlas.py | 122 | 19.7 |
| (11) | data: run_selfchecks.py (readers) | 115 | 23.9 |

Class totals (S0): scanner 197 mods / 32.0 min; closure-only 183 / 8.9 min; data 16 / 0.8; root-import 4 / 0.1. Global envelope files (POLICIES.md, SECURITY.md, brainstem/, region `__init__`s, runner/root logic) fan out to all 400 by design and were not touched.

Why the scanner class is 197: `substrate/home.py::_arm_selfcheck_guard_census` walks the package (153 modules import home), `brain_atlas._region_files` lists region dirs (122), and `engine/brain` reaches 12 direct scanners (83 modules, 18.6 min). Closure rows (ranks 2-10) are legitimate: an edit to a hub module must re-run everything that can import it.

## 3. What was narrowed -- commit 1: listing bounds (envelope v3.1)

c52c7ca9 `gates/selfcheck_cache.py`: a scanner's key now carries the hash of the part of the tree its listings can REACH, derived per scope from `__file__` (dirname / parents[k] / join with constants / '..' / IfExp / rooted returns / object state / defaults / call sites across files), WHOLE when any rule cannot bound the root. Census on this tree: 150 graph scanners stay WHOLE, 51 bound to `src/snn_data_lake/**`, 19 to `src/**`, 4 to {repo root one level, integrations/**, src/snn_data_lake/**}, 1 to `src/snn_data_lake/reasoning/**`, 1 to `data/lang/blimp/*`.

Soundness, shown firing (the module's own self-check, `python -m snn_data_lake.gates.selfcheck_cache`, OK in 88 s on the lane checkout): 19 synthetic pins for every derivation rule (incl. the WHOLE fallbacks: variable/starred join, climbing loop, parameter `pkg.__file__`); red (i) a specs/ change flips a whole-surface scanner; red (i') a tracked file INSIDE a bounded scanner's surface flips it; `.gitignore` flips the non-recursive repo-root lister; key-invariance: a specs/ change leaves the bounded scanner and the plain probe UNCHANGED. Every v3 red still fires. Blind spot 7 (a caller's non-`__file__`-rooted argument contributes nothing) added to the docstring and banner. ruff check/format clean; `tests/test_g8_move_gate.py -k "selfcheck_cache or constructed_reds"` 2 passed.

## 4. Re-measured after commit 1

The key of every scanner row changes once (`tree:` -> `tree[<surface>]:`), so the first run after the commit re-ran the 197 scanner modules one time (R_warm2, 26.5 min, 202 carried); that is a one-off migration cost, not a per-commit cost.

| state | invalidated before -> after | recorded min before -> after | real wall before -> after |
|---|---|---|---|
| S1 no edits | 1 -> 1 | 0 -> 0 | 34.5 s -> 40.1 s (399 carried both) |
| S2 task diff | 206 -> 205 | 32.2 -> 32.2 | dry only |
| S3 src leaf edit | 199 -> 198 (dry 198 -> 197) | 32.0 -> 32.0 | 29.5 / 22.3 min -> not re-run (yield order, sec. 7) |
| S4 tests-only edit | 197 -> 136 (135 scanner + 1 data) | 32.0 -> 23.6 (log: live time not re-spent 8.9 -> 15.0) | before = the S3 runs (same 197 scanners) 29.5 / 22.3 min -> 21.8 min real (R4, 264 carried) |

Minutes saved: 6.1 min of recorded live time per non-src commit by the store's own accounting (15.0 - 8.9 not re-spent; dry projection 8.4), 0.5-7.7 min of wall against the two before-class runs (wall noise between identical runs is 7 min, so the recorded figure is the one to trust); 83 of the last 200 commits are non-src; 0 on src-touching commits -- every scanner's bound legitimately contains `src/snn_data_lake`, so a src edit re-runs them all. That is the static-closure floor, not a cache defect.

## 5. What was measured and NOT built (P8)

- Roster relevance for root importers (151 mods on a REGIONS row): in S2 only 47 modules flip for the roster without also flipping by closure, 1.1 min. Not worth a mechanism.
- Runner-file readers (115 mods): `engine/brain.py` L3747 really runs `run_selfchecks.py` as a subprocess -- a true reader, not a prose mention.
- `_mathutils.py` and the lake hubs: closure rows, correct by construction.
- Forbidden by the owner and not proposed: parallel selfcheck subprocesses, parallel batteries, `--carry` in certification batteries.

## 6. The remaining floor and the next levers (report-only; src changes to reviewed gates)

134 registered modules (23.6 min) keep the WHOLE surface because of three listing forms the derivation cannot bound and every brain-level module reaches at least one of them:
1. `brain_atlas.py` L66 `os.path.join(_PKG_DIR, *module_path(m).split(".")[1:-1])` -- a starred join; walking `_PKG_DIR` once and filtering by directory gives the same set and a derivable `src/snn_data_lake/**` bound.
2. `infra/self_mod_harness.py` L273 `os.path.join(self._repo, *base.split("/"))` with `_repo_root()` an anchored climb loop.
3. `reasoning/arc_bench.py` L41 `os.path.join(root or DATA, split)` (a parameter component; a "parameter that only ever receives string literals" rule would bound it without a code change).
With all three bounded, a tests/specs/docs-only commit would carry ~399 of 400 (only `gates.selfcheck_cache` itself walks specs/). Src-touching commits stay at the 32-min floor under any static key; the only lever past it is a runtime read-trace key (record which files each check actually opened), a method change for the owner.

Also found: every fresh worktree checks out CRLF while main's brainstem files are LF, so `gates.envelope_hash_gate` FAILs in worktree batteries (serial_arm.py sha mismatch) -- pre-existing, not from this lane; the CARRY-RUN FAIL protocol message fired as designed and the failing module re-ran live in every run (the "1 run live" of S1).

## 7. Process notes
- Lead order 07:00 (board #3978): yield `resource:timing` to B1. The driver loop was stopped after R4; the planned R4r (revert) and R3b (leaf edit, post-commit real run) were NOT run. Their dry equivalents are in the table; a real R3b can run once r02-lead posts the B1 battery finished.
- Dev happened in a detached worktree `D:\AI-project\lanes\battery-cache-1017-dev` so the lane tree stayed byte-stable for the baseline runs; removed at the end.
- Claims: `resource:timing` per run (released after every run); `src/snn_data_lake/gates/selfcheck_cache.py` SHARED with lane r02b-cache -- f-cache has since committed its own change to the same file on claude/sndl-f-cache-1018 (board #3959, c81975fb: native/ rows), so the integrator folds two independent edits of this module; `REPORT.md`.
- Task-observer: observation #2458 (hub-route gate cannot see a same-turn route; graphify dup-hook on docstring prose). Memory saved to claude-mem (#18710); the lane cannot write memory files under .claude.

## 8. Resume after B1 (lead request #4028): R3b measured, branch rebased onto d501c7aa

- R3b (src leaf edit, after c52c7ca9, real run under claim #4029 with `timeout 7000` < the 2 h lease, released #4055): 22.8 min wall (21:19:45-21:42:33), 201 live (196 scanner, 3 data, 1 closure, 1 root-import) / 199 carried, live time not re-spent 8.9 min (R3 before: 8.9). Two FAILs: `gates.envelope_hash_gate` (the CRLF worktree issue, sec. 6) and `gates.policy_manifest`, which refuses a DIRTY tree -- the probe edit itself; both re-ran live by the carried-run FAIL rule and are counted in the 201. Before (same edit, same tree, before the commit): 29.5 / 22.3 min, 199 live. A src edit re-runs every scanner before and after -- the static-closure floor the table in sec. 4 predicted.
- Rebase: `claude/battery-cache-1017` was rebuilt on d501c7aa (B1 closing record). B1 carries two other edits of `gates/selfcheck_cache.py` (ec107974, c81975fb: `native:` / `ext:` rows for `_native` readers, red (m)) and retires 41 reasoning modules. The cherry-pick of c52c7ca9 conflicted in 10 hunks, every one the same shape (both commits add a row class next to the same anchor); all resolved keep-both: `_facts` returns `scans`, `scan_sites` AND `native`; `closure_key` emits the per-surface `tree[...]` rows AND the `native:`/`ext:` rows; `describe()` carries both; `record()` resets both memos; `_UNPARSEABLE` fails closed on both; the banner lists both blind-spot sets. No logic of either side was changed.
- Verification on the rebased tree (d501c7aa + ef3fc2c0): module self-check OK (393 graph modules; 199 tree scanners: 137 on ./**, 45 on src/snn_data_lake/**, 10 on src/**, 5 on {./*, integrations/**, src/snn_data_lake/**}, 1 each on src/snn_data_lake/reasoning/** and data/lang/blimp/*; reds fired: the 19 listing-bound pins, specs/ change -> whole-surface scanner flipped, brain_atlas.py -> bounded scanner flipped, .gitignore -> root lister flipped, Rust surface -> _native reader flipped; invariance held for a specs/ change against a bounded scanner and for a Rust change against a plain module) (every v3 red, red (m) and the v3.1 pins + reds (i)/(i') in one run); ruff check/format clean; `tests/test_g8_move_gate.py -k "selfcheck_cache or constructed_reds"` 2 passed (--no-cov).
- The lane-private store (`...\bc1017\home\.snn_data_lake\selfcheck_cache.json`) was recorded on 06744945 + c52c7ca9; on d501c7aa it is cold for most modules (closures changed by B1), so the before/after numbers above are all from the 06744945 lineage. Re-measuring on d501c7aa needs a warm run (~37 min) first; not done -- B2 is queued on `resource:timing`.
