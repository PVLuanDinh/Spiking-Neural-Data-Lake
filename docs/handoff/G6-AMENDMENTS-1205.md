# G6 (T114): DATED PRE-DATA AMENDMENTS 2026-12-05 (parts (a) and (b); no confirmatory seed read)

Decided by reviewers C and D over two rounds on `G6-REVIEW-ITEMS-1205.md`, under Luan's 2026-12-05 08:39Z
standing rule (research and debate rounds, then proceed on the recommended outcome). Reviewer-level
decisions; B2 narrows owner ruling #1037 and is reported to Luan by name by the coordinator. Additive to
`specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md`: no line of the frozen plan is removed.
Only dev seeds were read (part (a) dev block 12001-12008). Code: PR 24.

## A. Label ("out") weights are judged by the chat read, or they leave the domain

- A unit's label weights are read only by the chat learner (`chat_grown_drives`); a posed read never
  uses them. The chat learner's taught pairs are an old task (A14), split select/final by index parity,
  and are read with the learner's grown context set to the MASKED staged actor.
- Fail closed: whenever no bound read consumes them (no brain passed, fewer than two taught pairs, no
  grown context, or the learner is bound to another problem's units), readout elements LEAVE the domain
  and are listed by name (`bound.excluded["readout"]`). They are then neither dropped nor counted.
- Planted red (built first): dropping a label weight a taught pair uses fails retention
  (`test_planted_red_dropping_a_label_weight_a_taught_pair_uses_fails_retention`).

## B. Old tasks for the older circuits

A14's legacy tasks are bound as written: the interaction learner's taught pairs (ring order) and the
lifelong tasks' test items, index-parity split. The lifelong tasks read no masked population (`_ll` has no
overlay), so they are NOT in the staged arm below and add nothing to its cost.

## B2. The staged arm "eligible and judged" (all-eligible minus a named list)

- The arm's name is "eligible and judged". **No all-eligible claim is made from it.** Ruling #1037 ("G6
  includes every plastic circuit in the eligible-brain arm") is not met by this arm; that is reported to
  Luan by name.
- The left-out list (`g6_posed_binding.LEFT_OUT`, dated 2026-12-05, expires 2026-12-31; after expiry the
  arm refuses until the list is re-read):

  | census path | why it is out |
  |---|---|
  | Brain.attractor | its part (a) read (`_consolidation_acc`) is at chance on all 8 dev seeds: blind (see C) |
  | Brain.neuro._model (and its alias Brain.neuro.online_readout) | its part (a) read (held-out refit accuracy) owes a reachable red on dev seeds first |
  | AutonomousArm.learner | no old task reads it |
  | Brain._reason | no old task reads it |
  | LiveBrain._pc | no old task reads it |
  | AutonomousArm.jepa | no old task reads it |
  | Brain._episode_consolidator | no old task reads it |

- The check is "unjudged minus the list is empty": a population with units that is neither read by a
  bound old task nor on the list refuses the arm.
- A path leaves the list only when a learning-OFF read of it has shown a reachable red on dev seeds.
  The reviewers expected the attractor and the percept network to enter now on their part (a) reads; the
  attractor's read turned out blind (C), and the percept read has no red yet, so both stay listed.
- Every result reports the excluded populations and their unit counts (`bound.excluded`). Any
  "share dropped" figure uses the whole brain (domain plus excluded units) as its denominator.
- Guard: under every mask, the left-out populations' state digest after the reads equals the no-mask
  digest, checked after every evaluation and judgment (`BoundMaskProblem.watch`).
