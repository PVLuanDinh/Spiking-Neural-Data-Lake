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
