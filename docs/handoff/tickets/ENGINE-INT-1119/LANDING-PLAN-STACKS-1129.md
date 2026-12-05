# LANDING PLAN for the seven parked stacks onto int3 679990d3 (2026-11-29)

Written by a read-only planning lane (id aland-plan). Nothing was run: no git, no python, no tests. Counts marked (hand) were computed by hand from the stat lists in FACTS-LANDING-1129.md. A fact I did not read in a named file is tagged HYPOTHESIS. Sources read: FACTS-LANDING-1129.md, INTEGRATOR-NOTE-C7-LANDING-1126.md, ENGINE-REMAINING-1129.md (section A1), D-623, D-624, D-631, D-640 to D-664 and D-665/D-666 headers of DELEGATED-DECISIONS-1028.md, and tests/test_g3_t0_baseline.py plus tests/test_grower.py (the T0 test) on the int3 worktree. I did not read the commit diffs themselves, only the stat lists and the D-row descriptions. NOTHING IS LANDED; every landing is owner-typed in tab c7.

## 1. Ground facts

- int3 = 679990d3 (local, not pushed). main 9986ca48. origin/main f93f94f9. int3 is 0 commits past the merge-base of ARB, E2R, N6, SLPF, R2S, CMT (all branch directly from 679990d3).
- G7P is the odd one: its merge-base with int3 is 7dd7dd52, and int3 is 28 commits past it (D-623: 26 G9LIVE commits, the merge 27fc8f2d, the pin fix 679990d3; sum 28, hand).
- Commit count: ARB 6, E2R 1, N6 3 more on top of E2R, SLPF 2, R2S 5, CMT 1, G7P 4. Total 22 (hand).
- Lineage fact: the N6 branch tip 1d691061 CONTAINS ARB (66a32f9d to e8f6d53e) and E2R (d1db34cf). So "ARB", "E2R" and "N6" are one linear history: 66a32f9d, 38be2cd9, 248c13a2, 534c56c1, 9cde5498, e8f6d53e, d1db34cf, e7353fd0, 73e2a763, 1d691061 (10 commits, hand). Landing the N6 branch tip lands all three.
- No landing, push or int3 move is recorded after D-664 in the ledger lines I read (the late rows are about r8 and the D14 encoder campaign). int3 is therefore still 679990d3 as far as I know; the orchestrator must re-read it before each step.
- Integrator request #13328 (compose key-adding stacks plus one re-capture, D-651) was unanswered at D-664.

## 2. Landing order (recommended) and why

D-664 lists the owner's preferred order: land e8f6d53e, land 39b4a3bc, land the R2 five, land the GAP7 four, N6 stack plus sleep-fault with the re-capture, push int3. I keep it and refine it:

1. L1: ARB (6 commits, ends e8f6d53e).
2. L2: CMT (1 commit, 39b4a3bc).
3. L3: R2S (5 commits, ends 9b2d39e2).
4. L4: G7P (4 commits, ends 8a68875b).
5. L5: E2R plus N6 (4 more commits on top of ARB, ends 1d691061) plus SLPF (2 commits, ends 5f5b2ccf) plus ONE T0 re-capture commit, composed as one unit (owner choice Q3 A, D-650).
6. L6: the push of int3 (separate typed word; not planned here beyond the note in section 7).

Why this order: L1 to L4 add no state() or telemetry key (T0 passed on e8f6d53e, 73538ada, 3ab7ba44, 39b4a3bc, per D-647 and D-651; 9b2d39e2 is a docs-only commit on top of 3ab7ba44, so T0 on it is INFERRED; 8a68875b T0 passed per D-661), so int3 never carries a red T0 test. The two key-adding stacks go last and together so that exactly one baseline re-capture is needed. E2R must not land before N6 (E2R enforcer condition 1, D-641/D-643), so E2R rides with N6 in L5, not with ARB in L1.

Alternative the owner may prefer: L1 could be the whole N6 line without SLPF, but then a re-capture is owed twice (once for N6 keys, once for SLPF keys). Rejected: it breaks D-650 Q3 A (ONE re-capture).

## 3. Mechanics: fast-forward versus merge versus cherry-pick

