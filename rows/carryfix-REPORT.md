# carryfix REPORT -- selfcheck_cache v3: unflagged tree-walkers carry stale PASS

Lane `carryfix`, worktree `/mnt/d/AI-project/lanes/sndl-carryfix-1020`, branch `claude/sndl-carryfix-1020`,
base 682c54fe (B3 head). Thread CARRYFIX. Owned: `src/snn_data_lake/gates/selfcheck_cache.py`,
`tests/test_selfcheck_cache_unflagged_scanners.py`, this file.

## 1. Pre-registration (written BEFORE the fix, on 682c54fe's selfcheck_cache.py; unchanged since)

Defect (r02-lead, Opus B3 review M1): `_facts()` flags a tree scanner only when a listing call's
argument names derive from `__file__` INSIDE THAT FILE. A root that enters as a function parameter
(`replication_guard._class_sites(pkg_dir)` -> `os.walk(pkg_dir)`, `native_ratchet.line_counts(src)` ->
`src.rglob`, `rust_facts.rust_files(root, sub)` -> `git ls-files` + `.rglob`) is not seen, so the
module's key carries NO `tree:` row and a change to any file it walks carries its stale PASS.
Blind spot 6 claims this costs "0 module-class changes"; the measured flips below say otherwise.

Fix (fail-closed): a listing call (`_SCAN_CALLS`) is a tree scan UNLESS every root name it takes is
provably one of the deliberately-excluded roots (bound from `home()` or an environment-variable read --
the home / dataset-dir exclusion blind spot 6 already states). A call whose string arguments contain
`ls-files` is a scan too. A closure containing `gates.rust_facts` additionally carries the `native:`
row and an `rsfacts:` row (sha256 over tools/rsfacts/**). Every existing v3 rule and synthetic pin stays.

All runs: `SelfcheckCache(store_path=<.lane-tmp or pytest tmp_path>)`, `env={"NORD_GPU": "1"}`,
overrides keyed by the ABSOLUTE path. Never the real store.

| id | construction | expected on 682c54fe (old) | expected after fix |
|----|--------------|----------------------------|--------------------|
| R1 | `file_hash_overrides={abs(src/snn_data_lake/reasoning/impact_analysis.py): "0"*64}` vs base; `closure_key("gates.replication_guard")` | UNCHANGED (red fires = test FAILS) | FLIPS |
| R2 | same override; `closure_key("gates.native_ratchet")` | UNCHANGED (test FAILS) | FLIPS |
| R3 | `file_hash_overrides={abs(native/sndl-core/src/lib.rs): "0"*64}`; `closure_key("gates.rust_facts")` AND `closure_key("gates.native_dormancy")` | rust_facts UNCHANGED (test FAILS); native_dormancy FLIPS already | both FLIP |
| C1 | the impact_analysis override vs base on a PLAIN module (no scans/roster/data/envs/native, multi-file closure; `engine.signal_ring` if plain) | UNCHANGED | UNCHANGED |
| C2 | `_facts("import os\nfrom snn_data_lake.substrate.home import home\nnames = os.listdir(home())\n", 1, null_re)["scans"]` | False | False |
| C2' | derivation pins: parameter-rooted `os.listdir(d)` -> True; `glob.glob("*.py")` (cwd) -> True; `subprocess.run(["git","ls-files"])` -> True; `ast.walk` -> False; attr/return-rooted `__file__` -> True (existing pins) | parameter / cwd / ls-files pins FAIL on old | all pass |
| C3 | `python -m snn_data_lake.gates.selfcheck_cache` rc | 0 (old reds) | 0 with every old red + a new red (n) wiring R1-R3 + C1 |
| C4 | census: scanners count among graph modules, old vs new (`describe(m)["scans"]`) | 227 scanners / 466 modules at r02b landing (memory) | reported below; a JUMP is the expected honest cost |

FINAL VERIFY (after fix): the self-check; `pytest tests/test_selfcheck_cache_unflagged_scanners.py` and
`pytest tests/test_g8_move_gate.py -k "selfcheck_cache or constructed_reds"` with rc captured;
`ruff check .`; `ruff format --check .`.

## 2. Result (every number from a logged run in `.lane-tmp/`; `-r8` logs are the final bytes (`-r7` = the same logic before the comment-only edits of the docs pass))

Environment: `snn_data_lake.__file__` = `D:\AI-project\lanes\sndl-carryfix-1020\src\snn_data_lake\__init__.py`,
Python 3.14.6 free-threading; `_native.cp314t-win_amd64.pyd` sha256 `f2108fbf...27f8b` (copied from the int3
worktree `b3-int-1020`, byte-identical). NORD_HOME=`.lane-tmp/home`, OMP_NUM_THREADS=4, every cache on a tmp store.

### Reds and controls (pre-registered in section 1)
| id | on 682c54fe (old module, `.lane-tmp/red-old.log`) | after the fix (`.lane-tmp/green-final.log`) |
|----|---|---|
| R1 replication_guard | **FAILED** (key unchanged) | pass (flips) |
| R2 native_ratchet | **FAILED** (key unchanged) | pass (flips) |
| R3 rust_facts | **FAILED** (key unchanged); native_dormancy already flipped (passed both sides) | pass (both flip) |
| rust_facts reader rows | **FAILED** (`describe["native"]` False) | pass; under the `rsfacts_root=` seam a `fixture.rs` override flips native_ratchet, a `target/built.bin` override does NOT, plain probe unchanged |
| C1 plain module | pass (unchanged) | pass (unchanged) under impact_analysis AND lib.rs overrides |
| C2 home()/env-dir/ast.walk not a scan | pass | pass |
| C2' new pins (parameter root, parameter rglob, cwd glob, ls-files) | **FAILED** x4 | pass |
| old pins (attr `__file__`, return-rooted) | pass | pass |

Old module: 8 FAILED / 7 passed, `pytest rc=1` (first draft of the test file: the same four reds and four pins).
Final test file: 139 passed, `pytest rc=0` = 133 `_SYNTHETIC` pins (126 scan + 6 native + 1 env-name, parametrized
from the one source table) + 6 real-tree tests. The real-tree reds take their subjects from the module's own
`_WALKERS` / `_RUST_FACTS_READER` / `_IMPACT_FILE` / `_LIB_RS_FILE` constants and skip without git, exactly as red (n)
reports UNCONSTRUCTIBLE then (without git every scanner key is a nonce and the flip would be vacuous). Red (n) uses
the same constructions, so its reachability is the R1-R3 rows above (the old module has no red (n) to run).

### What changed (`src/snn_data_lake/gates/selfcheck_cache.py`)
- `_facts()`: the `rooted`-at-`__file__` fixpoint is replaced by a structural, fail-closed classifier. Each listing
  root classifies EXCLUDED / TREE / no-root. EXCLUDED: `substrate.home()` resolved through its import (bare `home`
  from `substrate.home`, `home.home()` / `hm.home()` from `substrate`; not when `home` is rebound or redefined in
  the file), an `os.environ` / `os.getenv` read whose holder resolves to the `os` module (`cfg.environ[...]` is any
  object) and whose explicit defaults are not TREE, a name EVERY bind of which (assign, loop target, with-item,
  walrus, every return/yield of a function plus None when its body can fall off the end) is EXCLUDED -- never a
  parameter, an imported / except-as / match-capture / class name, a container mutated in place (`.append`,
  `x[i] = `, `self.x = `), nor any name in a file with a star import -- a pure path wrapper from os.path / pathlib /
  builtins (`join`, `Path`, `str`, `sorted`, ...; `dirname` / `basename` are not: a climb, a relativisation) of
  EXCLUDED parts, or a `_ROOT_KEEPING_METHODS` call (`resolve`, `joinpath`, ...) on one. TREE: a parameter,
  `__file__`, an imported value, ANY attribute / subscript / other method of a value (`.parent`, `.name`, `[0]`,
  `[:-1]`, `.relative_to`), an unknown call, a string constant standing as a root of its own (an env default, a list /
  tuple / set element, an `or` / if-else branch: relative, so cwd), an absolute or `..` constant under `os.path.join`
  or pathlib's `/` (a `+` or f-string suffix stays under the root). A listing is a scan unless at least one root is
  EXCLUDED and none is TREE; no root = cwd. Listing calls (`_SCAN_CALLS`: os.walk / fwalk / listdir / scandir / glob /
  iglob / rglob / iterdir, pkgutil.iter_modules / walk_packages) resolve through import aliases (`import os as o`,
  `from os import walk as w`; a name imported two ways is unknown and exempts nothing); only `ast.walk` (any
  spelling) is not a listing; a bare call to a non-method function DEFINED in the file is not a listing
  (`sleep_pruner_census`'s nested `walk`), a method named `glob` / `walk` never cancels an imported lister, a method
  `.walk()` on an unknown receiver is a listing (pathlib's). A lister referenced as a VALUE (`ls = os.listdir`,
  `map(os.listdir, ...)`) is a scan. A non-docstring string naming a git tree read (`_GIT_TREE_READS`: `ls-files`,
  `ls-tree`, `--porcelain`) is a scan (covers `subprocess.run` and wrappers such as
  `docs_only_battery._git("ls-files", ...)`). `_names()` deleted (no other user). All four landing pins hold.
- `closure_key()`: a closure containing `gates.rust_facts` is keyed as a `_native` reader (`native:` + `ext:` rows;
  the pre-registered separate `rsfacts:` row is FOLDED INTO `native:`). `_native_hash()` walks native/ and
  tools/rsfacts/ with ONE rule (target/ skipped, non-Rust files only when git lists them); `_git_files()` is the one
  git-listing helper, also used by `_tree_hash()`; the crate paths come from `rust_facts.NATIVE_DIR` / `RSFACTS` and
  `_RUST_FACTS` from the imported module's name. Seam `rsfacts_root=` defaults to `<dirname(native_root)>/tools/rsfacts`,
  so a fixture `native_root` (red (m), `tests/test_r02b_cache_rust.py`) is hermetic without touching those callers; the
  native status label counts native/ `.rs` files only. tools/rsfacts holds `Cargo.toml`, `Cargo.lock`, `src/main.rs`
  and a gitignored 44 MB `target/`; target/ is skipped and pinned (red (m) `rsfacts target/ held`).
- `plain_probe(cache)`: the module census + key-invariance control subject, one definition for the self-check and the
  test (`tests/test_r02b_cache_rust.py` keeps its own copy -- not owned by this lane; integrator may switch it).
- `_SYNTHETIC`: 133 pins (126 scan: the 4 landing pins + 122 from the three polish rounds, each a probe-confirmed
  fail-open shape or a mutation survivor, plus the exclusions that must survive; 6 native; 1 env-name).
- `_self_check()`: red (n) pins the three measured walkers as scanners, flips replication_guard + native_ratchet on
  the impact_analysis.py override and rust_facts + native_dormancy on the lib.rs override, holds the plain probe under
  both, and like red (i) reports UNCONSTRUCTIBLE without git or lib.rs; red (m) gains the tools/rsfacts source flip
  and the target/ no-flip control.
- Docstrings: TREE SCANNERS bullet, blind spot 6 (current invariant), constructor seam comment, `_native_hash`;
  `banner_blind_spots()` names the residual holes (CONTENTS of a home()/env-dir listing; a tree listed by a
  subprocess other than the `_GIT_TREE_READS` forms of git -- find, rg, git grep).

### C3 self-check: `python -m snn_data_lake.gates.selfcheck_cache` -> rc=0, 55.5 s (`.lane-tmp/selfcheck-r8.log`)
Every landing red fired (126 derivation pins; dependency; poison; NORD_*; FAIL; brainstem; REGIONS row ->
atlas_node_gate, brain_bundle; root logic; runner _ENV; README.md -> atlas_node_gate; $SNN_OUTCOME_TOKEN ->
arm_bridge; specs\BACKLOG_RANKED.md -> dormancy_gate; git-less nonce; p4c_ungoverned_baseline.json global; Rust
surface incl. tools/rsfacts -> affect_core, rsfacts target/ held) plus (n). Key-invariance held under 8 mutations
incl. the two new ones; plain probe `faculties.affect_core`; real tree native/ PRESENT (12 .rs files).

### C4 census (`.lane-tmp/census_py`, old copy vs new, same tree, same process; `.lane-tmp/census-r7.log`)
394 graph modules on this tree (section 1's "227 / 466" baseline was a memory figure from the r02b landing on a
different tree, not a measurement here). Tree scanners 200 -> 206 (+6, -0); plain 176 -> 173; DIRECT listers
21 -> 41. Newly direct (20): gates.{docs_only_battery, gradient_claim_gate, native_dormancy, native_ratchet,
policy_manifest, replication_guard, rust_facts}, engine.learn_daemon, faculties.recursive_tom,
instruments.{g5_part_d_cells, memory_diagnostic, report_order_probe, sleep_plasticity_ab, taught_campaign},
plasticity.espp_rule, readout.interaction_learning, reasoning.{godel_machine, impact_analysis},
substrate.{lake_bridge, lake_segments} (14 were already scanners by closure). Honest cost, named:
`substrate.lake_bridge` / `lake_segments` list the lake segment dir (`seg_dir.glob`, `self.dir.glob` -- under
NORD_HOME, not the tree); `engine.learn_daemon` globs `os.environ.get("SNDL_CHAT_TRANSCRIPT", _DEFAULT)` whose
default is under `~` (an env default is TREE unless provably excluded); `recursive_tom`, `memory_diagnostic`,
`report_order_probe`, `interaction_learning` shell `git status --porcelain` (artifact dirty stamps);
`instruments.g5_part_d_cells` calls a custom `drive.walk(ep)`; `plasticity.espp_rule` only MENTIONS `git ls-files`
in an error string. Not relaxed: a `self.<attr>`, env-default, method-name or string-mention exclusion would
re-open the parameter hole (selfcheck_cache's own `self._native_root` walk, `os.environ.get("R",
dirname(__file__))`, a class method named `glob`, and docs_only_battery's `_git` wrapper are exactly those shapes).

### FINAL VERIFY (final bytes)
| check | rc |
|---|---|
| `python -m snn_data_lake.gates.selfcheck_cache` | 0 (55.5 s) |
| `pytest tests/test_selfcheck_cache_unflagged_scanners.py --no-cov -p no:cacheprovider` | 0 (139 passed) |
| `pytest tests/test_g8_move_gate.py -k "selfcheck_cache or constructed_reds" --no-cov -p no:cacheprovider` | 0 (2 passed) |
| `ruff check .` | 0 |
| `ruff format --check .` | 0 (660 files) |

### Polish review (three rounds: six internal reviewers each, plus the Codex peer in round 3 only;
`.lane-tmp/probe_py`, `probe2_py`, `probe3_py` reproduced every fail-open claim before its fix)
- Round 1 applied: rsfacts `target/` hashing (P1); any-subnode `home()`/env exclusion, file-wide name union
  (collisions, rebinds, `self` targets, multi-return), imported roots dropped when mixed, listing aliases /
  `Path.walk()` (P1-P2); seam default for fixture callers; pins from `_SYNTHETIC`; `plain_probe`; docs.
  Skipped with reason: "drop the `_RUST_FACTS` native special case as a second mechanism" (simplicity P1) -- the lane
  BRIEF mandates the native row + tools/rsfacts/** for rust_facts readers; the dissent (the `tree:` row already
  covers the tracked Rust files; the native row adds the gitignored-aware .rs/Cargo view and the extension bytes) is
  recorded for the integrator. `os.walk(home_dir, onerror=print)` counting as a scan: fail-closed false positive.
- Round 2 applied: string constants laundered through env defaults / `or` / lists / if-else (P2); binding forms the
  fixpoint never saw -- import names, except-as, match captures, class names, global, star import (P2); the
  `defined` exemption shadowed by class methods (P2); listers passed as values, `os.fwalk`, `pkgutil` (P2); yields
  and fall-through returns; `.parent` / `..` escapes; `ls-tree` / `--porcelain`; `rust_facts.RSFACTS` / `NATIVE_DIR`
  instead of path literals; native-only status count; census folded into `plain_probe(cache)`; ~40 mutant pins.
- Round 3 applied (peer P1 x2, correctness / security P2-P3, consistency P2, simplicity P2, coverage P2-P3): the
  two-way import alias, the `cfg.environ` holder, container mutation, `dirname` / `basename` / absolute-join /
  string-surgery escapes, `home` rebound, foreign wrapper names, red (n)'s no-git UNCONSTRUCTIBLE guard and shared
  subject constants, `_RUST_FACTS` from the imported module, one `resolve()` for call and value listers, docstring
  lists aligned with `_SCAN_CALLS` / `_GIT_TREE_READS`, ~45 more pins.
- The polish loop's hard cap (three iterations) was reached with round 3 still structural; unattended, the lane took
  the skill's stop-and-accept option with every change verified by the FINAL VERIFY table, and records here that a
  fourth review round was NOT run.
- Peer review (Codex): rounds 1-2 `codex exec` exited 1 with "You've hit your usage limit ... try again at Oct 24th,
  2026 6:28 PM", so those rounds ran on the six internal reviews (unattended default). The round-3 attempt went
  through (why the limit lifted before the quoted date is not known to this lane) and contributed the two P1s above.

### Changelog entry for the integrator's fold (not written by this lane: CHANGELOG.md is authored at fold time, outside the lane's three owned files)
`## [Unreleased] -- B3 fold, lane carryfix: a tree-walker whose listing root enters as a parameter no longer carries a stale PASS`
- Fix the self-check carry cache keying a tree scanner only when its listing root derived from `__file__` in the
  same file: `replication_guard`, `native_ratchet` and `rust_facts` (parameter-rooted walks, `git ls-files`) now
  carry the tree surface, so an edit anywhere in the package re-runs them (Opus B3 review M1; measured RED on 682c54fe).
- Make the scanner derivation fail-closed: a listing is a scan unless every root is provably `substrate.home()` or
  an `os.environ` read; readers of `gates.rust_facts` also carry the Rust surface and `tools/rsfacts/**` (target/
  skipped). Census on this tree: 200 -> 206 scanner modules of 394.

Unverified / not done: no battery run (`run_selfchecks.py --carry` is forbidden here; the carry-rate cost of +6
scanners is for the integrator's next carrying battery to measure); no full pytest suite (lane load rule). The
exclusive claim on selfcheck_cache.py was blocked by a SHARED holder `f-cache`; this lane edited under a shared claim
(#4323) -- integrator to reconcile if f-cache also touched the file. A native memory-file write was refused by the lane
gate (writes under .claude are integrator-only); the lane's durable notes are this report and the claude-mem work state.
