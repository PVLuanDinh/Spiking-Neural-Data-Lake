# G10 cumulative part-off read: criteria r1 (Dec 5), written before anything runs

Agreed by reviewers A+B after the stabilizer attribution (PR 28 c84c3ddf, signed NOT RESOLVED). Report only,
deterministic, the same 24 sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under `combined`,
positions 1-12). Fills no rung. Unlike the attribution (marginal, per deposit), each arm here runs the whole
sitting with one change from its first presentation, so the parts' carried state (E/I controller,
consolidation hidden variables, release resources) acts all through.

r1 folds A+B's decisions Z1 (arms) and Z2 (opening bar, amended by both). Losing positions: arms, A's ei+cons
only, B's triple only with no pairs; bar, Z2 without the PARTIAL door (both reviewers' fallback), A2 and B2 as
first written.

## Arms

Every arm starts from the same carried state: the stream's learner after problems 0..i-1. Each carried arm
re-runs the stream from the start (deterministic) and changes the part in place just before sitting i. The
learner's closures cannot be deep-copied, so no copy is taken. A red checks that every arm's digest at the
start of sitting i is the same. The fresh twin runs the same arms from a fresh `combined`
learner.

- FULL: as built.
- ei.off: the E/I trim's operation skipped for this sitting only.
- ei.reset: the E/I controller's state set at the sitting's start to a fresh learner's initial state, then
  running as built. This is the one named exception to "stored state untouched". It isolates the controller
  state built over earlier problems. In the fresh twin it equals FULL (a red).
- short.off: the short-term release gain's operation skipped for this sitting only (gain 1.0).
- cons.off: the Benna-Fusi consolidation's operation skipped for this sitting only.
- ei+cons.off and all3.off (ei, short, cons off together): report-only ceilings. They can open drafting
  only if no single arm qualifies at the level being read (below).

"Off" changes no stored state; the part's state is not advanced during the sitting. The carried learner the
stream continues with is never one of these copies.

## Held fixed

Carried start state, problem, seed and episode order, put-back and protection (`combined`), reader and scorer,
cap 320 presentations, solve rule (the scorer's stable-run rule with the future-split confirming read). Held
lines' net change exactly 0.0 on every arm. The digest at the start of sitting i is the same in every arm.

## Measured per sitting and arm

- Cost to solve (presentations; the cap if unsolved) and whether this problem is solved.
- Excess over the fresh twin's FULL cost: cost - fresh FULL cost.
- Earlier solved items lost: at the sitting's end (`lost_end`) and at the worst epoch (`worst_epoch_loss_solved`
  over the stream up to i; earlier sittings are identical across arms, so a difference from FULL falls in
  sitting i).
- Reported beside: the same reads for the fresh twin's arms.

## Never-forget limits (written in the criteria)

- cons.off may show only within-sitting speed and loss. It is never recorded as "consolidation can be
  weakened or dropped".
- Any row 2 touching consolidation needs a forward retention read on the shared-weights stream first, and it
  ranks behind an E/I-based fix.
- An arm that loses an earlier solved item is reported as losing. Its speed is never read alone.

## Reading (Z2)

Per sitting, for an arm X (carried) against the fresh twin:

- cost rule: carried X cost <= 2 x fresh FULL cost.
- half rule: carried X excess <= 0.5 x carried FULL excess, where excess = carried cost - fresh FULL cost
  (when FULL's excess is <= 0, the half rule holds if X's excess is <= 0).
