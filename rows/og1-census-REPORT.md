# og1-census REPORT -- OG1 Stage 1 succession census instrument

Branch `claude/og1-census-1023` off int3 ccf6a45b. Commits: f422d2fe (instrument + tests) and the review-fix and Round 2 commit that follows it. Frozen file read in full
Round 2 commit. Frozen file read in full (sections 0-3, 7) plus Amendment A1 (A1.2 read from the path ROUND 2 names).
No real organoid byte was read. Perception tier: not applicable (no Brain constructed, no brain outcome number).

## Round 4 (ruling on challenge C-1, board #4529/#4534; Amendment A3 text lands in the promotion stack)
- A held-out subject is NON-INFORMATIVE if it is VOID (A2.2) or unreadable at the frozen (W, lam). `verdict(held, void)` has ONE guard on the union: 2 or more non-informative give INSTRUMENT_REFUSAL; otherwise PASS iff E > 0 on at least 3, a non-informative subject counting as not passing. The E of a VOID subject is never read.
- `run_campaign` censuses VOID subjects too, so their readability is known (the early refusal at 2 or more VOID subjects still skips the census). `heldout` therefore lists all four subjects; `verdict` carries `unreadable`, `void` and `non_informative`.
- R4.2 tests, each red against the Round 3 module (`git show ba97232c`): rv-a's case ({VOID, unreadable, 2 positives}) is a REFUSAL, both for a VOID-and-readable and a VOID-and-unreadable first subject (old code: PASS/FAIL, `KeyError: 'non_informative'`); one non-informative plus three positives is PASS (`PASS and 4 == 3` in the old code, which counted the VOID subject's E); one non-informative plus two positives and a negative is FAIL (`assert 3 == 2`). Mutant "E of a VOID subject read" -> `assert 3 == 2`.
- R4.3: the pack digests are checked before any compute (`pack_label_streams()` is called first in `run_campaign`; test: a raising loader stops the run before `select_params`; mutant "digests after compute" -> `grid ran first`). The record carries `wall_time_s`. R2/R3 using each held-out subject's first kept session is stated in the `run_campaign` docstring.
- Consequence for F2/F3 text below: FAIL (which opens the arbiter and deletion path) now needs at least 3 informative subjects.
- No `BATTERY START` post on P8-NULLSCALE existed when I ran pytest (checked via `view.py brief` immediately before the final run); the earlier text on that thread is a request to post one.

## Round 3 (Amendment A2.2, R3.4-R3.5)
Implemented as written:
- A red FAILS iff it does not PASS (readable and E > 0). An unreadable red is VACUOUS (`vacuous: true` in the record); R1 is vacuous whenever unreadable. A readable PASSING R1 is BLIND.
- Per held-out subject, a non-vacuous failing red among R2/R3 is required, else the subject is VOID: not censused, in `void_subjects`, counted against PASS. 2 or more VOID subjects give INSTRUMENT_REFUSAL before any census (the record's verdict comes from `verdict({}, void)`).
- `verdict(held, void)` first kept two SEPARATE guards (one of each gave FAIL); Round 4 replaced them with the union.
- R3.5 tests, each with its red: one subject with vacuous R2 and R3 is VOID and not censused; two are an INSTRUMENT_REFUSAL with no `heldout`; a readable failing R2 keeps the subject out of VOID.
- **Judgement call, integrator to confirm:** I KEPT the frozen "R2 and R3 must each FAIL on at least 3 of 4" bar beside the per-subject rule (A2.3 says "bar unchanged"), counting `failed` with vacuous fails included (the F3 reading A2 adopted). Missing it is BLIND. A2.2 does not say whether it still stands; two independent reviewers read it as standing. If it was withdrawn, delete the two `sum(...) < PASS_MIN` lines in `run_campaign`.
- A readable passing R2/R3 beside a non-vacuous failing sibling does NOT void the subject (A2.2 asks for at least one failing); it is recorded.

## What changed
- `src/snn_data_lake/instruments/og1_succession.py` -- C1-C7 and R2.3. `tests/test_og1_succession.py` -- 63 tests.
- Reuse: `attention_schema.mi_bits` + `N_MIN_PER_CELL`, `_mathutils.q95`, `open_world_loop._dpmeans`. All fit; no second MI or clustering mechanism.
- **R2.3:** `run_campaign` reads `<data_dir>/og1_sessions.json`, runs only entries with `duplicate_of` null (npz looked up by basename in `data_dir`), and writes `dropped_duplicates` plus `n_dropped_duplicates` into the record. The multi-session median therefore runs over distinct recordings. Test: `test_campaign_runs_distinct_recordings_only_and_lists_the_dropped`.
- Controls run before the held-out census, which is withheld if the harness is BLIND (PC1/PC2/R1/the 3-of-4 bar) and for VOID subjects; a control red FAILS unless it is readable AND E > 0 (F3, adopted in A2.2); negative spike times are REFUSED; both tracked packs are digest-pinned; the record carries module and input sha256; PC2 uses a readable session.

## Tests run (rc)
| command | rc |
|---|---|
| `pytest tests/test_og1_succession.py -p no:cacheprovider --no-cov -o addopts=` (63 passed, ~65 s) | 0 |
| `python -m snn_data_lake.instruments.og1_succession` | 0 |
| `ruff check .` / `ruff format --check .` (whole repo) | 0 / 0 |
| `tools/red_reachability.py --assert` | 0 |
| `tools/citation_guard.py` | 0 |

`snn_data_lake.__file__` printed as this worktree's `src`. Not run: `dependency_ledger`, `doc_command_guard` (Stage 0's gates).

