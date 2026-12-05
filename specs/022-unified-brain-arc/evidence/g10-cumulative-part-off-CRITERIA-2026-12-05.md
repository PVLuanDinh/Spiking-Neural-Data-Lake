# G10 cumulative part-off read: criteria r0 DRAFT (Dec 5), written before anything runs

Agreed by reviewers A+B after the stabilizer attribution (PR 28 c84c3ddf, signed NOT RESOLVED). Report only,
deterministic, the same 24 sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under `combined`,
positions 1-12). Fills no rung. Unlike the attribution (marginal, per deposit), each arm here runs the whole
sitting with one change from its first presentation, so the parts' carried state (E/I controller,
consolidation hidden variables, release resources) acts all through.

PLACEHOLDERS still in A+B's second round, passed by the coordinator before any build: [JOINT ARMS: ei+cons?
all three?] and [BAR that opens drafting of row 2].

## Arms

Every arm starts from the same carried state: the stream's learner after problems 0..i-1. Each carried arm
sits problem i on its own detached copy of that state, with the instrument's switches rebuilt on the copy so
that put-back and protection act on the copy only. The fresh twin runs the same arms from a fresh `combined`
learner.

- FULL: as built.
- ei.off: the E/I trim's operation skipped for this sitting only.
- ei.reset: the E/I controller's state set at the sitting's start to a fresh learner's initial state, then
  running as built. This is the one named exception to "stored state untouched". It isolates the controller
  state built over earlier problems. In the fresh twin it equals FULL (a red).
- short.off: the short-term release gain's operation skipped for this sitting only (gain 1.0).
- cons.off: the Benna-Fusi consolidation's operation skipped for this sitting only.
- [JOINT ARMS: placeholder.]

"Off" changes no stored state; the part's state is not advanced during the sitting. The carried learner the
stream continues with is never one of these copies.

## Held fixed

Carried start state, problem, seed and episode order, put-back and protection (`combined`), reader and scorer,
cap 320 presentations, solve rule (the scorer's stable-run rule with the future-split confirming read). Held
lines' net change exactly 0.0 on every arm. A copy's digest is checked: the carried learner's digest is the
same before and after all arms of a sitting.

## Measured per sitting and arm

- Cost to solve (presentations; the cap if unsolved) and whether this problem is solved.
- Excess over the fresh twin's FULL cost: cost - fresh FULL cost.
- Earlier solved items lost: at the sitting's end, and at its worst epoch (the testbed's `lost_end` and
  worst-epoch count over every item solved on problems 0..i-1).
- Reported beside: the same reads for the fresh twin's arms.

## Never-forget limits (written in the criteria)

- cons.off may show only within-sitting speed and loss. It is never recorded as "consolidation can be
  weakened or dropped".
- Any row 2 touching consolidation needs a forward retention read on the shared-weights stream first, and it
  ranks behind an E/I-based fix.
- An arm that loses an earlier solved item is reported as losing. Its speed is never read alone.

## Reading

[BAR: placeholder; the coordinator passes A+B's agreed bar. Nothing is built before it.]

CHECK FAILED (REFUSED, with why): the carried learner's digest changes; a held line moves on any arm; FULL's
cost differs from the screen's carried cost; or ei.reset differs from FULL in the fresh twin.

## Reds (before any run)

FULL on its copy reproduces the screen's carried cost on a planted sitting. Each off-arm skips its part (the
part's state is unchanged after the sitting) and touches nothing else. ei.reset equals a fresh learner's E/I
state at the start, and equals FULL in the fresh twin. Held lines exactly 0.0. The carried learner's digest is
unchanged across all arms.

## Order

Placeholders filled by A+B through the coordinator; criteria r1 to A+B; build with reds; build sha; run
once; result note; nothing to Luan before A+B sign. Any change that reaches the live chat learner is Luan's own
yes.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: per-arm cost and loss against FULL and fresh
(bar pending). target: the 24 screen sittings. looks: one. spending: none. futility: [BAR]. cap: 2 seeds, 24
sittings.
