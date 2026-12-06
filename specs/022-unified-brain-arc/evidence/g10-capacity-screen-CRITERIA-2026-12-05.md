# G10 certificate-only screen: criteria (2026-12-05, r1 SIGNED by both reviewers 20:17Z with the added sentence accepted; reviewer A's mirror line folded before the run)

UNCERTIFIED draft, not to merge. Amendment 5 r1, Part 2(a), of `g10-shared-weights-testbed-PLAN-2026-12-05.md`.
Report only; claims nothing toward G10; no board seed. No unit is admitted; nothing here is growth. r1 =
the coordinator's merged list of both reviewers' answers to r0 (57ee5fd), 20:13Z; item 4 below is the
coordinator's merge of two positions.

## The question

On stream B under `combined`, when a problem is only slowed by held lines (the carried learner solves it by
the cap on every seed of amendment 4, but has not yet at twice a fresh learner's cost), does the growth
loop's diagnosis AS BUILT (`capacity_certificate.diagnose`, the call `growth_campaign.ArmLearner.diagnose`
makes) say CAPACITY, the only verdict that licenses growth? Prior: the join pilot ended
LEARNING_RULE_DEFICIT with 0 admissions on all 8 seeds.

## Does the certificate see `combined`'s protection? (reviewer B's item, answered from the code)

- The certificate sees protection only through `learner._g9_neuron_mask`: `capacity_certificate.py` line
  329 (`held_neuron = learner._g9_neuron_mask`) and line 348 (a held label neuron's teaching variables are
  bounded to 0) on PR 44 (157f409). The learner's default is None (`interaction_learning.py` line 435); the
  only writer in src is the posed-problem path (`posed_problem.py` lines 695-707).
- The testbed's `combined` never sets that mask. Its protection is `put_back` in
  `g10_shared_weights.py`, which wraps `learner._deposit` and restores the held and idle LINES after each
  deposit; it is per line, not per label neuron, and nothing in `capacity_certificate.py` reads `_deposit`
  wrappers, `_fixture_held` or `_fixture_active`.
- The check that picks the sentence, run once at the first diagnosed sitting and recorded:
  `learner._g9_neuron_mask is None`, and a static check (in the build's tests) that
  `capacity_certificate.py` names none of `_fixture_held`, `_fixture_active`, `put_back`.
  - Both true: the held lines are invisible to the certificate. Then DOES NOT SAY CAPACITY reads "the
    diagnosis as built does not see this protection (held lines invisible to the certificate); so a DOES NOT
    SAY CAPACITY cannot clear the protection either" (reviewer A's mirror line), and SAYS
    CAPACITY carries the line "the verdict was reached without seeing the protection that slows the
    problem".
  - Either false: DOES NOT SAY CAPACITY reads "the growth rule as built answers incapacity, not cost (two
    fixture seeds, budget 2 times fresh)".
  Author's expectation from the code read above: both true (the first pair of sentences applies).

## What runs

- Fixture seeds 7 (world 0) and 8900 (world 1). Rate 0.06, cap 320. Fixture learner, no ledger, no Brain.
- Positions 1 to 12 on stream B (amendment 4's same-answer problems), each on its own rebuilt stream:
  problems 0 to i-1 carried under `combined` exactly as amendment 4 (solved problems held), then problem i
  taught for at most B presentations.
- Budget B, fixed now (both reviewers): 2 times that seed's fresh `combined` cost on problem i, rounded up
  to whole epochs, at least one epoch. No other budget is tried.
- Solved within B: "not slowed at this budget", no diagnosis.
- Otherwise, at the budget's end: one `capacity_certificate.diagnose(fork, texts, labels)` on a DETACHED
  FORK of the learner (`capacity_certificate._detached_copy`), with a fixed seed where any draw is made,
  the problem's teach-split texts and labels, no grown units, no history texts (reviewer A). The sitting's
  own learner is never touched. Red: the learner's state is bit-identical before and after the diagnosis.
  The kind is recorded: CAPACITY, SEPARABLE, UNRESOLVED, STATE, STATE+CAPACITY or DATA.
- Then the sitting continues on the learner to amendment 4's cap (320), so the eventual cost is measured
  (item 4).
- Built on the PR 44 stack, tests first, committed before it runs. It does not run until the extra-units
  spike count has landed (landed at PR 28 4c864a7: outcome (iv), NOT RESOLVED).

## The reading, fixed now

- NOT READABLE: fewer than 4 diagnosed sittings in all. The record says so; nothing follows.
- SAYS CAPACITY: at least one diagnosed sitting, on either seed, returns CAPACITY or STATE+CAPACITY. The
  sentence names the share of CAPACITY verdicts on problems solved alone by the cap (without any "none is
  needed" label). If EVERY CAPACITY verdict is on a problem solved alone by the cap, the outcome reads "the
  certificate calls slowness capacity", and Part 2(b)'s question becomes whether growth lowers the cost.
  Otherwise Part 2(b) applies as written: the stream-B loop-trigger rung on the ledger path, after G3's
  dated amendment sets beta, with its own amendment text.
- DOES NOT SAY CAPACITY: no diagnosed sitting returns CAPACITY or STATE+CAPACITY. The sentence is the one
  the visibility check picks (above). The rung then becomes problems the bare learner fails, placed on
  stream B's reused words, waiting on G2's repair and the real binding. Not a null under P8.
- Reported beside it, deciding nothing: each CAPACITY verdict with that sitting's eventual cost and B; a 2 x 2
  table of verdict (CAPACITY or STATE+CAPACITY, against any other kind) by solved-by-cap; the count of each
  kind per seed; positions not slowed at B; B per position; the visibility check's two values.
- Nothing else is read. No second budget, no further seed, no position outside 1 to 12.

## Lines carried for Part 2(b) (both reviewers)

- Reviewer A: the extra-units spike count found admitted units inert on one seed and 3 of 4 inert in all.
  Part 2(b)'s text must say how its new units escape the same fate.
- Reviewer B: this screen admits no units, so the silence rule cannot blind it. Wherever a later step does
  admit units, their spike counts on the target problem's teach texts are reported (reviewer A).

## Sample size (P1)

A fixture screen, not a measurement. measured SD: none. effect: one CAPACITY verdict. target: 2 fixture
seeds x 12 positions. looks: one. spending: none. futility: NOT READABLE below 4 diagnosed sittings. cap: 2
seeds.
