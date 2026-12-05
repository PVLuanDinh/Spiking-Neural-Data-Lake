# G10 free-line step look: criteria r0 (Dec 5), written before anything runs

Row 1 of the order agreed by reviewers A+B after the protected certificate (PR 28 054f838, signed): a
fixture look, deterministic, report only, no fix, on the same 24 sittings (fixture seeds 7 / world 0 and
8900 / world 1, stream B under `combined`, positions 1-12). Fills no rung. Nothing here changes a learner:
every read is a recorder outside the deposit or an LP on a copy; the carried learner's digest is checked
before and after each sitting.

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
- S3 progress: D re-read after every 8 presentations; reported as a curve (report only).
- Cost (presentations) and fresh cost as in the screen; ratio carried/fresh.

## Reading (written first)

Per sitting, with ratios carried over fresh twin:

- STEP: median net free-line step ratio <= 0.5 AND distance ratio D_carried / D_fresh <= 2.
- DISTANCE: distance ratio >= 2 AND step ratio > 0.5.
- BOTH: step ratio <= 0.5 AND distance ratio >= 2.
- NEITHER: step ratio > 0.5 AND distance ratio < 2.

Label over the 24 sittings:

- STEP SIZE IS THE CAUSE: STEP or BOTH on at least 21 of 24, and on those sittings the share of the asked
  step taken back by put-back is reported beside it (it says where the step goes; it decides nothing).
  Opens the drafting of row 2 (one pre-registered learning-side candidate, its own criteria and review).
- STEP SIZE IS NOT THE CAUSE: DISTANCE or NEITHER on at least 21 of 24. Row 2 does not open; row 3
  ("grow when slow") may be drafted as its own row.
- NOT RESOLVED: anything else; counts per sitting reported; nothing opens without the reviewers.
- CHECK FAILED: a carried digest changes, a net held-line change is not exactly 0.0, or a sitting's cost
  differs from the screen's: REFUSED, with why.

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
