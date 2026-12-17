# G10 capacity family, PC-A why-look: CRITERIA (r1, 2026-12-06)

Status: r0 (PR 28 252da20b) arms A0-A3 confirmed by A+B; r1 adds arm A4, the amendment-rule line and A's
mismatch note (A+B ruled M, relayed 02:13Z). Criteria only. REPORT ONLY: no label here passes or fails anything, and nothing is claimed.
Nothing runs before both confirm these criteria and the build sha. UNCERTIFIED. Asked for by A+B after the
signed BLIND reading (g10-capacity-bare-fails-RESULT-2026-12-06.md, PR 28 ca3de0a6 / 241589c4).

## What it reads

Why PC-A missed on 16 of 32 (seed 8900, w1) ids and passed on all 32 (seed 7, w0) ids. Five arms per
(seed, id). Every arm starts from its own fresh `build(seed, "combined")` learner, so no arm sees another.

- **A0 static witness.** The id's witness units, built exactly as in the run (`capacity_family.witness` on this
  seed's fresh learner, silent on the world's other served ids and on filler), installed through `direct_admit`
  with outputs held. Then ONE validation read with learning off and NO teaching pass. Does the witness work on
  the testbed reader at all?
- **A1 as run.** The run's PC-A (admission, one teaching pass with learning on, one epoch-end validation read).
  Recorded per item: whether a unit fires on it (covered), its margin before admission, after admission and
  after the pass, and whether it flipped (right after admission, wrong after the pass).
- **A2 full cover.** One unit per item, all 4 items, whatever the fresh learner reads: the same LP and the same
  planting rule (`_plant_outputs`), then the same learning-on pass and read.
- **A3 pass with learning off.** As A1, but the pass's teaching calls do nothing (the pass's reads still run).
  This separates "learning moved it" from anything the read itself does.

- **A4 margin rule (r1; A+B ruled M).** One unit per item as in A2, planted so that every item's admitted
  margin is at least 0.1 x the largest absolute drive on that item before admission (0.1 fixed and pre-written;
  `_plant_outputs` scales its margin by the same largest drive). The same learning-on pass and read. A red
  checks the bound is met on every item (within 1e-6 relative: the LP plants it exactly); otherwise the arm
  reports "no planting meets the margin". Report only.

Margin of an item = the drive of its label minus the largest drive of any other response, with the grown
drives included (the same sum `_argmax_label` takes). A positive margin reads right.

**Mismatch note (A, r1).** `item_margin` scores the bare probe text, while the validation read presents
episodes. A cap episode is a single probe turn (taught_problems' `gen` kind; a red pins it), so the two score the
same text. Should a margin of the wrong sign appear on an item that reads right (or the reverse), it is reported
as a mismatch and not interpreted.

## Fixed before the look

- Pairs: the exposed fixture pairs (7, w0) and (8900, w1) only. Every served id of both families (64 pairs;
  this covers the 16 failing ones). The bare-fails command keeps refusing a re-run. The look has its own
  command (`whylook`) and its own rows file
  (specs/022-unified-brain-arc/evidence/g10-capacity-pca-why-look/rows.jsonl), and refuses a pair it has already
  written.
- The learner, cap, read and pass are as in the run (criteria r1). Build sha named in the run note before
  launch.
- Ran once. Nothing in these rows changes the BLIND reading or is read again as PC-A.

## Pre-written expectations (the builder's, from code, before any look)

1. The planting rule gives each unit the smallest non-negative outputs that make its target right, with a
   margin of 1e-6 x the largest absolute drive on that target (`_plant_outputs`). So after admission the
   covered items sit just above zero, and one deposit with learning on can flip any of them. If this holds, A1's
   flipped items are covered items with tiny post-admission margins, and seed 7 passing is the luck of the pass's
   direction.
2. A2 caveat: on an item the fresh learner already reads right, the smallest outputs that make it right are
   zero, so A2's extra units may carry zero outputs and add nothing. Then A2 equals A1 on those items. If so,
   "full cover" alone cannot be tested without a margin choice, and that choice is A+B's (it is not built here).
3. A3 should equal A0 (reads are pure inference: no plasticity, no RNG). A difference is an instrument finding.

## What each pattern would suggest (for A+B's amendment; nothing decided here)

- A0 clean, A1 fails, A2 passes: the amendment changes PC-A's construction to full cover (A+B's expected read).
- A0 clean, A1 and A2 both fail, flips on covered items with tiny margins: the planted margin is the cause. The
  amendment needs a margin rule (or a learning-off read), which is A+B's choice.
- A0 fails anywhere: the witness does not work on the testbed reader even statically. That is a construction
  finding before any amendment.
- A3 differs from A0: the read path is not pure. That is an instrument fault, reported first.

## The later PC-A amendment (r1, A+B)

Its margin rule may differ from A4's 0.1 only with a reason written from A1's measured deposit sizes (how far
the one learning-on pass moves each item's margin). The amendment runs once, on FRESH fixture seeds (from the
coordinator), never on 7 or 8900.

## Reported per (seed, id)

Each arm's solved flag (the r1 one-read rule), its wrong presentations, the unit count and each unit's
outputs, and per item: covered, the margins at each stage, flipped. Counts are summed per seed and family.

## Sample size (P1)

A fixture look, not a measurement. Measured SD: none. Effect: none tested; report only. Target: every served id of
both families on the two exposed fixture pairs (64 (seed, id) pairs, five arms each). Looks: one. Spending:
none. Futility: none (report only; the amendment is decided by A+B on what it shows). Cap: the two exposed
fixture pairs.
