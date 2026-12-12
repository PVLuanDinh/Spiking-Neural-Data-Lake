# G10 free-line step look: criteria r1 (Dec 5), written before anything runs

r1 folds reviewers A+B's conditions (confirmed r0 at 506ee593 for build; thresholds 0.5 and 2 accepted).

Row 1 of the order agreed by reviewers A+B after the protected certificate (PR 28 054f838, signed): a
fixture look, deterministic, report only, no fix, on the same 24 sittings (fixture seeds 7 / world 0 and
8900 / world 1, stream B under `combined`, positions 1-12). Fills no rung. Nothing here changes a learner:
every read is a recorder outside the deposit or an LP on a copy; the learner's digest is checked
before and after every read.

## Question

The certificate showed that, with held lines at their current weights, a separating setting exists on the
2 free lines per label on every slowed sitting. Why does the learning rule take 3-18 times fresh to reach
one? Suspected cause (A+B): put-back cancels most of each deposit, so the effective step on the free lines
is tiny beside the weights the witness needs.

## Twin

For each sitting, the FRESH twin is the same problem sat by a fresh `combined` learner (nothing held; idle
lines still put back), as in the screen's fresh cost. Every read below is taken on both the carried sitting
and its fresh twin, by the same code. "Free lines" on a row = lines not in held or idle at that deposit
(for the fresh twin, held is empty).

## Reads, per sitting (carried and fresh)

- W1 witness size: the protected certificate's max-margin witness (`_protected_witness`), its margin, and
  the largest absolute free-line weight in it.
- W2 distance to the nearest witness: an LP minimising the largest change on the free lines from the
  start-of-sitting weights, subject to every item read right with margin at least READER margin_floor x
  scale (the certificate's own floor); reported D (that largest change), the real reader's verdict on that
  setting (accepted or not), and the largest absolute free-line weight at the start.
- S1 step per deposit: a recorder wraps the learner's deposit from outside (after put-back and the
  stabilizers have acted) and reads, for every deposit in the sitting up to its solve or the cap: the local
  step the rule asked for (`learner._last` deltas, lr x d x eligibility) on free lines, on held lines and on
  idle lines; and the net change after the whole deposit on free, held and idle lines.
- S2 summaries: median net free-line step (largest absolute change per deposit); share of the asked step
  (sum of absolute values) that fell on held or idle lines (taken back by put-back); net over asked on the
  free lines (what the stabilizers did to the free step); net held-line change (must be exactly 0.0, else
  the sitting is a CHECK FAILED).
- S3 progress: D re-read after every 8 presentations (on a detached copy); reported as a curve (report
  only).
- Cost (presentations) and fresh cost as in the screen; ratio carried/fresh.

## Reading (written first)

Units, start points and window (fixed now, A+B):

- Distance (W2) and step (S2) are in the same unit: the largest absolute change on one free line.
- W2's start = the sitting's weights at its first presentation: carried for the sitting, fresh-initialised
  for the twin.
- Window: every deposit from the start of the sitting until it is solved or reaches the cap (320
  presentations), the same rule for carried and fresh. "Solved" is the scorer's cost point: deposits made
  during the first `cost` presentations (the extra stable epochs the scorer runs after it are left out).
- The step is read on the sitting's free lines F (lines on some teach text of the problem and not held at
  the sitting's start; the same F for every label). The fresh twin's step is read on the same positions F
  (they carry words of the problem, so they are free there too); the row writes which positions were used
  ("same lines"), and if any position of F is not free in the twin, the median over the twin's free lines
  is used instead and the row says "twin median".

Per sitting, with ratios carried over fresh twin (disjoint labels; A's partition):

- STEP: step ratio <= 0.5 AND distance ratio < 2.
- BOTH: step ratio <= 0.5 AND distance ratio >= 2.
- DISTANCE: step ratio > 0.5 AND distance ratio >= 2.
- NEITHER: step ratio > 0.5 AND distance ratio < 2.

A red checks that every pair of ratios falls in exactly one label. A fresh distance of 0 with a carried
distance above 0 gives distance ratio = infinity; both 0 gives 1.

Reported, deciding nothing (one line each per sitting): predicted cost ratio = distance ratio / step ratio
beside the observed cost ratio (carried cost / fresh cost); and the share of log(observed cost ratio)
explained by log(distance ratio) - log(step ratio), with the remainder. If predicted and observed differ by
more than 2x on most sittings (13 or more of 24), the note says the step-and-distance model does not account
for the cost (a warning before row 2 is drafted). The frozen thresholds decide.

Label over the 24 sittings:

- STEP SIZE IS THE CAUSE: STEP or BOTH on at least 21 of 24, and on those sittings the share of the asked
  step taken back by put-back is reported beside it (it says where the step goes; it decides nothing).
  Opens the drafting of row 2 (one pre-registered learning-side candidate, its own criteria and review).
- STEP SIZE IS NOT THE CAUSE: DISTANCE or NEITHER on at least 21 of 24. Row 2 does not open; row 3
  ("grow when slow") may be drafted as its own row.
- NOT RESOLVED: anything else; counts per sitting reported; nothing opens without the reviewers.
- CHECK FAILED: a read changes the learner's digest, a net change on a put-back line (held or idle at that
  deposit) is not exactly 0.0, or a sitting's cost differs from the screen's: REFUSED, with why.

Stated with any label: W2 is existence of a near setting under a largest-change measure, not a path the rule
can take; S1 is the rule as built at rate 0.06. A STEP label says the step is small beside the fresh
twin's, not that scaling it would close the gap; that is row 2's test.

## Order

Criteria to A+B; build the recorder and the LP with reds (exact-0.0 held change on a planted deposit; the
LP's distance is 0 when the start already reads right with the floor margin; digest unchanged); build sha to
A+B; run once on the 24 sittings; result note; nothing to Luan before A+B sign.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a per-sitting label (ratio thresholds 0.5 and
2, chosen by the author, for the reviewers to confirm). target: the 24 screen sittings. looks: one.
spending: none. futility: NOT RESOLVED when neither share reaches 21. cap: 2 seeds, 24 sittings.

## Build (PR 44 780757f1), not run

step_label, record_deposits, nearest_witness, step_row, step_reading in instruments/g10_shared_weights.py;
CLI `step5 OUT SEED WORLD` and `readstep5 ROWS SCREEN_ROWS` (screen rows =
g10-capacity-screen/rows.jsonl). Reds: every ratio pair in exactly one label; put-back lines exactly 0.0 net
on a planted deposit while the rule asked for change there; W2 distance 0 when the start is a witness;
reading shares, REFUSED on a failed check or a moved cost, model warning at 13 of 24.

Disclosed: the build's own red runs step_row on one of the 24 sittings (seed 7, position 1), and its values
were printed once while building (label DISTANCE there). No threshold, unit or window was changed after.
