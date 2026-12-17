# REVIEW A confirm pass, PREREG-RIW r1 DRAFT a2 (read-only; nothing run)

**CONFIRM. 0 blocking items.**

1. **a1 item 1, stopping rule [A4-a1]: RESOLVED.** s6 now has three rules:
   - Stop at the first look where every family cell is decided on P, and, where P passes, on A.
   - Futility counts only at a look whose mde is at or below the claimed effect.
   - Anything undecided at 3 n0 is INCONCLUSIVE.
   That satisfies P1 amendment item 2. "Decided on A" takes its meaning from s4, where A is INCONCLUSIVE when its mde
   exceeds DELTA_ATTR.
2. **a1 item 2, IDENTITY red [A5-a1]: RESOLVED.** The stub is now scaled by sqrt(N / N_IN), which undoes the probe's
   width-scaled L4, and it fires on the pilot mean, below DELTA_POOL / 2. The red is now reachable for the right
   reason and is not a near-certain false stop.
3. **Advisories: FOLDED.** Seed 9599 outputs are limited to run seconds and the leak stub's gain. The N 2048 -> 1024
   fallback now moves LIN-EXP, the NULL-RECORD's N and the 10x re-test base. The effect is justified as one
   noise-floor margin (r5's 0.0196).

New lines: one device is fixed for the whole row (s10). This adds no blocking problem.

Ready for the freeze by sha before the pilot, once reviewer B confirms.
