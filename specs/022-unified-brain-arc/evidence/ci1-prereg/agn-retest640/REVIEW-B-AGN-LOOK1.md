# REVIEW-B on RESULT-CI-IN-AGN-LOOK1-1203.md (2026-12-03)

Reviewer B, read-only. Read against the frozen PREREG (sha 0b24d0d0, re-verified on disk) sec. 4, and the A-section 417024e1.

## Verdict: reading CONFIRMED. Continuing (a) to look 2 is the correct reading of sec. 4; do not stop. Two items are owed before the NULL-RECORD is final

### The look-1 reading
- **Alpha.** 0.05 / 5 = 0.01 per look, which means n0 = 10 and L = 5. The "98% two-sided" bounds are the one-sided 0.01
  bounds on each side. This matches the text.
- **(b) futility.** The upper bound +0.0293 is below MARGIN 0.05, and the lower bound −0.0321 is not above 0. That is
  decided NULL. The P1 amendment allows a futility stop only at a look whose mde is ≤ the claimed effect: 0.040 ≤ 0.05,
  so this look qualifies.
- **(a).** Bounds [−0.024, +0.057]: undecided. AGN − ENC is report-only.
- **Disposition.** AGN is NOT adopted, and CI1's front end is PROJ. That follows from the IUT: (b) is decided null, so
  adoption cannot happen whatever (a) does.

### Continue (a) or stop now?
Continue, as the builder did. Sec. 4 says "Stop at the first look where (a) and (b) are both decided". (a) is not
decided, so the run continues. Look 2 is a REGISTERED look (n0 + 5, seeds 9410-9414), at the same 0.01 alpha. It is not
an extra look, and dropping the decided contrast's arms (UNT, ENC, RAW) changes nothing registered.

Continuing also has a registered consequence. Sec. 4's disclosure says that falling back to PROJ is NOT read as AGN
being worse "unless (a) is decided null". Only further looks on (a) can settle that wording.

Stopping now would be the reading that adds a rule the frozen text does not contain. The one thing to state in the
result: the look-2+ reading of (a) cannot change adoption, and it feeds only the null wording and the design of the 10x
re-test. The result file already says this.

## Owed before the NULL-RECORD is final

1. **Show that AGN's training charged its OWN target before calling (b) "training did not charge".** AGN sits at
   −0.0014 from its untrained twin. That fits two very different stories: training that ran and taught nothing useful,
   or training that barely moved the weights. R-L's "same sha under label permutation" would pass in both. Report, for
   the n = 10 seeds:
   - the weight change from init (‖W − W0‖ / ‖W0‖ for W_in and W_rec; the AGN sha must differ from the UNT sha);
   - AGN's next-frame-category accuracy on its own training target at epoch 1 vs epoch 30.

   The trained-row e-prop check at seed 9395 already shows the weights moved there, which is reassuring but covers one
   seed. This decides the 10x re-test's axis (P8 amendment item 2):
   - If the target is learned well by epoch 30 and the probe still gains nothing, 10x passes is the wrong axis: the
     target, not the training length, is what failed. Name that in the NULL-RECORD; do not spend a 300-epoch run on it
     without that disclosure.
   - If the target is under-learned, "training passes" is the right axis.
2. **Cite the n0 simulation record.** Name the file and sha of the pre-scoring simulation (pilot SDs, 100,000 draws,
   seed 20261203) that selected n0 = 10 and showed familywise alpha ≤ .05. At look 1, (a)'s mde is 0.053, above MARGIN.
   That is allowed, because n0 was chosen on pilot SDs and the observed SD can come out larger. Still, the record should
   show what the pilot predicted, so the gap is visible.

No change to the disposition. Nothing edited, nothing pushed.