## HOLD disclosure (board #4417)
I did not read `view.py brief` before #4417 landed. Between about 01:31 and 01:45 I ran pytest on my own file several times (OMP 4 threads, 18-35 s each), the module self-check, a 500-seed calibration and two small synthetic benchmarks, inside the insula docs-battery window. No h5py, no large sha256. After reading the HOLD I ran ruff only until `ended.txt` appeared, then ran the tests. Disclosed on the board as #4434.

## Reds shown (instrument mutated, test run, mutation reverted)
| test | mutation | failure produced |
|---|---|---|
| t1 | run_null without previous-state exclusion | `run_null_invariants` False (adjacent equal runs) |
| t3, t4 | whole-sequence shuffle as the floor | `100 <= 10` (run-null streams pass 100/100); `10 <= 2` (persistence-only passes 10/10) |
| t5 | readability bar forced True | 3600-bin, 9-run stream read as readable |
| t5 boundary | `>=` changed to `>` | R == 10 x pairs read as unreadable |
| t6 | GUARD_MAX = 4 | `'FAIL' == 'INSTRUMENT_REFUSAL'` |
| t7 | pack labels replaced by a planted successor | `assert all(v["failed"])` False |
| campaign gate | `green = True or (...)` | `pc1` failing control still gives a verdict (test fails) |
| R2 | r2 scores the stream itself | `1.6286 == 1.5194 +- 1.5e-06` (draw MI differs) |
| R2 index | r2 draws index 0, inside the 200 | `1.4958 == 1.5194 +- 1.5e-06` |
| C1 order | no seeded shuffle | fit order equals time order, `all(...)` False |
| C1 silent | silent bins take cluster id 0 | `not ({0} & {0, 1})` False |
| R2.3 | duplicates not dropped | `0 == 1` (dropped count) |
| load_session | index read as starts | unit 2 `[1..5]` vs `[]` |
| pack pin | digest check removed | `DID NOT RAISE ValueError` |
| red = refused | `failed` only when readable | unreadable-with-E>0 result counted as not failed (r1, r2, r3 each) |
| 3-of-4 gate | r3 needs 4 of 4 | exactly-3-of-4 case voids |
| PC2 source | readability filter dropped | PC2 built from the unreadable 80-run session |
| manifest | subject mismatch unchecked | `DID NOT RAISE ValueError` |
| empty unit | `t.size and` guard removed | `zero-size array to reduction operation minimum` |
| A2.2 | void subject still censused | `{'HO5','HO6','HO7','HO8'} == {'HO6','HO7','HO8'}` |
| A2.2 | two VOID subjects not refused | refusal assertion fails |
| A2.2 | vacuous reds count as evidence | `[] == ['HO5']` (subject not void) |
| A2.2 | readable passing R1 ignored | `VOID_BLIND` not reached |
| A2.2 | `vacuous` never set | `all(failed and vacuous)` False on the real packs |
| A2.2 | verdict guards summed | `'INSTRUMENT_REFUSAL' == 'FAIL'` |
| 3-of-4 bar | R2 bar dropped | 2-of-4 case reaches a verdict instead of VOID_BLIND |
| M7 | run_null draws one constant state | NO RED on PC1 (stays green). Not run against t1/t3/t4, so whether they catch it is UNVERIFIED. |

## Numbers the tests print (synthetic or tracked pack, not organoid)
- t4, 10 seeds, persistence-only: whole-sequence shuffle E = +2.37..+2.48 on 10/10 (it PASSES); run-null E = -0.053..+0.011, > 0 on 1/10.
- t7 R1 (tracked packs reproduced in-lane, no Brain, no lake): nmnist E = -0.0967, shd E = -0.0627, both FAIL as required. **Both are UNREADABLE under C4** (238 and 241 runs against 10 x distinct pairs). R1 therefore demonstrates the estimator, not a readable subject. With the unified FAIL definition (not readable-and-positive) R1 still holds.
- PC1 at run lengths {5,8,13,21,34}, 200 runs: E = +0.075. Positive but small, because bin-level MI is dominated by persistence. Expect "PC1 passes" to mean E > 0, not a large margin.
- Planted ordered assemblies (synthetic): E = +0.053 against Poisson surrogate E = -0.001 (R3 red fires).

