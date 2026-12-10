# R2 amendment A12 -- FROZEN 2026-12-09 (reviewers A and B accepted v3 at 39c8b552e; pre-rerun; no fresh-seed data read)

FROZEN 2026-12-09 by the accepted ruling (coordinator relay 04:37Z). v3 adds the three-role replay result (below) to v2, which folded the reconciled A+B ruling
(relayed 2026-12-09 00:11Z). Amends 2.3 (R2-c3, R2-c7) and the stamp.

## A12.1 R2-c3 precondition for the structural reds (O_cursor, O_rw)
- A seed whose structural-ON twin (`twin_rw`) reports zero pruned and zero regenerated over every night of the window reads
  INVALID for O_cursor and O_rw (the c7 INVALID pattern). It is never a fired red and never a not-fired red.
- Floor: a P2 block needs at least 6 of 8 valid seeds for O_cursor/O_rw. Each block claims 2 reserve seeds up front in SEEDS.md.
  An INVALID seed is replaced by the next reserve in order. More than 2 invalid seeds means the block reads UNREAD /
  instrument finding, never a pass on fewer seeds.
- Report per block: the vacuity rate (INVALID seeds over seeds drawn) and the move counts per valid seed (pruned,
  regenerated per night). Disclosed limit: coverage is thin, about one move per valid seed (7 of 8 spent seeds moved exactly
  one slot, night 0, turnover 0.002).
- Two reds built before any rerun: A12-R1, a sign-stable substrate (no weight crosses zero) must read INVALID for O_cursor, and
  a mutant precondition that ignores the move count must read RED. A12-R2, a planted rewire (one live weight forced across
  zero before the night) must give >= 1 move and a non-empty O_cursor attribution, and with the cursor carrier neutered the
  attribution must differ.

## A12.2 R2-c7 precondition only
- A seed whose twin refit scores 1.0 at the minimum model (seed 15061: prior [20, 2, 1.0], twin [40, 2, 1.0]) reads INVALID
  for the positive control by a stated precondition. It is measurable and fixed before data. Replacement from reserves, same floor
  rule as A12.1 (P3: at least 6 of 8 valid, 2 reserves, more than 2 invalid = UNREAD).
- The stronger perturbation is NOT in A12. It stays an owed option and returns to both reviewers only if saturation proves
  common. Gate for it (A): the replay confirms saturation, and applied report-only to all 8 spent P3 states it moves W or beta on
  every seed. Then it replaces K1g_POS for all seeds (never alongside it): one seeded label permutation, redrawn until it differs
  from the original, no flipped fraction. If the replay shows another cause, c7 goes back to the reviewers.

## A12.3 Stamp
`platform_key()` stamps `sys.platform` with the pin rule's key names (win32, linux); the literal "cloud" is removed. An unknown
platform fails (raises). Old records stay unchanged, with a NOTES line. New red: an aggregate run with a `--platform` that
mismatches the records' stamp must refuse. Lands with a battery.

## A12.4 Reruns
Fresh seeds (blocks plus 2 reserves each) are claimed in SEEDS.md only after the freeze. None of 15040-15047, 15060-15067 is reused.
The old blocks stay spent: P2 RED, P3 NOT MET, 15061 INVALID by the pre-registered rule. The live restart cannot cite R2 until a
valid P2 and P3 exist.