Precedent (D-623): the integrator composes on a scratch worktree by a true merge that keeps the reviewed shas as ancestors, runs the gates there, then fast-forwards claude/int3 (worktree lanes\sndl-int3-1101) to the composed head. The owner's typed landing words name the parked ids, so keeping those ids is preferable.

- L1 ARB: int3 is still the merge-base, so int3 can fast-forward straight to e8f6d53e (6 commits keep their ids). This is only true if nothing else landed first.
- L2 CMT, L3 R2S, L5 (N6 branch plus SLPF): each branches from 679990d3. After L1, int3 has moved, so the ids survive only with a merge (as D-623 did for G9LIVE plus GAP7). A cherry-pick re-ids them. Recommendation: merge, because ids then match the owner's typed words and the enforcer verdicts name those ids. A cherry-pick is the fallback if the owner wants a linear history, and then each "re-id'd" head is a NEW head that needs its own full checks (the old gate logs do not carry over).
- L4 G7P: base is 7dd7dd52. D-663 says landing is a cherry-pick or rebase and the four ids change. A merge of 8a68875b into int3 also keeps ids (merge-base 7dd7dd52 is an ancestor of int3, so the merge is well defined): HYPOTHESIS that it is conflict-free; it was not tried. If the owner wants a rebase, the four ids change and every G7P gate log (gate-8a68875b-c7.log, c7-tests, census) stops describing the landed bytes, so the checks in section 5 are all owed again on the new head.
- Whatever mechanism is used, the compose gate, T0 and census results quoted in the D-rows describe the PARKED heads, not the composed head. Each landing needs its own run on the composed head.

## 4. Per stack: commits in order

L1 ARB (branch claude/arb-owner-lock-1123, base 679990d3):
1. 66a32f9d test(growth): reds for the cross-process owner lock (tests/test_g9live_owner_lock.py new, 354 lines)
2. 38be2cd9 refactor(substrate): OS lock moves from learn_daemon to binlog (learn_daemon.py, binlog.py)
3. 248c13a2 feat(growth): one goal-stream writer per lake across processes (brain.py, goal_handle.py, binlog.py, test_g9live_handle.py, test_g9live_owner_lock.py)
4. 534c56c1 docs(evidence): DESIGN-E2b.md
5. 9cde5498 fix(g9): owner-lock review fold (brain.py, binlog.py, test_g9live_owner_lock.py)
6. e8f6d53e docs(g9): DESIGN-E2b.md
Mechanism: fast-forward (if int3 is untouched) else merge.

L2 CMT: 39b4a3bc docs(instruments): five comments (instruments/attention_schema.py, binding_instrument.py, report_order_probe.py, unit_organization.py, tests/instruments/t080_verify_pin.py). Merge or cherry-pick, one commit.

L3 R2S (branch claude/r2-m1-dispositions-1123): cb9b7a54 (M1, lake_migrate.py, learner_events.py, tests/test_r2_kind_dispositions.py), bb2ec6d7 (M3), 5781990f (M4), 3ab7ba44 (M2), 9b2d39e2 (docs correction, r2-typed-replay-hydration.md). Only M1 touches src; the other four are tests and docs. Land all five in this order.

L4 G7P (branch claude/gap7-commits-5-6-1124): 73538ada (c5), 59d7e1af (c6), 5c06d142 (c6 test fold), 8a68875b (c7). Cherry-pick or merge, see section 3.

L5 (branch claude/n6-episode-write-fault-1123 plus claude/sleep-fault-report-1123), in this order:
1. d1db34cf E2R (binlog.py +142, brain.py 4 lines, tests/test_binlog_repair_guard.py new, DESIGN-E2b.md)
2. e7353fd0 N6 (brain.py, tests/test_episode_write_fault_counted.py) ADDS KEYS
3. 73e2a763 killers (tests only)
4. 1d691061 stderr line (brain.py 12 lines, test file), same tree as the retracted c9f84b5e, no key added
5. 34e87b75 SLPF part 1 (brain.py 49 lines, tests/test_sleep_fault_report.py)
6. 5f5b2ccf SLPF part 2 (brain.py 65 lines, test file) ADDS KEYS
7. NEW: one T0 baseline re-capture commit (specs/022-unified-brain-arc/evidence/g3-t0-baseline.json), written by the integrator, not yet existing.
Owner rule from enforcers: d1db34cf, e7353fd0, 73e2a763, 1d691061 land together in that order (D-643, D-648); 34e87b75 lands with 5f5b2ccf (D-637 text, line "lands with its parent 34e87b75").