## FINDINGS for the integrator (decide; I did not change the frozen text)

**F1. The run null is mildly anti-conservative on streams generated as the run null (t3).**
- 3 states, 100 runs (the t3 config): 31/500 = 6.2% pass. 5 states, 300 runs: 45/500 = 9.0%; 100-seed blocks of that config gave 14, 12 and 9.
- With the TRUE generating null as the floor the same plumbing gave 6/100, so the excess comes from estimating the empirical run-state distribution from the data under test, not from MI or q95 code.
- So the frozen P(>= 3 of 4) = 0.0005 assumed 0.05 per subject and is somewhat optimistic (0.06-0.09 per subject gives roughly 0.001-0.003). A without-replacement variant gave 8/100 against 9/100 on the same streams: no clear cure.
- The t3 config (3 states, 100 runs) was chosen after seeing the pooled rates; disclosed, not claimed as pre-fixed.

**F2. The R2 control has a built-in void rate of about 3%, and R3 likely the same.** One run-null draw fails (does not pass) about 93% of the time on a strongly ordered stream (56/60 draws). The frozen bar "FAIL on at least 3 of 4" therefore falsely voids a harness with probability about 3% per control even when it is sound. The test uses 20 draws and a >= 16 bar for that reason.

**F3 (ADOPTED by Amendment A2.2). Ruling taken on "must FAIL" for R1-R3 (integrator may overturn).** A review found that counting a red as FAILED only when it is readable AND E <= 0 voids the campaign exactly where the census should work: a structured held-out stream over 12 or more states is readable (few pairs) but its run-null draw or Poisson surrogate has many pairs and is unreadable, so the strict reading gives VOID_BLIND (simulated: K=12 real 24 pairs readable, draw 132 pairs unreadable; K=20 real 40, draw 302). I defined a red as FAILING unless it is readable AND E > 0, i.e. unless it would have PASSED under the verdict's own test. An unreadable surrogate is then a refusal, not a pass. `readable` is recorded beside `failed`. If the integrator wants the strict reading, change `_red` to `failed = res["readable"] and res["E"] <= 0`.

**F4. R1 on the real packs is vacuous for readability** (both unreadable). If an R1 that must be readable is wanted, a pre-data amendment is needed; the packs have 256 frames and cannot meet the bar.

## Declared choices not fixed by the frozen text
1. lam quantile over a deterministic stride subsample of at most 1500 non-silent bins; no extra seed.
2. The silent state takes the id after the last cluster; only non-silent bins reach `_dpmeans`.
3. R2 set-aside draw = run-null index `n_null` (the 201st), disjoint from the 200 behind the q95.
4. R3 uses the subject's real (W, lam) of its first session and per-bin Poisson counts at each unit's mean; a seed hash of `og1.poisson:{subject}:{session}` is a third seed string.
5. Grid ties after "larger W" fall to the first cell in grid order (lowest lam quantile).
6. R2/R3 use a held-out subject's first kept session; held-out subjects have 1 file each in the freeze table.
7. Clusters and lam are fit per SESSION (sorted sessions differ in units); the seed names the subject.
8. Campaign order: dev grid -> chosen cell -> controls -> held-out census. The held-out census is not run when any control fails, so no held-out E reaches a VOID record.
9. PC2 uses the dev session with the most runs among sessions readable at the chosen cell.
10. The W2 whole-sequence shuffle is reported per session as `shuffle_E` (disclosure only, never used).
11. `E` is returned (raw) for unreadable sequences; `passed` = readable and E > 0 is the consumer-safe field; `E` is None only below two states or three runs.
12. Record JSON uses `default=float` (numpy scalars); siblings use `default=str`, which would stringify them.
13. Pack digests are copied as constants from `memory_diagnostic.ASSETS` rather than imported, because that module imports torch.

