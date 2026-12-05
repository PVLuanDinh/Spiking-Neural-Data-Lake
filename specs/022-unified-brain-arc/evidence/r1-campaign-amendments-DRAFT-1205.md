# R1 / T102 campaign build -- DRAFT pre-data amendments (2026-12-05)

DRAFT, not frozen, not appended to r1-bounded-recall.md. Written by the R1 campaign build session (cloud) on
branch `claude/r1-campaign-1205` off main f37dd1bf. **Pre-data:** no confirmatory (14100-14107), reserve
(14108-14115, 14300-14315) or design (14900-14909) seed was run or read. The only brain runs were dev probes on the
exposed dev seed 14000 (and 14001-14002 for generator output only), at a tiny fixture shape (240 episodes), in the
cloud. None of these is a reading of any bar. Each item needs reads from both reviewers before it is appended.

## R1-CAMP-A1 -- the learner journal keeps its chronology in the generated stream

- **Finding.** A2 (2026-10-15) requires the INTACT arm's learner-kind distractors and legacy teach rows to be
  "classified invalid, excluded from learning without a critical refusal". `make_workload` inserted each planted
  record at an independent random position, so one session's journal (session "1", seq 1-10 teach, 100-106
  distractors) landed out of order (seed 14000: teach seq 5, 8, 3, 2, 1, 7, 4, 10, 9, 6). On main the R2 boot's
  same-pass receipt is then incomplete (`scan_learner_events` keeps only the in-order prefix 1-5, 1-8, 1-10), and the
  brain refuses reconciliation: "R2 incomplete or mismatched same-pass receipt", writer closed, `Brain._session`
  None. The intact arm was therefore a refusal arm.