## 5. Files two stacks both touch (conflict risk, from the stat lists)

| file | stacks | risk |
|---|---|---|
| src/snn_data_lake/engine/brain.py | ARB (248c13a2 +45, 9cde5498 23 lines), E2R (4 lines), N6 (e7353fd0 12, 1d691061 12), SLPF (34e87b75 49, 5f5b2ccf 65), G7P (59d7e1af 4 lines) | HIGHEST. Five stacks. N6 and SLPF both edit near state() keys and the tick/sleep code; whether the hunks are adjacent: HYPOTHESIS, not read. G7P c6 re-points imports at brain.py near line 5587 (D-652, by the pin check). Expect a manual merge at L5 if hunks touch state(). |
| src/snn_data_lake/substrate/binlog.py | ARB (c2 +20, c3 +82, fold 3 lines), E2R (+142) | Same lineage, no conflict if landed in order. Any later edit re-gates (E2 enforcer condition 4). GAP9 would also touch it (not in scope). |
| specs/022-unified-brain-arc/evidence/DESIGN-E2b.md | ARB (3 commits), E2R | Same lineage, no conflict in order. |
| tests/test_binlog_repair_guard.py | E2R (creates, 339 lines), N6 stack 73e2a763 (+131) | Same lineage. |
| tests/test_g9live_owner_lock.py, tests/test_g9live_handle.py, growth/goal_handle.py, learn_daemon.py | ARB only | none |
| instruments/ five files plus t080_verify_pin.py | CMT only | none against G7P: G7P touches g5_part_d_cells, delayed_cue, inseparable_mapping, taught_campaign, taught_problems, a different set (read from the stat lists) |
| substrate/lake_migrate.py, learner_events.py | R2S only | none |
| gates/import_manifest.py, __init__.py, run_selfchecks.py, growth/growth_loop.py, readout/posed_problem.py, tools/rule_census.json, several tests | G7P only among the seven, BUT int3 is 28 commits past its base | G9LIVE (26 commits) may have edited the same files: HYPOTHESIS, not checked. D-623 reports a clean merge of the four files GAP7 commits 1-4 and G9LIVE both touched, which says nothing about commits 5 to 7. |
| tools/rule_census.json | G7P (c6, c7 regenerated) | If any conflict, do NOT hand-merge: regenerate with rule_composer --regen-census on the composed head (D-661 method). |
| tests/test_g8_move_gate.py moved-module pin | int3 pin is 341 (679990d3, D-623); G7P was gated against a 340 base | G7P adds readout modules; the count on the composed head is HYPOTHESIS until measured. D-623 found exactly this test red once. |

## 6. Which commits add state() keys, and the one T0 re-capture

Evidence in the ledger (D-646, D-647, D-648, D-651):
- T0 test = tests/test_grower.py::test_brain_five_arm_matches_t0 (about 5 minutes, 21 brains). It re-runs capture() from tests/test_g3_t0_baseline.py and requires every flattened state() and telemetry key to equal specs/022-unified-brain-arc/evidence/g3-t0-baseline.json; a key the baseline never saw is drift.
- ADD KEYS (measured RED): e7353fd0 and everything above it on the N6 line (73e2a763, 1d691061 carry the red but add no key of their own; 1d691061 measured identical union drift, D-648): snap.cognition.episode_write_faults and state.episode_write_faults, plus episode_write_fault_last (None valued; appears only under "added").
- ADD KEYS (measured RED): the SLPF tip 5f5b2ccf: snap.cognition.sleep_faults, state.sleep_faults, a second snap.cognition.sleep_fa... key (name cut in D-646), and sleep_fault_last (None valued). Which of 34e87b75 and 5f5b2ccf adds which key was NOT measured (T0 was run on the tip only): HYPOTHESIS that 34e87b75 adds sleep_faults and 5f5b2ccf adds the second key.
- NO KEYS (measured PASS): e8f6d53e (ARB tip, D-651; so all six ARB commits), d1db34cf (E2R, D-646), 73538ada (G7P c5), 59d7e1af (c6, D-655), 8a68875b (c7, D-661), 3ab7ba44 (R2S M2; R2S src change is only M1 cb9b7a54, covered by the pass on 3ab7ba44), 39b4a3bc (CMT). INFERRED not run: 5c06d142 and 9b2d39e2 (tests-only and docs-only on top of a passing head).
- Therefore the one re-capture belongs at L5, after e7353fd0 and the SLPF commits are on the compose branch and BEFORE int3 moves.

