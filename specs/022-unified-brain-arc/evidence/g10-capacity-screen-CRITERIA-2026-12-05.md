# G10 certificate-only screen: criteria (2026-12-05, DRAFT r0 for both reviewers; nothing built or run)

UNCERTIFIED draft, not to merge. Amendment 5 r1, Part 2(a), of `g10-shared-weights-testbed-PLAN-2026-12-05.md`.
Report only; claims nothing toward G10; no board seed. No unit is admitted; nothing here is growth.

## The question

On stream B under `combined`, when a problem is only slowed by held lines (the carried learner solves it in
the end, as on every seed of amendment 4, but has not yet when a fresh learner long would have), does the
growth loop's diagnosis AS BUILT (`capacity_certificate.diagnose`, the call `growth_campaign.ArmLearner.diagnose`
makes) say CAPACITY, the only verdict that licenses growth? Prior: the join pilot ended
LEARNING_RULE_DEFICIT with 0 admissions on all 8 seeds.

## What runs

- Fixture seeds 7 (world 0) and 8900 (world 1). Rate 0.06, cap 320. Fixture learner, no ledger, no Brain.
- Positions 1 to 12 on stream B (the same-answer problems of amendment 4), each on its own rebuilt stream:
  problems 0 to i-1 carried under `combined` exactly as amendment 4 (solved problems held), then problem i
  taught for at most B presentations.
- Attempt budget B, fixed now: 2 times that seed's fresh `combined` cost on problem i (the route line's
  multiple), rounded up to whole epochs, at least one epoch. No other budget is tried.
- If problem i is solved within B: "not slowed at this budget", no diagnosis.
- Otherwise: one call `capacity_certificate.diagnose(learner, texts, labels)` with the problem's teach split
  texts and labels (the ArmLearner's own texts), no grown units, no history texts. Its kind is recorded:
  CAPACITY, SEPARABLE, UNRESOLVED, STATE, STATE+CAPACITY or DATA.
- Built on the PR 44 stack, tests first, committed before it runs.

## The reading, fixed now

- SAYS CAPACITY: at least one diagnosed sitting, on either seed, returns CAPACITY (or STATE+CAPACITY). Then
  Part 2(b) applies: the stream-B loop-trigger rung on the ledger path, after G3's dated amendment sets
  beta, with its own amendment text.
- DOES NOT SAY CAPACITY: no diagnosed sitting returns CAPACITY or STATE+CAPACITY. Then the record reads "the
  growth rule as built answers incapacity, not cost (two fixture seeds, budget 2 times fresh)", and the rung
  becomes problems the bare learner fails, placed on stream B's reused words, waiting on G2's repair and the
  real binding. Not a null under P8; it is a statement about what the rule is built to answer.
- NOT READABLE: fewer than 4 diagnosed sittings in all (the learner solved inside B nearly everywhere). Then
  the record says so and nothing follows.
- Reported beside it, deciding nothing: the count of each kind per seed, positions not slowed at B, and B
  per position.
- Reviewer A's line: wherever units are admitted on a path this screen leads to, their spike counts on the
  target problem's teach texts are reported, so the extra-units look's blindness cannot hide there. This
  screen itself admits none. It does not run until the extra-units spike count has landed (reviewer B).
- Nothing else is read. No second budget, no further seed, no position outside 1 to 12.

Open for the reviewers: the multiple 2 (the route line's) against a larger one; whether a CAPACITY verdict
on a problem the learner solves with more teaching should itself be reported as the rule licensing growth
where none is needed (author's lean: yes, as a line beside SAYS CAPACITY).

## Sample size (P1)

A fixture screen, not a measurement. measured SD: none. effect: one CAPACITY verdict. target: 2 fixture
seeds x 12 positions. looks: one. spending: none. futility: NOT READABLE below 4 diagnosed sittings. cap: 2
seeds.