- **Change (recall_audit.make_workload).** The autobiographical planted records (None-trap, collision) are inserted
  as before. The teach and learner-kind records are sorted by (session, seq) and placed at the SAME number of seeded
  draws, positions sorted, so their relative order is the journal's own. Every seed's stream changes (pre-data, as
  2.18's #14 did).
- **Red.** `test_camp_a1_red_a_scattered_journal_closes_the_r2_writer` (two teach rows swapped: the receipt is
  incomplete). Green: `test_camp_a1_the_learner_journal_keeps_its_chronology_in_the_stream` on 14000-14002.

## R1-CAMP-A2 -- legacy teach targets are the live learner's labels

- **Finding.** With A1 fixed, the boot refused next on "unbound turn effect or unknown target": the fixture's
  legacy teach rows targeted "intent1".."intent10", which no live learner response carries (the brain's
  `_ixn.responses` on main: GREET, INTEROCEPT, GOAL, MEMORY, ATTENTION, SAFETY, CONSCIOUS, ARM, EXPLORE). A2 asked
  for the legacy teach upcast to be checked against the current contract; the static `_upcast` check passed, and the
  consumer fact was owed to a run. This is that run's first finding.
- **Change (tests/r1_c8_fixture.py).** `TEACH_TARGETS = ("GREET", "GOAL", "MEMORY", "CONSCIOUS", "ARM")`, cycled over
  the ten legacy rows. Nothing else in the fixture changes.
- **Red/green.** `test_camp_a2_an_intact_workload_boots_with_a_session_and_no_r2_fault`: on the tiny 14000 lake, R2
  fault None, a session installed (3), the targets inside the live labels, capacity 64, window equal to the oracle.
  Reverting either change makes it fail (each was observed as the boot's refusal cause above).

## R1-CAMP-A3 -- the W_c shape's episode count (needs a reviewer read; no run depends on it yet)

2.2 says W_c is "4,000 formed episodes" with B = 3 boots, and the frozen generator refuses an `n_auto` that is not a
multiple of `boots` (records would drop). 4,000 is not. Proposed reading: `n_auto = 3,978` per-boot episodes plus the
20 None-trap and 2 collision episodes = 4,000 formed autobiographical episodes; filler 2,000 x 4,096 B; capacity 64
(the brain's measured store, asserted at boot); counts `DEFAULT_COUNTS`. The campaign carries this as a named
constant, `W_C`, and marks it as this amendment's proposal until both reviewers read it.

## Review folds (2026-12-05; reviewers A and B both CONFIRM A1-A3, pre-data, reviewer-level)

- **A1 (1), the 2026-10-06 dev smoke (2.18, line 575: "B1 B2 B5 true" on 14000).** It ran on claude/r1 on 2026-10-06,
  before the A2 current-schema fixture existed (2026-10-15) and on the old minimal learner rows, through the generator
  that scattered planted records. Whether its brain booted with an open writer and a session cannot be established
  from this tree: claude/r1 is not on GitHub and main's history of the R2 same-pass receipt is grafted (the earliest
  commit `git log -S` reaches is 2026-11-03). It is treated as possibly refused, and it is superseded either way.
  **Per-seed precondition, in code:** `r1_campaign.run_seed` raises `SeedVoid` when any arm's brain boots with an R2
  fault or no installed session. That seed is VOID as an instrument failure and never scored (a reserve seed replaces
  it only under 2.8's named harness-defect rule). Red: `test_camp_a1_a_seed_that_boots_refused_is_void_and_never_scored`.
- **A1 (2).** Every stream digest, workload digest and dev reading recorded under the old generator or the old fixture,
  the 2026-10-06 smoke included, is SUPERSEDED by A1/A2 and may not be cited as a current-stack reading.
- **A2, the finding kept (B).** `r1_c8_fixture.unknown_target_teach_records()` is a SEPARATE refusal arm on its own
  isolated home: one otherwise-valid legacy teach row with target "intent3". Expected outcome: admission passes it, the
  boot refuses it (R2 fault "unbound turn effect or unknown target"), writer closed, no session, and its exact cue is a
  MISS through the real consumer. Test: `test_camp_a2_the_unknown_target_row_is_its_own_refusal_arm`.
- **A2, the label rule (A, B).** All nine live labels in the contract's own order (GREET, INTEROCEPT, GOAL, MEMORY,
  ATTENTION, SAFETY, CONSCIOUS, ARM, EXPLORE), cycled over the ten rows (row 10 = GREET). The intact-boot test pins the
  list EQUAL to the brain's `_ixn.responses`.
- **A2, the intact arm's state (A).** Since A2 the ten legacy rows APPLY at boot: R2 replays them and they teach the
  interaction learner. The intact arm's learner state therefore differs from a lake without them. Recall is unaffected,
  since the rows are excluded from the recall surface by the one predicate.
- **A3 (A).** At `W_C` the generator on 14000 produces every count in 2.2's table without refusing or dropping
  (C1 100, C2 100, C3 200, C4 200, C5 200, C6 200 = 100 novel + 50 None-trap + 25 ghost + 25 extra, C7 50, C8 40). It
  forms 4,000 autobiographical episodes (3,950 distinct after the 50 cross-boot duplicates collapse), and the stream
  holds 6,017 records. Recorded at the fixture sha256 11546f061090856bc18cdd23c7df42c1e3d4be78ccd706c64462c5e1b03c7253:
  workload digest 5f6c195d0cea6e25aca5867d64c2c895e82001ae60c817dd966bcf4381c6d65e (pinned in
  `test_camp_a3_w_c_yields_every_registered_class_count_and_its_pinned_digest`); the materialized lake's stream digest
  cf998838350e53063e0844da3b762b0cf321c0ad984b4de02497e40f348b6a76.
- **A3 (B).** No bar depends on the exact episode count: B1-B5 are per-cue counts over the same cue table, and B6 is read
  at W_real/W_live, not W_c. The other readings of "4,000" (3,999 or 4,002 per-boot) differ by at most 22 episodes.

## R1-CAMP-A4 -- W_real's episode count, and the cost cue table as a generator parameter (needs reviewer reads)

- **Count.** 2.2/2.10 say W_real holds "50,000 episodes" (a PROJECTION) with B = 3. The generator needs `n_auto`
  divisible by 3, so `W_REAL` uses n_auto 49,977 + 20 None-trap + 2 collision = 49,999 formed (the nearest without
  exceeding 50,000), with 121,000 x 4,200 B filler and capacity 64. The same reasoning as A3: no bar depends on the
  exact count, and the difference is under 0.01 %.
- **Cost cues.** 2.20's cost table (40 per class over C3, C4, C7; C6 = 20 novel + 20 None-trap; 160 cues) is passed to
  the frozen generator as its `counts` argument (`COST_COUNTS`, every other class 0). The generator's code is
  unchanged.
- **W_live.** `w_live_shape(live_bytes, real_bytes)` scales both record counts by the live lake's byte size, which is
  taken by stat on the owner's machine (read-only), and rounds `n_auto` down to a multiple of 3. No live size is
  assumed in code.

## Build status of the A4 apparatus on claude/r1-campaign-1205 (for the reviewers; not an amendment)

Built, with reds: seed admission; the materialized W_c lake; the seven arms through the real brain; I1/I2/I6 first; B1
(D-a), B2, B5 (new-process re-ask) and the restore census; SeedVoid; B3; B4's eight faults on a NEW instance; B5w on an
independent new-process lake reader; the cost driver (one child, ABAB, traced peak, RSS standing RAM, warm/cold open,
B7 witness with one same-seed retry, CostInvalid, the L3 drive and free-space preflight); the 2.5 decision.
**Still owed:** (1) [superseded by R1-CAMP-A5 below: the D-c reds are built as constructions and their substitution
is amended there.] (2) The S8 bypass arm measured at
W_real (owner's machine). (3) [built at the next commit: `--seeds ... --out ... --parent ... [--cost] [--live-bytes N]`].
(4) Every run listed in docs/handoff/R1-BATTERY-OWED-1205.md.

### R1-CAMP-A4 review folds (reviewers A and B CONFIRM, pre-data, reviewer-level)

- **Counts before any registered seed.** `check_counts` raises ControlFailed unless the generated cue table equals the
  shape's counts exactly. `run_seed` calls it at W_c, and the cost path calls it at W_real and W_live, before anything
  is materialized. Red: `test_check_counts_passes_the_shape_and_refuses_a_short_table`. Measured once at W_REAL on the
  exposed dev seed 14000 (cloud, generation only, nothing written): C3 40, C4 40, C7 40, C6_novel 20, C6_none 20; 49,999
  formed; 171,016 records; workload digest 456528999bf3b16c07258a3d7457702cccc546154be5a4beb212a4d68354a893 (peak RSS
  697 MB, 10 s). The W_live shape exists only after the owner's-machine stat, so its counts are checked there by the
  same call.
- **The live lake.** The read-only size stat (`os.path.getsize`, taken on the owner's machine and passed as
  `--live-bytes`) is the campaign's only contact with the live lake. No code path here opens it.

## R1-CAMP-A5 -- D-c's B5w reds as constructions (a dated substitution for a frozen red; needs reviewer reads)

- **Finding (measured 2026-12-05, cloud, empty throwaway homes, no seed).** D-c's F2 red rests on 1.4 (d): with F3
  neutered (no session slot), boot 2 re-forms boot 1's ten episodes byte for byte, the lake refuses them as
  duplicates, and a reverted F2 over-counts the window (20 over 10). On main that premise no longer holds. With the
  session slot stripped from every autobiographical write, boot 2 still adds ten DISTINCT records (lake 10, then 20),
  because boot 2's episodes now differ in content. So the literal D-c construction cannot fire F2's red, and F3's
  1.4 (d) red ("10 lake episodes where 20 were formed") does not fire either. Test:
  `test_main_no_longer_re_forms_boot_ones_episodes_so_f3_neutered_alone_collapses_nothing`.
- **Substitution (P8: the reds stay reachable, the criteria are not weakened).** Both reds keep their bars and become
  constructions on `home.save_episode`, the call the brain makes, with no brain.py edit:
  - **F2:** duplicates by construction. Every autobiographical write after boot 1's ten is refused as the lake refuses
    a duplicate (nothing written, False returned). F2 reverted returns True anyway, and boot 2's window over-counts
    (20 window entries over 10 lake records): B5w FAILS. F2 fixed: B5w PASSES (10, 10). So F2 is attributed by its own
    revert, as D-c requires. Tests: `test_red_dc_b5w_with_planted_duplicates_and_f2_reverted_over_counts_and_fails`,
    `test_dc_b5w_with_planted_duplicates_and_f2_fixed_passes_so_f2_owns_its_red`.
  - **F3:** a replayed boot. Boot 2's autobiographical writes carry boot 1's content in order (the 1.4 (d) re-formation,
    planted). With F3 neutered (session dropped), the lake keeps 10: the P4b loss F3 prevents. With F3 on, it keeps 20
    distinct records. Tests: `test_red_f3_neutered_a_replayed_boot_collapses_into_boot_one`,
    `test_f3_on_a_replayed_boot_keeps_twenty_distinct_records`.
  - The earlier planted window over-count (`test_red_b5w_a_window_that_over_counts_fails`) stays as B5w's own grader red.
- **Freeze condition (reviewers A and B).** These reds must exist and fire before any confirmatory seed. They exist now
  (cloud, single test file, not a battery) and are listed for the final battery.

### R1-CAMP-A5 review folds (reviewers A and B CONFIRM, pre-data, reviewer-level)

- **Composed red (A condition 1, B low).** D-c's literal case on the real lake: boot 2 replays boot 1's content, F3
  neutered, the real `save_episode` runs (the lake refuses the duplicates) and F2 reverted reports True anyway. B5w
  fails (window over the lake's 10). Test: `test_red_dc_literal_replayed_boot_f3_neutered_real_f2_returning_true_fails_b5w`.
- **What now differs between boots (A condition 2, B low; measured 2026-12-05, cloud, empty throwaway homes).** An
  autobiographical episode holds who, what, when, where, affect (plus the session slot). `when` is the boot-local tick
  ("0", "5", ... "45"), NOT a wall-clock value, and it coincides between boots; `who` and `where` coincide too. The
  fields that differ are `what` (the action chosen) and `affect`. Both boots use seed 0, and two fresh homes give
  byte-identical boot-1 and boot-2 sequences, so the brain is deterministic and the divergence comes from the state
  boot 2 restores from the lake. Inference (not measured): a second boot that restores nothing starts from boot 1's
  state and re-forms boot 1's ten byte for byte, which is exactly 1.4 (d). So F3 still matters wherever restore is
  partial or skipped, including the B8 case (PR 32 flips restart to restore by default with a write guard). The
  constructions above keep F2's and F3's reds reachable whichever way B8 lands; when B8 lands, the measured premise
  test (`test_main_no_longer_re_forms_...`) is re-read and its finding updated, not its bars.
- **W_live counts (A condition 3).** The W_live path checked its table against `W_REAL["counts"]`; it now checks
  against its own shape's counts (`w_live_shape(...)["counts"]`).
- **Re-read owed when PR 32 lands (A and B).** "An unrestored boot re-forms boot 1" is an inference. When B8 lands
  (guard 789a17d8, default flip 80483f6e), the re-read MEASURES it: a second boot with restore skipped, compared
  field by field with boot 1.
- **Re-read MEASURED on PR 32's head 93042197 (B8 built; cloud, throwaway homes, seed 0, 100 ticks per boot,
  2026-12-05 ~09:30Z).** Two arms: B8 default (restore on) and NORD_TIME_CELLS_RESTORE=0. In both, boot 2's ten
  episodes differ from boot 1's in `what` and `affect` only, exactly as on main. So the time-cell/coverage restore is
  not what makes boot 2 differ: other restored state does. A boot that restores nothing (the same seed on an empty
  home) reproduces boot 1's ten episodes exactly in both arms. So the inference is now a measurement: wherever a boot
  writes into a carried lake without restoring, it re-forms boot 1 byte for byte (1.4 (d)), and only F3's session
  slot keeps those writes distinct. F2's and F3's constructions, bars and premise test stand unchanged under B8.

### Live-lake scan for A1/A2 (read-only, owner's machine, reported 2026-12-05 ~09:12Z)

- 784,868 episode records decoded, 0 failures: 661,530 kind-less chat episodes (no target field), 119,917 sleep rows,
  3,421 "turn" rows, each with a target among the nine live labels (GREET 2327, MEMORY 497, ARM 246, GOAL 222,
  ATTENTION 63, SAFETY 48, EXPLORE 16, INTEROCEPT 2, CONSCIOUS 0).
- ZERO legacy teach rows (no episode has kind "teach"; 95 records hold the bytes "teach" only as free text) and ZERO
  rows whose target is outside the nine labels. So a strict boot would not refuse the live lake on A2's ground, and
  A1's ordering refusal has no legacy teach rows to trip on.

