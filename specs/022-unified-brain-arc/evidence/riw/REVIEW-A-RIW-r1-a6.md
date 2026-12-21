# REVIEW A, PREREG-RIW r1 DRAFT a6 (read-only; nothing run; DEVCHECKS-9599.md read)

**CONFIRM: 0 blocking items, 3 advisory.**

## (1) Dev checks

They support reading A, and the draft handles them correctly.
- The four probe sub-seeds spread over a range of 0.085 (SD about 0.04), which covers the a4 gaps.
- The norm-matched, paired IDENTITY gain is -0.010.
- They are disclosed only, and they change no bar, arm or REF.

## (2) Leak-amp selection rule

Sound for a calibration of a planted red. It is not a decision bar.
- The grid is fixed, the pick is mechanical (smallest amp whose gain, and the next larger amp's gain, are both
  >= 0.04), it runs on the dev seed only, and the row stops if no amp qualifies.
- So no amp is picked by judgment, and the rule was written before the extension sweep was read.
- The 1e-6 floor control is the right way to show the paired-difference noise.

**Residual risk (ADVISORY):** selecting at a threshold on one seed whose paired noise is about 0.01-0.02 has a
winner's-curse pull. The chosen amp's true gain is likely below 0.04. The fire bar of 0.02 leaves room for that, so
it does not block.
*Fix (optional):* run the floor control at every cell, not only (64, 256). The 2048 cells and (700, 256) have
different paired noise, and each pick should sit beside its own floor.

## (3) Sample-size branches

Valid.
- Taking (700, 256) out of the n0 calculation is right: its REF shares no probe draw, so its SD (about 0.04+) would
  inflate n0 for the paired cells.
- Deciding it at the same looks, with INCONCLUSIVE when its mde exceeds the effect, is P8 amendment item 4 applied
  correctly.
- The UNREACHABLE-n branch (no confirmatory campaign, the owner decides) matches P1 amendment items 1-2. It is better
  than running an underpowered campaign.

**ADVISORY, the interaction with the stop rule:** s6 stops only when *every* family cell is decided on P. An
underpowered (700, 256) will usually stay undecided, so the campaign will in practice always run to 3 n0. That is
valid and unambiguous, but it is a cost.
*Fix, pick one:*
- Write "STOP counts the paired cells; (700, 256) is read at whatever look the paired cells stop". Do this before
  the freeze, not later.
- Or state that the cap is the expected end, and plan s10's cost on it. At n0 30 that is about 9.6 days, just under
  the 10-day rule.

**ADVISORY, set expectations in writing:** given the unpaired SD, say in s4 that (700, 256) is expected to read
INCONCLUSIVE. Nobody should then read that outcome as a reservoir null; s4's "a fail there says nothing" already
points this way.

## (4) Cost rule

Applied as written: the pilot is about 21 wall-hours, under 24, so N 2048 stays. The (700, 2048) red cost is
extrapolated and disclosed.

No new blocking problem. Ready for the freeze by sha once reviewer B confirms.
