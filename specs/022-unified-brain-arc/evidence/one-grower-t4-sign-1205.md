# One-grower T4: Dale sign enforced on the live path (design D, C3) -- build note and pre-data A/B plan

Dated 2026-12-05, draft PR 23 (UNCERTIFIED). Design: docs/handoff/ONE-GROWER-DESIGN-1016.md (PR 21) row T4 and
"Sign (D, C1-C6)" C3: "T4 makes the readout solve sign-constrained (E rows >= 0, I rows <= 0) and runs
`_check_unit` at commit and restore. This changes the fingerprint, so it is measured, never assumed."
Owner, 2026-12-05 08:22Z: build as much as possible, no batteries until one final battery (BATTERY-OWED-PR23.md).

## 1. Readings the design does not fix (builder's choices, for reviewers A and B; reversible)

1. **Sign source.** Each active row's sign is its T3 label's Dale sign, already carried in the engine's placement
   `(depth, layer, sign)`, aligned with `_unit_ids` by `admit_percept`. Nothing new is drawn.
2. **The constrained solve.** `NGSNN._solve_beta` keeps its activity-dependent ridge objective and adds bounds:
   row j of beta is >= 0 for an E unit (+1), <= 0 for an I unit (-1), free for a row with no sign yet (a fit's new
   candidate before labelling). Exact solve per output column: bounded least squares (scipy `lsq_linear`, BVLS) on
   the augmented system [S; sqrt(diag gamma)] beta_c = [Y_c; 0]. With no signed row it is the closed form,
   unchanged.
3. **Where it binds.** The model carries `signs` (one per row; 0 = unsigned). Inside `fit`, inherited rows keep
   their signs and new candidates are free (they have no label yet, and fit's held-out width choice stays as it
   was). At adoption, after `admit_percept` labels the survivors, the readout is re-solved on the refit's training
   rows with every row signed (the DEPOSIT), and every row is checked on its side (`_check_unit`'s rule) before
   scoring. The prune and the T5 commit call `_solve_beta`, so they solve under the signs too; the signs follow
   the prune's survivor mask.
4. **Every other deposit.** The online readout's delta step (L1c) projects each signed row back to its side after
   the step (clip; a non-finite value is refused by the existing rule, never clipped). The decoupled instrument
   beta is a copy of the adopted (signed) beta.
5. **Restore.** A blob written by T4 carries `beta_signed`; on restore every row is checked and a violation is
   REFUSED (fail closed, like the guards). A blob from before T4 has an unconstrained beta: it is PROJECTED once to
   its signs at restore (disclosed migration; the next refit re-solves it properly). Restore refusing every old
   blob would close growth on every existing brain.
6. **Scale.** BVLS is iterative where the closed form was one solve; at the active cap (l_max = n_tr < 1000) and
   a handful of outputs this is small, but it is a per-refit cost to measure at millions of units (piece 2's list).

## 2. Pre-data A/B (design row T4: "Held-out accuracy vs T1, paired seeds. A regression goes to the owner")

Not run until both reviewers read this section. Arms: SIGNED (T4) and its unconstrained twin (`signs` forced to 0,
same code otherwise), same journaled stream. Harness: `SyntheticPerceptStream(seed)` driven 1200 ticks through a
`NeurogenesisSelfImprove(seed, device="cpu")` with no slot; per seed, score = mean held-out accuracy over the
engine's trajectory rows (the refit instrument). Seeds 4000-4039 (N = 40, never run by this measurement), paired.
Statistic: paired difference d = SIGNED - TWIN; L / U = mean d -+ t(0.95, 39) SD / sqrt(40).
- **NO REGRESSION** if L > -0.02 (a 2-point non-inferiority margin, builder's proposal for the reviewers).
- **REGRESSION** if U < 0 and L <= -0.02: goes to the owner (P4d requires the sign; no silent drop).
- **INCONCLUSIVE** otherwise (or if (1.645 + 0.842) SD / sqrt(40) > 0.02: underpowered); reported to the owner.
All 40 pairs reported. An erroring seed is a miss for SIGNED (d = -1), never dropped.