## Replay result (2026-12-09, report-only, tree cd5745e11, win32, real tier, under HEAVY-RUN.lock)
Three roles of seed 15061 (pre_K1g0, twin_K1g, K1g_POS) rerun through `run_seed(roles=...)`, record in
`docs/handoff/r2-machine-counted-1208/replay-15061/`. Result: the replay is bit-deterministic against the counted run. W equal and beta equal between
twin and POS; both trajectories [[20, 2, 1.0], [40, 2, 1.0]], identical to the recorded rows. Together with the offline holdout probe
(single-class held-out slice, identical train and held-out index sets under the rotation, on 15061 only) this confirms
saturation as the cause: no other cause appeared. It does not run the stronger perturbation (that stays owed, A's gate).

## Frozen c7 wording (reviewers A and B, 2026-12-09)
The precondition stays the score test: a seed whose twin refit scores 1.0 at the minimum model reads INVALID for the positive control.
The single-class held-out slice is the DISCLOSED MECHANISM, not a swapped-in test. B's addition: the cause-as-test (single-class
held-out slice from `marginal_holdout` on the twin's buffer) is recorded as a REPORT-ONLY per-seed flag, so any future INVALID seed
says which route it took. A's note: the half-rotation can be an identity whenever the held-out slice is single-class, which is why
the stronger perturbation stays owed.

## A12.5 Rerun ranges, the reserve rule, spent seeds (2026-12-09; ranges only, frozen A12.1-A12.4 untouched)
Dated amendment. It changes no bar and no precondition of A12.1-A12.4; it fixes seed ranges and the handling of INVALID seeds. Where A12.1 and A12.2 say a floor of 6 of 8 valid seeds with replacement by reserve, this section is the operative rule: 8 valid seeds on every bar, reached by the reserve rule below.
- Ranges: P2 block 15100-15107, reserves 15108-15109. P3 block 15110-15117, reserves 15118-15119. Each block is 8 seeds plus 2
  reserves, run in that order. At most 2 replacements per block. P1 and the dev block are unchanged.
- Reserve rule. A reserve seed RUNS only when some bar has fewer than 8 valid seeds among the seeds run so far. Once a reserve has run it COUNTS FOR
  EVERY BAR (c1, c2, every red, the planted rows, c6, c7, c8, FAILWRITE), not only for the bar that needed it.
  A bar's valid seeds: for O_cursor and O_rw, the seeds with a structural move (A12.1); for P3's c7, the seeds whose positive control is
  neither saturated nor incomplete (A12.2); for every other bar, the seeds not INVALID by the existing rules.
  After both reserves have run, any bar still under 8 valid seeds makes the block verdict UNREAD (the bars read UNREAD). A deficit that
  the reserves left cannot fill (more than 2) is UNREAD without running them. `reserves_needed(per_seed, seeds)` returns 0, 1 or 2, or
  3 for "more than 2: UNREAD", and `verdict` never reads a partial block: with fewer than 8 valid seeds on a bar and a reserve still to run it
  raises "not read: needs reserve".
- An INVALID seed stays in the record. It is excluded only from the bars where it is INVALID. The existing total-invalid rule (a seed INVALID by the
  existing rules, such as an incomplete arm, still reads NOT MET) is unchanged for seeds that remain counted.
- Spent seeds. 15020-15027, 15030-15037, 15040-15047, 15050-15057 and 15060-15067 were each read once and are in `SPENT_SEEDS`. The old P2/P3 reserve
  lists (15030-15037 for P2, 15050-15057 for P3) were the Dec 7 cloud blocks, spent, not reserves. They are removed from the execution ranges.
  The execution path (`run_seed`, `run_campaign`, `run_process`, `run_failwrite`) refuses any spent seed with an error that names it. Reading recorded
  data (`verdict`, `seed_comparisons`) is unaffected (`check_seeds(..., reading=True)`), so the old P2 RED, P3 NOT MET and 15061 INVALID records stay readable.
  P1's reserve list 15020-15027 is the counted P1 block and leaves the execution range for the same reason; P1's 15010-15017 is unchanged.
- Semantics. Recorded decision: B's semantics with A's reserve rule: an INVALID seed excludes itself only from the bars where it is INVALID, and a
  reserve counts for all bars. A's semantics (a reserve replaces an INVALID seed outright, the INVALID seed leaving the record) is recorded as the
  losing position.
- Attribution rule (deviation 2, A12.1): "a fire with no fault latch must have non-empty attribution" stays conditional on the arm having no latch of its
  own. Two tests fire by the arm's own latch and broke when it was unconditional: test_cursor_completed_step_intended_mismatch_still_fires and
  test_r3_omission_fault_provenance[mismatch-O_cursor]. Two reds added: the arm's OWN latch with empty attribution counts as FIRED; a FOREIGN latch
  (probe not attributed, or a foreign exception) with empty attribution reads NOT FIRED. Each has a mutant that must read differently.

### A12.5 follow-up (2026-12-09, reviewers A and B, binding): block identity and the refusal of spent seeds
Appended; the A12.5 text above stands.
- The old semantics stay only for reads already recorded. The dev block, P1 15010-15017 and 15020-15027, P2 15030-15037 and 15040-15047, and P3 15050-15057 and 15060-15067 are registered in `BLOCKS` with semantics "recorded" (no reserve rule). Re-reading the recorded P1 PASS, P2 RED and P3 NOT MET blocks gives their recorded `verdict.json` fields byte for byte. "recorded" never licenses execution; that is `PART_SEEDS` and `SPENT_SEEDS`.
- The reserve rule is keyed to block identity, not seed arithmetic. `BLOCKS` holds each block's seeds, its reserves and a `semantics` tag; `verdict` and `reserves_needed` take the rule from the entry the seeds belong to (`_block_entry`). P2 15100-15109 (8 + reserves 15108-15109) and P3 15110-15119 are tagged "A12.5". A block added after A12.5 is registered with that tag.
- Unmarked blocks fail closed. A block with no registry entry, seeds spanning two blocks, or an entry with no tag or an unknown tag raises ValueError naming the seeds or block; no read falls back to a rule. Readable-but-unregistered seeds (15038-15039, 15058-15059; never run) fail closed in `verdict` for the same reason.
- Execute-refusal in every part. Any attempt to EXECUTE a spent seed (15020-15027 included) raises ValueError naming it, in whichever part R2_CONFIRMATORY_GO names, before the licence is consulted: `check_seeds(reading=False)`, `run_seed`, `run_campaign`, `run_process`, `run_failwrite` and the driver's run path. Only `check_seeds(reading=True)` reads spent data.

## A12.6 R2-c7 stronger positive control: K1g_PERM (2026-12-09, reviewers A and B, binding)
Appended; every section above stands, and no spent verdict is relabelled. Source: Reviewer B's A12.6 spec as adopted by Reviewer A, plus one line of scope (below).
- Why. The A12.2 rerun shows saturation (the twin's refit scores 1.0 at the minimum model) is common on the real tier: 1 of 8, then 3 of 10 (15061; 15111, 15115, 15119). On two of the three the held-out slice holds more than one class, so the half-rotation of K1g_POS cannot be identity-safe in general. The half-rotation fails for a structural reason: when the prior model already scores 1.0 on the slice the refit scores, the refit has nothing to earn and keeps W and beta whatever the training labels are. A larger label change does not cure that; the control must remove the headroom problem by construction. c7's buffer half (buf_x, buf_y, cats) is compared on every seed, saturated or not; what a saturated seed could not show is only "a buffer change reaches the next refit's model".
- Role. New P3 role K1g_PERM replaces K1g_POS for every block tagged "A12.6" and never runs alongside it in one block (`P3_ROLES_A126`). Spent records keep the K1g_POS name and their recorded reading.
- Perturbation. ONE seeded whole-label permutation of `_buf_y` (training rows and held-out rows), taken at the boundary K1g_POS uses, after `before` is snapshotted. Its RNG is its own stream, keyed (seed, "K1g_PERM"), and consumes no draw of any other stream (red). No flipped fraction.
- Headroom by construction. Redraw, up to 64 draws, until both hold: (a) the permuted list differs from the original; (b) the prior model (the pre-refit `_model`) scores below 1.0 on the held-out slice the engine's own `refit_holdout` / `marginal_holdout` pick from the PERMUTED labels, by the refit's own scoring (`NGSNN.predict`, then the mean of `pred == y`; the slice helper `_refit_slice` repeats `_refit`'s early-return conditions and calls the same two functions, and a test pins its score to the engine's own closed-gate row). A labelling after which the refit would return early is never headroom; a run with no prior model has everything to earn. Only pre-refit state is read; no outcome of any refit is looked at. The record carries the draw count, the permutation and the prior's held-out score after the permutation.
- Named INVALID reasons, in place of the A12.2 score test for K1g_PERM seeds: K1G_PERM_ONE_CLASS (the whole buffer holds one class, so every permutation is an identity) and K1G_PERM_NO_HEADROOM (64 draws without (a) and (b)). An INVALID K1g_PERM seed leaves `_buf_y` untouched, reads no refit, and is neither a fire nor a miss. Twin saturation (`_saturated`) and the single-class held-out flag (`_heldout_single_class`) stay as REPORT-ONLY per-seed fields and are never verdict inputs.
- The control fires when K1g_PERM's next-refit W or beta differs from the twin's, as today.
- Floor and reserves are the A12.5 rule, unchanged: a block tagged "A12.6" reads 8 valid seeds on every bar, at most 2 reserves, UNREAD beyond; the K1g_PERM INVALID reasons stand where A12.5 had the saturation reason for the c7 bar. If a fresh block still reads UNREAD on this control, c7 goes back to both reviewers; there is no third strengthening without a new round.
- Scope of the claim (Reviewer A, added line, verbatim): "K1g_PERM is a coarse control: a whole-buffer relabelling shows the comparison detects a gross change in the grower's data reaching the next refit, not a subtle one. c7's sensitivity claim is scoped to that."
- Registry. `SEMANTICS` gains "A12.6" (a P3 tag only: another part's entry with it raises). An aggregate or read over spent records reads K1g_POS under the recorded semantics, byte for byte; a block tagged "A12.6" REFUSES a K1g_POS record (ValueError naming it), and a recorded or "A12.5" block refuses a K1g_PERM record. A record from before this amendment carries no `positive_control_role` and is K1g_POS's. No block is registered under "A12.6" by this commit: the fresh P3 block is claimed in SEEDS.md only after the A12.6 freeze, the build sha and the replay gate below, by a one-line registry entry with 8 seeds plus 2 reserves (none of 15060-15067 or 15110-15119 reused), tagged "A12.6". The claim stays "same platform" (win32 key) and still needs the machine-counted run before any live statement.
- Gate before any fresh seed is claimed (A's gate, widened by B). Report-only replay of K1g_PERM on all 18 spent P3 states, 15060-15067 and 15110-15119, at the build sha. These are the baseline the relay names: NOT MET, then UNREAD. Every seed not INVALID by the two named reasons must move W or beta, including the saturated 15061, 15111, 15115 and 15119; at most 1 INVALID across the 18. A valid seed that does not move goes back to both reviewers (the mechanism is not the headroom gate); more INVALID than one goes back to both reviewers (the construction is wrong for this tier). No third strengthening without a new round. None of these reads relabels a spent verdict.
- Carried position (Reviewer B's: carried in the joint ruling). No score-test precondition (A12.2) is kept beside the two named reasons as a second INVALID route: with headroom built in, a saturated twin is exactly the case the control must now read, and keeping the old test would leave the ~30% vacuity in place.
- Reds (same commit as the code, tests/test_r2_a126.py): a multi-class held-out slice with a prior scoring 1.0 (the 15115 and 15119 shape, built with labels of period n/2 so the half-rotation is the identity): the half-rotation leaves W and beta equal and K1g_PERM moves them; a single-class held-out slice with a perfect prior whose permutations have headroom: K1g_PERM moves W or beta (on the toy engine the half-rotation also moves them there, so no vacuity of the rotation is claimed for that fixture, and the record-level fixture carries the saturated-twin reading); the 15061 shape (a one-row minority class, a prior answering the majority everywhere) reads K1G_PERM_NO_HEADROOM by name with the buffer untouched; a one-class buffer reads K1G_PERM_ONE_CLASS by name, never a fire or a miss; 64 draws without headroom read K1G_PERM_NO_HEADROOM; a mutant that skips the headroom redraw keeps a first permutation on which the prior still scores 1.0; the search run without applying its permutation leaves W and beta equal to the twin's; the same seed gives a byte-identical permutation and draw count, and the global `random` and torch streams are untouched; scoring the prior moves nothing of the model; an "A12.6" block reads the reserve rule (`reserves_needed` and `verdict` alike) and refuses a K1g_POS record, while the recorded and "A12.5" blocks keep K1g_POS; `seed_comparisons` finds a seed's block from the registry, so the campaign driver needs no change.

### A12.6 addendum (2026-12-10, reviewers A and B, joint wording, binding): K1G_PERM_HOLDOUT_DEGENERATE

- Rule (joint wording). A buffer is DEGENERATE if fewer than 2 classes have at least 2 rows. That is exactly when `marginal_holdout` cannot build a two-class held-out slice. The check is made from the class counts BEFORE any draw or refit (a permutation keeps the counts, so one read decides every draw). Order: a one-class buffer stays K1G_PERM_ONE_CLASS; a buffer that is otherwise degenerate is K1G_PERM_HOLDOUT_DEGENERATE: zero draws, `_buf_y` untouched, no refit read, counted INVALID and covered by the reserves; every other buffer goes through the normal draw, so K1G_PERM_NO_HEADROOM can only arise on a non-degenerate buffer.
- What it is. A named data reason, not a third strengthening: the control, its RNG, its 64-draw redraw and its headroom condition are unchanged. Under A12.6 semantics HOLDOUT_DEGENERATE is a named INVALID reason for R2-c7 only; the floor and the reserves are unchanged (8 valid seeds, 2 reserves, UNREAD beyond that). The verdict reports the degenerate share per block as a report-only field, `positive_control_precondition.degenerate_share` ("k of n"), on A12.6 blocks only; a recorded or A12.5 reading is unchanged.
- Gate replaced. The replay gate's "at most 1 INVALID across the 18" becomes "INVALID only for named data reasons, and NO_HEADROOM counted only on non-degenerate buffers". Re-read under that rule from the recorded pre-refit buffers (no brain process re-run), the 18-state replay reads 16 valid and 16 moved, 2 HOLDOUT_DEGENERATE (15061, 15111), 0 NO_HEADROOM: the gate is met.
- Exact-check evidence (Reviewer B's check, every placement, no sampling, on the real pre-refit buffer of the replay, identical to the counted-run buffer). 15061: class counts 34 + 1, 35 rows, 11 held-out rows (`refit_holdout(35)`); 15111: class counts 34 + 1 (the one minority row at index 0), 35 rows, 11 held-out rows. On each seed all 35 placements of the minority label that keep the class counts were enumerated through the engine's own `refit_holdout` / `marginal_holdout`: 35 of 35 give a single-class held-out slice (0 two-class); this count needs no model. (A prior scored on all 35 slices read 1.0 on every one, but the pre-refit model is not recorded, so that score used the twin's post-refit model as a stand-in.) Why: `marginal_holdout` gives a class with fewer than 2 rows quota 0 (it has nothing to hold out and still learn from), so the held-out slice is majority rows wherever the minority row sits. The pick reads the labels, recency within each class and n only, never x.
- Degenerate share on the real tier, a data fact: 2 of 18 spent P3 states (about 11%).
- Reserves. The fresh P3 block keeps 2 reserves. Needing more than 2 at about 11% degenerate is unlikely: with p = 0.11 and 10 seeds, P(3 or more degenerate) = 1 - sum_{k=0..2} C(10,k) 0.11^k 0.89^(10-k) = 0.0884 (exactly 0.08844349615162612). The fresh block is claimed only after both reviewers confirm the freeze of this addendum.
- Reds (same commit, tests/test_r2_a126.py): a 34 + 1 buffer is named HOLDOUT_DEGENERATE with zero draws (the 15061 shape, which A12.6 as built read as NO_HEADROOM after 64 draws); 30 + 3 + 1 + 1, 30 + 4 + 1, 31 + 2 + 2 and 2 + 2 + 31 are NOT degenerate, the engine's slice holds two classes, and they go through the normal draw; a one-class buffer stays ONE_CLASS ahead of the degenerate rule; the over-broad mutant ("any class with fewer than 2 rows") fails the 30 + 3 + 1 + 1 red; with every prior score forced to 1.0, a sweep of every class-count vector of 2 to 4 classes over 12 and 35 rows reads HOLDOUT_DEGENERATE (zero draws) on every degenerate vector and NO_HEADROOM only on non-degenerate ones; an A12.6 block with one HOLDOUT_DEGENERATE seed pulls one reserve and reads PASS with `degenerate_share` "1 of 9", three read UNREAD. Disclosed: the 38 + 1 + 1 fixtures on which A12.6 as built found headroom are now HOLDOUT_DEGENERATE by the rule, and a 60-seed sweep of non-degenerate 36 + 2 + 2 toy buffers found no fixture needing a redraw, so the redraw red now forces the first score to 1.0 and reads the real prior after it.
- Owed separately (Reviewer B's row, not part of c7). The grower's own held-out pick can be single-class: on such a buffer the refit scores 1.0 trivially and cannot learn the minority class. Owed as its own row, for the reviewers to judge; this addendum names the data case for the positive control only and changes nothing in `marginal_holdout` or the grower.
- Block registered 2026-12-10: P3 15120-15127 + reserves 15128-15129, semantics A12.6; risk of UNREAD from degenerate buffers 0.0884 at p=0.11 (0.0906 at the observed 2/18); an UNREAD from degenerate buffers returns to A and B as a data fact.
