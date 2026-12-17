# P8 FINDING: on the posed growth path the certificate is diagnosed on the chat learner, not the taught learner

Dated 2026-12-06. Owner: G3 runners thread (PR 23). Asked for by reviewers A+B (01:48Z), with sites added by
C (01:50Z) and D (01:49Z). This record states the finding and lists the results it touches. It re-labels
nothing. Each owner re-labels their own records as "certificate on the chat learner". Nothing is deleted.

## The finding

`capacity_certificate.diagnose` is called on `brain._ixn` (the Brain's chat learner). The learner that the
posed path teaches is a different object: `actor.reader.learner`, the actor's own Part D learner over its
reservoir fork. The posed path teaches through `CanonicalGrowthAdapter.attempt` -> `Brain.learn_part_d_episode`.

There are two ways to reach `brain._ixn`:

- through `CanonicalGrowthAdapter.for_brain`, which builds the adapter as `cls(owner.brain._ixn, ...)`;
- by calling `diagnose` directly on `owner.brain._ixn`, as PR 31's `screen_candidate` does.

On the multi-problem port it is worse. The adapter certifies only the operated actor's own segment, but every
population unit drives the posed read. On the fixture, the adapter passed `brain._ixn` and units {10, 11}, while
ii.twin's read is driven by {0, 1, 2, 10, 11}.

The certificate is derived for the 52-input text-feature code (`current_keys`). It carries no claim about a
learner that reads reservoir lines.

How old it is: the adapter has bound `brain._ixn` while teaching through `learn_part_d_episode` since main commit
04febad0 (2026-10-14, the G9 compose). So the one-actor mismatch is on main as well as on PR 18 and PR 23.

Red: `tests/test_certificate_reads_the_posed_code.py`.

- The preconditions are a plain test, and it passes.
- The two-actor and one-actor property asserts are strict xfails that expire 2026-12-31.
- The capture is taken from the real adapter, by recording the arguments it passes to `diagnose`.

Owed design row: `multi-problem-port-build-1205.md`, "gate 10", together with its 2026-12-06 addendum.

## Basis and route to main (A+B ruling, 2026-12-06 ~01:57Z)

The defect has been on main since 04febad0 (2026-10-14). No live posed growth has run: the Dec 5 scan found no
posed problems on the live lake. The machine read showing that live growth through the door is closed has been
owed since Dec 5 and is still owed.

Nothing goes to main for this finding alone. Owners re-label on the branch that will carry their records to main
(PR 18 for G9LIVE, GAP7, E2, E2b and E6), and this record, or a pointer to it, rides on PR 18 as well.

The landing's battery-owed list gets one item: before any merge to main, every main-resident record the defect
touches is re-labelled or carries a pointer to this finding, as part of the landing Luan approves.

## What reads as affected (no re-label yet; owner per row)

| # | Site | Results that rest on it | Owner |
|---|------|-------------------------|-------|
| 1 | PR 31 `feed_readout._pilot_bind` (`for_brain`, ~:892) | Join-contrast pilot attempts 2 and 3 (seeds 9960-9967, `docs/handoff/join-contrast-pilot/` at 8157dd6). Problem A on ii.twin ended LEARNING_RULE_DEFICIT with certificate SEPARABLE. | Join thread |
| 2 | PR 31 `feed_readout.screen_candidate` (calls `diagnose` directly on `owner.brain._ixn`, ~:1049) | Certificate-only screen A3 r2 at 705bc9a (`screen-705bc9a.jsonl`): ELIGIBLE / INELIGIBLE rows, the screen_pick (c1d CAPACITY x8), and lift-witness rows. | Join thread |
| 3 | PR 31 `certificate_with_units_a` (~:985, `adapter.learner` = `brain._ixn`) | Report-only cell in the pilot rows. | Join thread |
| 4 | PR 47 (claude/reservoir-v4-followups-1205): a copy of the same `feed_readout` sites (~:745, :838, :902) | Any rows produced from that copy. CLOSED 2026-12-06 ~02:07Z (D3 thread, PR 47 head 3db7535f): inherited from PR 31 (its own diff touches no feed_readout site; the join thread re-labelled at PR 31 d0aeb7c1); no D3 / D2 / wg record holds a certificate-gated outcome; nothing to re-label. | PR 47's author |
| 5 | PR 23 `Grower.pose_taught` (grower.py:1471; T6b taught binding), plus the same line on PRs 35, 40, 44 and 45 | T6b tests run with `diagnosis=False`; the T6b licence red reads only the licence label, not a kind. CORRECTED 2026-12-06 ~02:10Z after the E2 re-read (any adapter diagnosis is on the chat learner, whatever the build route): my records carrying adapter/canonical-learner kinds are RE-LABELLED on PR 23: canonical-adapter-problems-1205.md (dev 9000: ii.xor CAPACITY, ii.twin SEPARABLE, c1d CAPACITY), certificate-afferents-1205.md (live-probe SEPARABLE / CAPACITY / UNRESOLVED readings); g3-separability-reader DRAFT carries a pointer. | G3 runners (this thread) |
| 6 | PR 40 / PR 44 `engine_generation` -> `pose_taught` | On the path, but no certificate outcome is recorded. The G5 thread confirmed from code that generations pose with `diagnosis=False`, the posed-door smoke never diagnoses, and PR 25 uses none of these sites. A standing label is at PR 40 2ef39944. | G5 thread |
| 7 | main / PR 18 (adapter since 04febad0) | Read by the steps 6-8 / landing owner (landing f5a20711, main 9986ca48), read-only: none of its records carries a certificate OUTCOME from a diagnosis on `brain._ixn`. (a) DESIGN-E2b.md 152-163 and LANE-REPORT-E2b.md 88: E2b loop built via `for_brain` (tests/test_fcc_e2b_pieces.py:92) with `diagnosis=False`, no outcome; pointer only. (b) LANE-REPORT-E2.md (62-65, 91-92, 123, 193-196) and DESIGN-E2.md 176: diagnose()=="CAPACITY" on ii.xor (test_growth_loop.py::test_canonical_adapter_xor_diagnosis, on an untaught `tp.canonical_incumbent(9900)`). CORRECTED 2026-12-06 ~02:05Z: ON the path. `CanonicalGrowthAdapter.attempt` never teaches `self.learner`; it teaches through `learn_part_d_episode` (the actor's Part D learner), while `diagnose` reads `self.learner`, so every adapter diagnosis is on the chat learner's class whether built via `for_brain` or not. RE-LABELLED at PR 18 223940e7; the first label here ("off the path") was wrong. (c) DESIGN-E6 / LANE-REPORT-E6: test stubs diagnose; no reading. (d) G9LIVE / "G9 dev door": no record with a certificate reading in either tree; "dev door" appears nowhere in the repo. "G9 dev door readings": named from memory (reviewer B's Dec 5 ruling, a condition on any G9 dev reading through the door), not located, possibly never taken; B found none at PR 29 20a6612a. OWNER CONFIRMS NONE (step 4 / G9 owner, 2026-12-06 ~02:03Z): no G9 dev reading was ever taken through the posed door or the live adapter with diagnosis on (no hit in the diffs of PR 29 @ 20a6612a or PR 14 @ 39ea306d vs main; lanes/c1d-out empty; G9 on HOLD R1.21, no seed spent); nothing to re-label. Steps 6-8 adds pointer labels and the landing owed item on PR 18. | Steps 6-8 / step 4 threads |
| 7b | main-resident, this thread's: g3-growth-loop.md | Reviews the adapter (2.4), but records no certificate outcome from `brain._ixn`; its C2 reads are on instrument learners. A pointer was added on PR 23. g6-sleep-durable-memory.md:567 is G2's union certificate, a different instrument. | G3 runners |

## Not on the path

In each case below, the certified learner is the learner that is taught.

- **ArmLearner** (`growth_campaign.ArmLearner.diagnose` passes `self.learner`, which `attempt` teaches) covers:
  - G3 arm results (`run_arm`, `run_held_arm`);
  - the C16 port positive control;
  - the retention fixture;
  - the stack-ON pin.
- **Retention fixture's c1d CAPACITY** (g3-growth-loop.md:1588, `tests/test_one_grower_retention.py`): this diagnoses `gc.ArmLearner(tp.canonical_incumbent(9000), ...)`, the learner the arm teaches. It is off the path.
- **T13** has no certificate.
- **G10 testbed and capacity-family calls** on PR 44 (`g10_shared_weights.py`, `capacity_family.py`) diagnose the instrument's own learner or its copies. OWNER CONFIRMED (RSI thread, 2026-12-06 ~02:00Z): no site names `brain._ixn` or `CanonicalGrowthAdapter`; every diagnosis is on a `build()` learner or a detached fork of it (capacity_family.py 83, 285, 288, 291; g10_shared_weights.py 1323, 1418-1419), and ArmLearner runs on forks.

## What changes

The adapter now has `diagnosis_reason` (posed-path terminal rows carry the reason; red included).

Nothing else changes until the design row is decided: certify the posed read's own code (every unit that
drives it, read through the actor's reader), or prove with stated conditions that the two are equal. A Part D
learner needs its own certificate, or a proof that this one transfers.