Re-capture rules (D-650 Q3 A, D-646, D-647):
1. Compose off int3 on a scratch branch, never on int3 itself, so int3 never carries a red T0.
2. First measure the full drift list on the composed head (the scratch instrument of D-647, test file's own capture, _diff and verdicts, writing no baseline). It MUST include the None-valued keys episode_write_fault_last and sleep_fault_last (D-650: the earlier union_drift lists lacked them; the 816244a8 re-capture failed its first gate on exactly such keys).
3. Gate on what the list shows: the drift must be exactly the new count keys and the two last-fault keys and the second sleep key (values 0 or None), in every one of the 21 arms, "rest" empty, verdicts equal, removed none, plus the three module-census keys the test handles by its derived delta. Any other key moving means STOP, because a re-capture would hide a behaviour change.
4. Only then run the explicit capture, as written in tests/test_g3_t0_baseline.py: python -c "import tests.test_g3_t0_baseline as m; m.capture()" with the venv-lake interpreter (D-566 note on which python), under the heavy lock and memory rule; it writes the baseline json. Commit that json alone as the re-capture commit. No test calls capture().
5. Re-run T0 on that commit: it must pass (5 minutes).

## 7. Checks owed on each landed head

Every landing, on the exact composed head, in a clean detached worktree (D-443, gate-a-detached-worktree rule):
- A. Compose gate (kernel-prek, 21 steps, expect 21 RC=0 lines and a green line, HEAD at end equal to the head, porcelain 0).
- B. tests/test_grower.py::test_brain_five_arm_matches_t0. Required EVERY time, not only at L5 (the compose gate does not run it, D-646).
- C. move_gate --census on the composed head: 24 gates, 7 probes, 30 registries, every gate rc=0, including region_charge_gate, growth_coverage_gate, manifest_gate, import_manifest, method_dormancy_gate, p6_gate (the compose gate has none of region_charge, growth_coverage, manifest_gate, D-662). Mandatory at L4 (REGIONS membership changes, brain_atlas instruments 47 to 46 and readout 11 to 12 per the integrator note); owed at the others because the composed head differs from every gated head.
- D. tests/test_g8_move_gate.py (moved-module pin; int3 expects 341, D-623). Owed at L4 especially.
- E. The stack's own test files on the exact head, because the compose gate does not run them (D-631 lesson): L1: tests/test_g9live_owner_lock.py, tests/test_g9live_handle.py, the binlog tests, a learn_daemon test if one exists (HYPOTHESIS names), plus null_scale_gate --assert and policy_manifest --assert (the O1 items, D-630). L2: tests/instruments/t080_verify_pin.py and the four instruments' tests (HYPOTHESIS which exist). L3: tests/test_r2_kind_dispositions.py, test_r2_reader_refusals_through_restart.py, test_r2_hydration_no_motor_side_effects.py, test_r2_upcast_supplies_only_split.py plus the reader tests (77 and 63 passed over those files per D-642 and D-645). L4: test_inseparable_mapping, test_import_direction, test_g8_move_gate, test_delayed_cue, test_growth_loop, test_taught_problems_home, test_g5_part_d_adaptors, test_g5_part_d_cells, test_g5_readout_cells (the lists D-640, D-655, D-661). L5: tests/test_binlog_repair_guard.py (19), tests/test_episode_write_fault_counted.py (5), tests/test_sleep_fault_report.py, the five-file set of D-648.
- F. ruff check and ruff format clean.
- G. Brainstem guard: no file under src/snn_data_lake/brainstem/ in the composed diff. None appears in any stat list I read (hand check of the seven lists: zero brainstem paths).
- H. Enforcer read of the composed head (D-623 precedent: an Opus subagent stood in for the policy-enforcer lane under D-579), then a record row.

Extra per stack:
- L1: binlog.py changed, so re-gate (E2 enforcer condition 4). O2 is owed from the owner: confirm the OS byte lock replaces the commissioned O_EXCL plus PID (D-632 reading accepted it). GoalStore orphan window stays HYPOTHESIS (condition 2).
- L3: disclosure limits (D-642): never say R2 complete, never say a heldout-leak mutant was killed, no OS-process restart claim, no real-hardware claim. The upcaster default split="train" is owner answer Q2 A (D-650); live-lake count of such rows is not known.
- L4: integrator note points 1 to 7 apply. (1) the posed receipt value changes (g5_part_d_cells.py at c6 and c7, posed_problem.py at c5 and c6): posed carriers saved before are refused; none were found in the searched scope only. (3) python -m snn_data_lake.instruments.g5_part_d_adaptors exits 1; new path readout.g5_part_d_adaptors exits 0. (5) Commit the dated source-binding amendment (DRAFT-C7-SOURCE-BINDING-AMENDMENT-1126.md, sha prefix 1d7ebeabd787) only after re-measuring the five file hashes at the landed commits; it was not committed so the parked head stays 8a68875b. OPEN owner or integrator decision: an int3-only amendment before any D1 data, now five receipt modules differ from the fbb1f38e witnesses (D-664). Also MAY NOT SAY "byte-identical" (D-656) or "values sha verified". Commit 8 stays held (8C), commit 9 not built (9B), the allow-list stays 3 pairs and 6 statements.
- L5: landing record must say "served on pull" for the counters and "first fault prints one stderr line, per brain" (D-648); MAY NOT SAY alerted, visible in the cockpit UI, all save_episode callers covered. Disclose the 1d691061 recommit (hook on, same tree as c9f84b5e). The N6 and SLPF review folds are run-verified and enforcer-read, not re-reviewed by Opus (D-644, D-656). The mutant logs for the SLPF stack and the E2 killers are on the parked bytes.
- After L5: no policy_manifest --certify record commit and no push unit exists yet (D-623 NOT DONE; D-434 items for a push). Push is a separate owner word; the cockpit badge stays unauthorised (D-664).

## 8. The exact phrase the owner would type per landing (proposals only)

These are my suggested wordings, not owner words. D-623's precedent was "land G9LIVE and GAP7"; D-599 says a relay counts only if it quotes the owner verbatim and carries the relay marker, and landings stay owner-typed in tab c7. Each phrase names the parked head so the record can check the id.

- L1: land ARB e8f6d53e
- L2: land CMT 39b4a3bc
- L3: land R2 9b2d39e2
- L4: land GAP7 8a68875b (the owner should be told the four ids change if the orchestrator rebases or cherry-picks; with a merge they do not)
- L5: land N6 1d691061 and sleep-fault 5f5b2ccf with the one T0 re-capture (this word also covers E2R d1db34cf because it is inside the N6 line)
- L6 (not part of this plan): push int3

A landing word does not widen to anything else: no push, no brainstem edit, no daemon start, no r8 or D14 action. The D14 encoder campaign folders and heavy lock are untouched by this plan; the checks above need the heavy lock and at least 8,644 MB free (ENGINE-REMAINING), so run them only while no campaign owns the machine (HYPOTHESIS that a campaign is live; ledger D-692/D-693 says it stays live).

## 9. Open questions this plan cannot close
1. Is claude/int3 still 679990d3? (re-read before L1).
2. Merge or cherry-pick for L2 to L5 and L4 (section 3). Recommendation: merge.
3. Do the brain.py hunks of N6 and SLPF collide in state()? Unknown until the compose branch is tried.
4. Which SLPF commit adds which key (section 6).
5. Whether G9LIVE edited files G7P touches (section 5).
6. The int3-only source-binding amendment for five receipt modules (D-664).
7. Integrator answer to #13328.