- fresh check (author's reading of "no fresh-arm speed-up of the same size", for A+B to confirm): the share
  by which X cuts the fresh twin's cost, (fresh FULL - fresh X) / fresh FULL, is below half the share by which
  it cuts the carried cost, (carried FULL - carried X) / carried FULL. Otherwise X is a general speed-up, not
  a carried-specific one, and the sitting does not count. An arm that slows the fresh twin (negative fresh
  cut) counts as specific (A+B, confirmed with this reading).
- zero-lost rule: lost_end = 0 and worst-epoch loss = 0, on EVERY one of the 24 sittings.

Arm levels:

- ROUTE: cost rule AND fresh check on at least 21 of 24, and the zero-lost rule on all 24.
- PARTIAL: half rule AND fresh check on at least 21 of 24, and the zero-lost rule on all 24.

Label, read in this order:

1. ROUTE X: the first single arm at ROUTE in the order ei.reset, ei.off, short.off, cons.off (ei.reset
   preferred over ei.off; consolidation ranks last by the never-forget limits). If no single arm is at ROUTE,
   the first joint arm at ROUTE (ei+cons.off, then all3.off): row 2 addresses the interaction jointly. Row 2
   may be drafted on X.
2. PARTIAL X (only if nothing is at ROUTE): the same order, singles before joints. A LIMITED row 2 may be
   drafted. Its claim is "lowers the cost, step half", never "route". Row 3 (the distance half) may be
   drafted alongside (drafting runs nothing).
3. NONE: nothing reaches PARTIAL. Row 3 may be drafted, and "the step half is not explained by these parts"
   is recorded as a finding.

CHECK FAILED (REFUSED, with why): the carried learner's digest changes; a held line moves on any arm; FULL's
cost differs from the screen's carried cost; the digest at the start of sitting i differs between arms; or
ei.reset differs from FULL in the fresh twin.

## Reds (before any run)

FULL reproduces the screen's carried cost on a planted sitting. Each off-arm skips its part (the part's state
is unchanged after the sitting) and touches nothing else. ei.reset equals a fresh learner's E/I state at the
start, and equals FULL in the fresh twin. Held lines exactly 0.0. The digest at the start of sitting i is the
same in every arm. The label rule on planted rows (order, joint-only-if-no-single, zero-lost on all 24, fresh
check).

## Order

Criteria r1 to A+B; build with reds; build sha; run
once; result note; nothing to Luan before A+B sign. Any change that reaches the live chat learner is Luan's own
yes.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: per-arm cost and loss against FULL and fresh
(ROUTE at 2x fresh, PARTIAL at half the excess). target: the 24 screen sittings. looks: one. spending: none. futility: NONE when no arm reaches PARTIAL. cap: 2 seeds, 24
sittings.

## Build (PR 44 f22e99b8), not run

part_off_arm, cumulative_row, cumulative_reading in instruments/g10_shared_weights.py; CLI `cum5 OUT SEED
WORLD` and `readcum5 ROWS SCREEN_ROWS` (screen rows = g10-capacity-screen/rows.jsonl). Every arm re-runs the
stream and changes the part in place before sitting i; the fresh twin runs the same arms. All reds pass.

Found while building, and how the check handles it: `put_back` captured the consolidation object at build
and writes the current weight of every line it puts back into that object's reference weights (`_prev`),
even while consolidation is off. This is the fixture's write, not consolidation advancing. The "part
unmoved" check for consolidation therefore leaves `_prev` out, and each row counts those writes
(`cons_prev_writes`). Every other field of the off part must be unchanged. State digests are content-only
(object identity and lock handles are not compared). The build's red runs the already-exposed sitting (seed
7, position 1) for three arms; only check fields were printed.

## Folds before the run (A+B, confirmed for run)

Reds added (PR 44 c88cb4b8): (1) slowing the fresh twin counts as specific; (2) static: the only sites touching
a Benna-Fusi cascade's `_prev` are consolidation's own (`consolidate` computes with it; `__init__`, `_ensure`,
`relax`, `adopt_structural` set it) and the testbed's put-back write and digest/check reads; (3) with cons
off, consolidation's step count over the sitting is 0, and start weights plus the recorded deposit changes
give the end weights (1e-12); (4) ei.reset changes only the E/I controller's state fields `_ctrl` and `_t`,
and leaves every weight and every other part's state identical.

Lead for the note, deciding nothing (A): in FULL, put-back's write into `cons._prev` makes consolidation see
each put-back restore as its new baseline, so it is told that put-back's undoing is not a change. That may
be intended or a fixture artefact; any row 2 that touches consolidation names it.
