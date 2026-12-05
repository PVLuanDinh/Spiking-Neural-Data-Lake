# G3 beta: the rule that turns a dev read into the value (DRAFT, 2026-12-05, pre-data)

Status: DRAFT for reviewers A and B. NOT an amendment yet: nothing here is in force, no seed has been read for
it, `taught_problems.BETA` stays None. Written by the G3 runners thread as its recommendation; every number
marked [PROPOSED] is a choice the reviewers settle before any read. Plan text it serves: g3-growth-loop.md 2.7
("`beta` [PROJECTION; fixed on dev seeds]") and 2.8 (the SEQUENCE family, D-G2-10).

## 1. Why a rule is owed

The plan fixes the mechanism (a later problem's budget = beta x the median positive spend of solved problems)
and says the value is fixed on dev seeds. It does not say which read, which statistic, or what happens when
the read cannot be taken. Without a rule written first, any beta is a number picked after seeing spends.

## 2. The rule [PROPOSED]

- **Seeds.** The exposed dev seeds 9000-9015 (all 16). No confirmatory or reserve seed.
- **Learner and arm.** The confirmatory configuration as it will run: G2's repaired stack, the selection rule
  in force after G4's O1 contest, TARGETED, unit arm BATCH9, E = 400, the first budget 52.
- **Read.** Per seed, two SOLO runs on fresh homes: (ii) and (i) S0C1, each as a first problem (budget 52).
  Recorded per run: state, spend in units. No sequence run enters the rule (a sequence needs beta).
- **Statistic.** m = median spend of (ii) over the seeds where it solved with positive spend; q = the 0.90
  quantile (nearest rank) of (i) S0C1's spend over the seeds where it solved. beta = q / m, rounded UP to the
  next multiple of 0.5, never below 1.0.
- **Why this shape.** In the SEQUENCE reading the second problem's budget is beta x s_B of that seed. The rule
  asks that a typical first spend, scaled, covers what the second problem needed solo on nine dev seeds in ten.
  It is a pacing value, not a sufficiency claim (2.15.6).
- **Not readable (P8).** If fewer than 8 of 16 seeds solve (ii) with positive spend, or fewer than 8 solve
  (i) S0C1 at 52, beta is NOT set. The amendment then records the counts and stops; the SEQUENCE family and
  every multi-problem home stay closed, and the question goes back to the plan's owner.
- **Units spent under the old values.** Spend rows stand as written. A problem's budget is fixed at its open
  row, so a problem opened before the change keeps its budget; beta applies only to problems opened after the
  `taught_values_change` row. No budget is recomputed.
- **Entering the value.** One commit sets `taught_problems.BETA`; the dated note of the change row carries
  that commit's sha (`Grower.accept_values(dated, record)`).

## 3. What must be true before the read

1. G2's stack repair landed and C16 re-run on it (C16's verdict is bound to the stack-off learner).
2. The O1 contest decided, and its outcome entered in G3 by its own dated amendment if it wins.
3. This rule confirmed by A and B and appended to the frozen plan as a dated amendment, before the first run.
4. Runner: `growth_campaign.sequence_outcome` (built on fixtures, tests/test_g3_sequence.py) is for the
   SEQUENCE reading AFTER beta is set; the dev read itself uses `run_arm` solo.

## 4. Open questions for the reviewers

- Is 0.90 / median / 0.5 steps the right statistic, or should beta be the per-seed ratio's quantile?
- All 16 seeds or 9000-9007 only (9008-9015 are F_bound's)? Both sets are already exposed.
- Does the second arm in the SEQUENCE reading carry the first problem's learner (retention then matters,
  C11) or start fresh? `sequence_outcome` leaves it to the caller; the amendment must fix it.
- A stack-off, pre-O1 feasibility read could be taken now on these seeds. Recommendation: do not; it would
  expose spends under a configuration that is not the confirmatory one and tempt a pick.
