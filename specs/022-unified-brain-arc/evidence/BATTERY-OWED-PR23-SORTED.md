# BATTERY-OWED-PR23, sorted (2026-12-05, head 7e668ab7; a read-only sort of the log beside it)

This adds nothing to `BATTERY-OWED-PR23.md` and replaces none of it: it sorts that log's owed items by who
can discharge them. Statuses are AS LOGGED; where a later relay settled an item, the log line says so and
this table follows the log. PR 23 is an uncertified draft; nothing here is a claim that a check passed.

## 1. Discharged by the final full battery alone (full pytest + the gate battery, no one else needed)

| what | from |
|---|---|
| Every part's "full suite" line (first full run since the PR 18 merge at 469c7678) | every row |
| Module self-checks through run_selfchecks: growth_campaign, growth_loop, grown_feed, grower, online_readout | arm runners, C16, C10, T6a, T4 |
| Tests that may pin something this branch moved: `Brain.state()` key set; `posed_source` op set; `trace_train` signature and GRADIENT_CLAIM text; the count of `growth_campaign.FAMILIES` (now eight); spend-row fields; the import allow-list counts (8 / 4 / 4) | T6c B, retire op, section 30, amendment (j), section 26, import fix |
| New ledger row kinds seen by any strict reader: taught_pose, taught_values_change, taught_refusal, taught_commit, taught_trial_refused, taught_blocked, taught_held_added, taught_source_exhausted, unit_retire for taught units | T6b to section 28 |
| Known red expected to stay red until its owner acts: p4c_ratchet (research/wake_store_rotation_ab.py unregistered, from the landing merge) | merge row |

## 2. Needs Luan's machine (machine-pinned or heavy; not a decision)

| what | from |
|---|---|
| test_grower fingerprint re-pins, five-arm T0, T0/T1 + T4 re-pin, percept fingerprint | T2+T3, T4, T6b, T6c A |
| rb6 (test_memory_diagnostic): judged on win32 with T4 off; moved when T4 went dormant (0f7e322af), a fail there = T4-dormancy finding | red-test fixes |
| T5 measuring runs and its two controls; GAP4 step 9 flip-rate runs and the red-3 existence pass | T5, steps 8/10 |
| G3 arm runs; C9 feasibility on learned arms (9000-9007); C10 sizing pilot | arm runners, C9, C10 |
| Row-for-row comparison of a one-admission loop run before and after the live-adapter fix | live adapter row |
| T6b scripted A/B before any deletion; T6c piece C (code move) | T6a, T6b |

## 3. Needs a named owner in another thread

| what | owner |
|---|---|
| Re-merge of the stacked branches (PRs 35, 36, 40, 44, 45) onto this head | each stacked thread, via the coordinator |
| Pins on growth_loop.py re-taken (CANONICAL_PROBLEMS, the after_admit / after_attempt / before_attempt hooks, trace_train) | G2 thread; G5 D1 thread |
| `test_nothing_in_src_calls_accept_values` named in the code-firewall list at re-merge | G10 thread |
| Readers of posed events learn the "retire" op | G9, G10, join threads |
| ~~Link fields (pre, depth, chain) in guard 2 when PR 45 meets this branch~~ DISCHARGED 2026-12-05 on PR 45 (33242d2e: grower.LINK_BIRTH_FIELDS, red test_taught_guard_2_compares_a_linked_units_links; coordinator relay 18:08Z, not re-read here) | PR 45 thread |
| The multi-problem port and `wiring=`; the solved-problem freeze default | steps 6-8 thread (owner of readout/posed_problem.py) |
| Whether a staged actor can be taught (fork on a Brain, record section 32) | steps 6-8 thread |
| C16 re-run on the repaired stack; positive control with the canonical stack before G9 or the join leans on c1d; the reuse problem's registration | G2's author |
| The readout encoding row that lifts the hold on 9400-9407 | the new encoding thread, reviewers C and D |
| The write half of sleep_mask_apply moving governed-side (retires the allow-list row, commit 9) | whoever holds the import plan's commit 9 |

## 4. Needs reviewers (A and B unless said)

| what | state as logged |
|---|---|
| Record section 32: the fork and the grower-side assertion, six questions | round 1 asked |
| The grower calling the retire op for guard 2 on a Brain | not yet asked as a build |
| Amendment (d) r2 final confirm (binding law for posed-path projections) | C and D |
| History-aware adapter design note (canonical-adapter-problems-1205.md) | C and D |
| Any pinned digest over a G3 arm ledger re-pinned by a dated note | before data |

## 5. Luan's own yes (never covered by the standing delegation)

| what |
|---|
| The first restart of the live brain on this build (certificate afferents fix, live-adapter fix) |
| The one-time legacy migration (needs a brain_lake.bin backup first) |
| The first live pose, the first live `accept_values`, the first live retire op (new row kinds on the real lake), each named in the T6c record when the live-home refusal is lifted |
| Any push or merge to main |

## 6. Dated items (expire 2026-12-31 unless discharged)

| what |
|---|
| `grower.unit_batch` is the one read of `column_batch.batch_size`; pose_arm / pose_taught / accept_values have instrument and test callers only; `column_source` is passed by no one |
| Percept journals its candidate evaluations |
| The separating reading owed for a null in an arm that admitted units (plan addendum (g)) |

## 7. Blocked or not built (so the battery cannot cover it yet)

| what | blocked on |
|---|---|
| The retention fresh block 9440-9447 (reserve 9448-9455) | G2's repaired stack, the C16 re-run on it, the written go |
| G3's confirmatory block 9400-9407 | the readout encoding row; G4's O1 contest |
| Amendment (h)'s beta value and its carried check | G2's repair, the O1 contest, the multi-problem port |
| The fork as a real object; the grower-side assertion; copy-on-first-write per row | reviewers' answers (section 32); the port for the row-wise form |
| C11; run_arm `wiring=` for G4 | G2 open items; the port and a contract from G4 |
