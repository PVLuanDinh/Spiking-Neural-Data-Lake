# Reviewer B: R2-c7 stronger positive control, proposed dated amendment A12.6 (for agreement with A), 2026-12-09 ~23:55Z
Read directly at tree 6b816d7de: replay_hydration.py (run_percept, _next_refit, percept_equal, c7_seed, _saturated, _heldout_single_class),
r2-amendment-A12-DRAFT-2026-12-08.md (A12.2, the replay result, the frozen c7 wording) and r2-diagnostics-15043-15061-2026-12-08.md.
From the relay only: the P2 rerun 15100-15107 PASS; the P3 rerun 15110-15119 UNREAD (saturated 15111, 15115, 15119; single-class held-out on 15111 only).

## P2 rerun: CONFIRMED from the relay
PASS on 15100-15107. Every seed moved, so the A12.1 precondition did its job, and no reserve was used.

## What the P3 rerun shows
Saturation, meaning the twin's refit scores 1.0 at the minimum model, is common on the real tier: 1 of 8, then 3 of 10.
On two of the three seeds the held-out slice has more than one class, so A's half-rotation cannot be identity-safe in general.
The half-rotation fails for a structural reason. When the prior model already scores 1.0 on the held-out slice, the refit has nothing to earn, so it keeps W and beta whatever the training labels are. Any perturbation that leaves the prior perfect on the slice the refit scores will stay vacuous, however strong. The stronger control therefore has to remove that headroom problem by construction. Making the label change larger is not enough.
Note: c7's buffer half (buf_x/buf_y/cats) is still compared on every seed, saturated or not. The blind part on a saturated seed is only "a buffer change reaches the next refit's model".

## Proposed A12.6 (replaces K1g_POS for every new seed; never run alongside it)
1. New role K1g_PERM. Spent records keep the K1g_POS name and their recorded reading; nothing is relabelled.
2. Perturbation:
   - One seeded permutation of the whole buf_y (training rows and held-out rows), taken at the same boundary point K1g_POS uses, after `before` is snapshotted.
   - The RNG is its own stream keyed (seed, "K1g_PERM"). It consumes no draw of any other stream (red).
   - No flipped fraction (A's form).
3. Headroom by construction. Redraw, up to 64 draws, until both hold:
   (a) the permuted list differs from the original;
   (b) the prior model (the twin's pre-refit `_model`) scores below 1.0 on the held-out slice that the engine's own refit_holdout/marginal_holdout pick from the PERMUTED labels, using the same scoring function the refit uses (red: the function is the refit's, not a copy).
   Only pre-refit state is read. No outcome of any refit is looked at.
4. Named INVALID reasons, which replace the A12.2 score test for K1g_PERM seeds:
   - K1G_PERM_ONE_CLASS: the whole buffer holds one class, so every permutation is an identity.
   - K1G_PERM_NO_HEADROOM: 64 draws without (a) and (b).
   Twin saturation (`_saturated`) and the single-class held-out flag stay as REPORT-ONLY per-seed fields.
5. The control fires when K1g_PERM's next-refit W or beta differs from the twin's, as today. Record the permutation draw count and the prior's held-out score after the permutation.
6. Floor and reserves are unchanged (A12.5): 8 valid seeds on every bar via the reserve rule; more INVALID than the reserves cover reads UNREAD. If a fresh block still reads UNREAD on this control, c7 goes back to both reviewers. There is no third strengthening without a new round.

## Gate before any fresh seed is claimed (A's gate, widened)
Report-only replay of K1g_PERM on all 18 spent P3 states, 15060-15067 and 15110-15119, at the build sha. These are the baseline the relay names: NOT MET, then UNREAD.
It must move W or beta on every seed not INVALID by item 4, including the saturated 15061, 15111, 15115 and 15119. It must give at most one INVALID by item 4 across the 18.
- Any valid seed that does not move: back to both reviewers (the mechanism is not the headroom gate).
- More INVALID than that: the construction is wrong for this tier; back to reviewers.
None of these reads relabels a spent verdict.

## Reds (same commit as the code)
- Planted saturated fixture (prior scores 1.0 on a single-class held-out slice): the old half-rotation leaves W/beta equal, and K1g_PERM moves them.
- Same fixture with a multi-class held-out slice (the 15115/15119 shape): same result.
- One-class buffer: K1G_PERM_ONE_CLASS by name, never a fire or a miss.
- Determinism: the same seed gives a byte-identical permutation and draw count. The other streams' draws are unchanged with K1g_PERM on and off.
- An aggregate over spent records reads K1g_POS under its recorded semantics. An aggregate over a block tagged A12.6 refuses a K1g_POS record (fails closed).

## Fresh P3 block
Claimed in SEEDS.md only after the A12.6 freeze, the build sha and the replay gate. It is tagged with semantics "A12.6" in the block registry, with 8 seeds plus 2 reserves, and none of 15060-15067 or 15110-15119 is reused.
The claim stays "same platform" (win32 key) and still needs the machine counted run before any live statement.

## Open with A
Whether to carry the score-test precondition (A12.2) beside item 4 as a second INVALID route. B says no: with headroom built in, a saturated twin is exactly the case the control must now read. Keeping the old test would leave the ~30% vacuity in place.