## Unverified / owed
- Wall time on real bins is UNMEASURED. `_dpmeans` is O(bins x clusters) in Python. Synthetic: 10k bins x 4 states encode 0.8 s, succession 1.0 s; 40k bins x 24 states (W = 5 ms) encode 12.9 s, succession 8.1 s. The real grid is 12 cells x up to 9 sessions x 4 dev subjects plus controls. May exceed the "under 1 h" estimate.
- `run_campaign` is tested end to end on synthetic npz files with a one-cell grid and a 40-60 surrogate null, not on 200 and the 12-cell grid.
- Skipped review finding: `run_campaign` re-encodes dev sessions (R2) and held-out sessions that `select_params`/`subject_census` already encoded (about +10% on top of the grid). Not worth carrying states through the table (memory).
- `np.load` handles are not closed (reclaimed on refcount drop).
- Late board claim: files were written before claims #4418-#4420.
- **Round 3 review:** correctness, coverage and simplicity ran on the A2.2 diff (single-concern mode, no peer review: Codex is not used here); their findings (restore the 3-of-4 bar, separate guards, single refusal shape, vacuous assertions on r2/r3, header and docstring wording) were applied. API usage, security and consistency were not re-run for this small delta.
- **Second review round (after the fixes):** correctness, security, API usage, simplicity and coverage ran again and their findings were applied (manifest subject/duplicate-name checks, digests taken before any compute, `_red` helper, PC2/gate/R-red tests). The CONSISTENCY re-review agent was denied by the permission classifier and did not run; round-1 consistency findings were applied.
- **Skipped from round 2:** importing `memory_diagnostic.ASSETS` for the pack pins (module-level torch import; see choice 13).
- **Not applicable in this lane (finalize/ship steps):** `/update-changelog` (CHANGELOG.md is a shared registry; the paragraph is below for the integrator), `/ship` push or PR (lane rule: commit only, never push). The third polish iteration was not run: the hard cap asks the user; unattended, the safest option (stop and accept) was taken.
- **Peer review step skipped:** `/review-code`'s Codex peer-review agent was denied by the permission classifier (sends the diff to an external model). I did not work around it. Six internal reviewers ran (correctness, security, API usage, consistency, simplicity, coverage) and their findings were evaluated; peer review did not run.

## graph-exists hits and disposition
| query | hit | disposition |
|---|---|---|
| bin spike times into population vector states | prior_drift_harness, sleep_pruner_census, memory_diagnostic, h01_partb_tangential, eligible_circuit_census (hook), `Node`, `Population`, `gate`, `simulate`, `multimodal_encoder` | distinct: none bins recorded spike times (s) onto a W-ms grid |
| collapse state sequence into runs | gesture_recognition, deep_stdp `_mechanics_check`, executive_control `plan_sequence` | distinct: none run-length-encodes a label stream |
| rate matched Poisson surrogate | inhibitory_stdp `simulate`, spike_preprocessing `encode_poisson`, resume_learning, ng_snn | distinct: they drive or encode; R3 draws counts on this instrument's own grid |
| pairwise distance quantile | criticality_regulator `separability`, quality_diversity, h01_distance_kernel, similarity_sized_growth | distinct: a quantile of bin distances for lam, not a mean |
| instrument refusal below readability bar | attention_schema `mi_read` | distinct: its floor is a whole-sequence permutation and its denominator is bins; the `readable`/`refusal` dict convention is mirrored |
| whole sequence shuffle null | attention_schema `mi_bits` (REUSED), h01_ingest `check_ei`, metacognitive_monitor `track_error` | `mi_bits` reused; the others are other jobs |
| campaign entry writes one record JSON | pool_selection, brain `_flush_prototypes`, g5_readout_cells | distinct jobs; `run_campaign` mirrors their write-once shape |

## Registry rows for the integrator (I did not edit any registry)
Land all of these as one set: the tree registers instruments in all three places.
- `src/snn_data_lake/__init__.py` `REGIONS["instruments"]` (the list at about line 283, alphabetical, one comment line like its neighbours): add `"og1_succession"` with the comment "OG1 Stage 1 succession census instrument (specs/022 og1-organoid-stream.md section 3); synthetic-tested, campaign runs once on the pushed head". There is a second `"instruments"` list near line 737 (pre-G8 frozen map); I believe it is not to be touched, integrator to confirm.
- `gates/dormancy_gate.py` EXEMPT: `"og1_succession"` -- "OG1 Stage 1 census instrument; its only caller is the integrator's one-shot campaign, and it imports the EXEMPT `attention_schema`. Reachable from a live path only if Stage 2 wires it." (key style per neighbouring rows).
- `run_selfchecks.py` CORE (near the `"instruments.neuronal_avalanches"` entry at about line 168): `"instruments.og1_succession"`; `python -m snn_data_lake.instruments.og1_succession` returns rc 0 in about 2 s with no download.
- Dependency ledger: no new dependency (numpy only; h5py is Stage 0's). `CHANGELOG.md` paragraph: "OG1 Stage 1: `instruments/og1_succession` -- the succession census (state encoding, run-null floor, transition-counted readability, dev grid, held-out verdict with transfer guard, PC1/PC2/R1-R3, manifest-driven one-record campaign that drops duplicate recordings). Synthetic tests only; the census runs once on the pushed head."

## FINAL VERIFY (what the integrator's score re-runs)
```
pytest tests/test_og1_succession.py
python -m snn_data_lake.instruments.og1_succession
ruff check .
ruff format --check .
tools/red_reachability.py --assert
tools/citation_guard.py
```