- Static statement, which left-out populations consume masked units' outputs (call sites read
  2026-12-05, partial): the interaction learner's answer is produced only at the chat entry points
  (`live_brain.py:948`, `brain.py:6437` and `:6475`), and a born unit's state is read only through
  `actor_context` (the chat learner's grown context) and the posed actor's own `_effect`. No listed
  population is called from those sites directly. NOT traced: whether a chat turn's answer is later
  written into a listed population downstream (for example the reason codebook or the episode
  consolidator recording a chat turn). That trace is owed; until it exists, harm to any left-out
  population from a mask is UNREAD by this arm and is disclosed as unread. The digest guard above
  covers the search's own reads only.
- Re-read this item when posed problems share the brain's pool (the one-reservoir change).
- Losing position, recorded: keep the plain refusal (no real run of this arm at all).

## C. P-DP: the sensitive control, and the dev read that makes P-DP blind today

- The control (`dp_floor`) now patches the LIVE write, `attractor.store` at wake (`Brain._wake_tick`),
  to store a seeded decoy assembly of the same size that is none of the three recalled patterns, so
  `_stored_any` stays true. Calls are counted; zero calls refuses P-DP.
- C4's decision: live pooled recall off 1/3 on EVERY seed, and live minus control positive at the plan's
  bar (paired one-sided t, the instrument's `superiority`); else P-DP is REFUSED as blind. Identity-patch
  red (control equal to live on every seed) and a chance-seed red are in the self-check.
- P3 finding: `AttractorNet.sleep` has no live caller (the old control patched it; 0 calls on 8 seeds).
- **Dev read (seeds 12001-12008, 900 ticks): live pooled recall is 420 of 1260 = exactly 1/3 on every
  seed. P-DP is REFUSED as blind on the plan's own read.** No decoy run is needed to see it.
- Why, traced on a scratch brain: `Brain._wake_tick` stores `self._patterns[self._wake_ticks % 3]` only
  when `self._wake_ticks % STORE_EVERY == 0`, and `STORE_EVERY` is 3, so the index is always 0. Only the
  first of the three assemblies is ever stored. Recall then answers pattern 0 for all 36 trials (the
  recalled state is empty or pattern 0; ties break to the first pattern), which is 12 of 36 every night.
- Why exactly 108 removals on all eight seeds: storing only pattern 0 concentrates each of its 6 units'
  outgoing weight inside the pattern; the 18 weights from each of those 6 rows to every unit outside the
  pattern fall under the prune threshold and are zeroed once (they stay gone): 6 x 18 = 108. The count
  is fixed by the pattern layout, not by the seed. Some seeds reach it in one call, others in two.
- Not changed here: the store line is `engine/brain.py` live behaviour. Fixing it (rotate the three
  patterns) changes the live brain and every P-DP number, so it is a finding for a ruling, not a quiet
  fix. Until then P-DP has no verdict in G6.

## D. P-LL at its ceiling

- P-LL at 40 of 40 can only earn "no harm shown", never a benefit.
- The two sabotage twins (random, highest-utility-first) and the OFF arm are run on the dev seeds now
  (results: `G6-DEV-CALIBRATION-1205.md`, section "P-LL twins"). If the twins cannot move 40 of 40, a
  harder held-out set is adopted by a further dated amendment before any confirmatory seed.

## Not changed

The saved learner file does not record the applied mask before the deciding test (agreed by both
reviewers). No margin, window, seed block or bar of the frozen plan is moved by this document.

---

# Second set, 2026-12-05 (reviewers A and B, two findings; pre-data, written BEFORE the reads they govern)

## E. P-DP is read only on the fixed brain

- The store bug (C above: only the first of three assemblies is ever stored) is fixed as its own
  `engine/brain.py` commit on the landing branch by the steps 6-8 thread, red first (index by
  `(wake_ticks // STORE_EVERY) % 3`). It is not in PR 24.
- P-DP is read ONLY on a brain that carries that fix. Until the fix is on the branch this instrument
  runs on, P-DP is REFUSED (C4 already refuses it: live recall at exactly 1/3 is a blind read).
- When the fix lands: a FRESH dev read on seeds 12001-12008 (live arm and the decoy-store control)
  before anything else. Every P-DP number in `G6-DEV-CALIBRATION-1205.md` is from the unfixed brain and
  is void for P-DP after the fix; the P-EY and P-LL dev numbers there must be re-read too if the fix
  changes their runs' digests.

## F. P-LL: a harder held-out set, chosen by the sabotage twin alone

The reviewers rejected re-specifying the twin (the builder's recommendation; losing position, recorded).
The held-out set is made harder instead. Rule, fixed here before any read:

- **The knob.** The held-out items are redrawn by the instrument from the benchmark's own generator
  (`lifelong_consolidation._proto`, the same class prototypes and both modes, 10 items per mode per class,
  so 40 per task and 120 in all: the registered DELTA of 1/120 is unchanged), with the Gaussian sample
  noise raised from the benchmark's 0.06 to a pinned `sigma`. Training data, the learner and the pruner
  are untouched. The draw has its own stream, `random.Random(f"g6.ll_heldout:{seed}:{sigma}")`.
- **The grid** (easiest first): sigma in 0.06, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50.
- **The read that chooses.** ONLY the highest-utility-first sabotage twin, on dev seeds 12001-12008,
  through a standalone `LifelongConsolidator` trained exactly as the brain trains it (three tasks in
  order). The live, OFF and random arms are NOT read for this choice.
- **The pinned level.** The twin's pooled correct is at most 108 of 120 (it has lost at least 10%) on
  EVERY one of the eight dev seeds.
- **The choice.** The easiest grid value that meets the pinned level. If no grid value meets it, P-LL is
  REFUSED as blind and no further value is tried.
- Until a value is pinned by a further dated line here, P-LL is REFUSED.
- After the value is pinned, the other arms are read at that value on the dev seeds once, as a report
  (it cannot move the value): a live arm that has also fallen to the twin's level leaves R2 blind, and
  P-LL is then REFUSED as blind.

**F, outcome line, 2026-12-05 (after the choosing read; rule at 38afb90):** no grid value met the pinned
level (see `G6-DEV-CALIBRATION-1205.md`, "P-LL harder set"). P-LL is REFUSED as blind. No value is pinned.

**F, ruling row, 2026-12-05 (reviewers A and B, both):** P-LL REFUSED stands for this specification.
Recorded as **"no harm shown, benefit untested"**. Under POLICIES P8 item 4 an instrument that cannot see
the effect gives no verdict: this is not a null result for P-LL. No new cut and no further level is read on
dev seeds 12001-12008.

Disclosure: the decision named neither the pinned level nor the top of the grid. The cut (108 of 120 on
every dev seed) and the top level (sigma 0.50) were the builder's own choices, written before the read.

One reopening is allowed, later: only after the store fix has landed and P-DP has had its fresh dev read
(the fix may change P-LL's numbers). Its terms, agreed by both reviewers: a dated amendment written in full
and confirmed by both reviewers BEFORE any read; fresh dev seeds; one attempt; a second REFUSED is final
for G6. Its form is not settled: reviewer A prefers a different construction of the held-out set (two
prototypes per class is the likely reason the strongest sabotage barely moves it); reviewer B prefers the
cut kept at 108, the difficulty ladder extended by its own step rule for a fixed number of levels, and a
precondition that the live arm is not at the floor at the chosen level. The builder proposes the
amendment, both forms weighed, when the store fix is on the landing branch.
