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

## 3. Reviewer folds (A and B CONFIRM 0a121553; dated 2026-12-05, before any A/B seed runs)

- **Point 1 (B):** the T3 sign draw is random with respect to what the unit does, so some units have their best
  readout weights clipped toward zero by their sign.
- **Point 3 (common ground of A and B):** the order is kept (fit and prune, then labelling, then the signed
  deposit); the fit's width choice and the adoption prune solve unsigned for the new rows (only inherited rows are
  signed inside fit). Every refit record reports `zero_rows`, the adopted rows that are all-zero after the signed
  re-solve (they stay, silent, until a prune judges them); red: an all-I readout of a non-negative target zeros
  every row and reports it. Signing before the prune (B's preference) would change T3's admission order and is
  not built; it would need its own note.
- **Point 5 (A, B):** "pre-T4" is decided by the blob's format: every T4 blob writes `blob_format = 4`; a format-4
  blob without `beta_signed` on a signed engine is refused (red), and a blob with no format member is pre-T4 and
  projected once. On the live lake, that one-time projection falls under the go the owner already owes for the
  legacy migration (the owner's go plus a brain_lake.bin backup); it is not run on the live brain before then.
- **Point 6, cost (measured, cloud, one thread, seed 4000, 1200 ticks, no slot):** signed run 26.4 s against the
  twin's 8.1 s (3.3x); the signed deposit at adoption peaked at 0.57 s per refit (`sign_solve_s` in each refit
  record); the prune's leave-one-out solves are bounded too and are most of the rest. At millions of units BVLS
  per refit (and per prune candidate) does not scale as is: on piece 2's scale list beside the row walks.
- **Cross-effect (B):** L1c Amendment 5's MET was measured on the unsigned readout; it is re-read once T4 lands, and
  the L1c margin is reported as a secondary readout of T4's A/B.

**Section 2, amended (before any seed runs).** Both arms run with the online readout on (`OnlineReadout("delta")`,
as the live brain). Score, pinned: per seed, the mean held-out accuracy of the LAST 10 trajectory rows (the refit
instrument); each arm's trajectory row count is reported. Secondary: the L1c drifting-chain margin (Amendment 5's
harness) on seeds 4000-4039 for the signed readout, reported only. **Margin:** -0.02 is the builder's proposal,
put to the owner (the coordinator is asking); its noise floor, written beside it: one held-out slice has 60 rows,
so one row's accuracy has a standard error up to sqrt(0.25 / 60) = 0.065, and a mean of 10 slices up to about
0.02 if they were independent (they overlap, so the true floor is between 0.02 and 0.065). The mean d and its
interval go to the owner whatever the verdict. **No A/B seed runs until the owner's line on the margin arrives.**
T4 is added to the T0/T1 fingerprint re-pin owed on the owner's machine.


*Dated 2026-12-05 08:33Z, before any A/B seed runs:* the owner approved the regression line as put ("I approve both
as recommended"): a drop of more than 0.02 in held-out accuracy is a regression that goes to the owner. The margin
of section 2 stands at -0.02 as the owner's value. Runner `tools/t4_sign_ab.py` (code d4b51447), results to
`evidence/t4-ab/ab.jsonl`; the secondary L1c margin for the signed readout to `evidence/t4-ab/l1c-signed.jsonl`
(`tools/l1c_margin_campaign.py`, seeds 4000-4039, reported only). The mean d and its interval go to the owner
whatever the verdict.

## 4. A/B result (2026-12-05 ~08:55Z, code 4a5af214, cloud machine, one thread per run; `evidence/t4-ab/ab.jsonl`)

40 of 40 paired seeds, 0 errors, 60 trajectory rows in every arm. SIGNED mean 0.7380, TWIN mean 0.7401.
**Mean d = -0.0022, SD 0.0105, L = -0.0050, U = +0.0006** (one-sided 95% bounds); minimum detectable difference
0.0041. **Outcome: NO REGRESSION** (L > -0.02, the owner's margin). d ranged -0.037 to +0.018 and was negative on
20 of 40 seeds. **Zero rows:** 179 adopted rows were all-zero after a signed re-solve across the 40 signed runs, on
37 of 40 seeds: the sign does silence units, as section 3 point 1 says, without costing held-out accuracy here.
**Secondary, reported only (`evidence/t4-ab/l1c-signed.jsonl`):** the L1c drifting-chain margin for the SIGNED
readout on seeds 4000-4039: mean +0.245, SD 0.062, L +0.228 (MET by Amendment 5's rule; the unsigned 80-seed
result was +0.197, different seeds).

*Run notes.* The first launch (four workers, 08:35Z) was stopped after 14 minutes having written no row: the
bounded solve's linear algebra ran multi-threaded and four workers oversubscribed the four cores. It was restarted
with one math thread per worker (OMP / OPENBLAS / MKL = 1), which matches the registered "one thread"; seed 4000
was timed once before the restart and gave the identical value (the run is deterministic). After the run the two
runners moved from `tools/` into `readout/online_readout.py` (`sign_ab`, `sign_ab_summary`, `margin_campaign`,
`margin_summary`): P4c's ratchet refuses a new build under tools/. The recorded rows are unchanged, and the
in-tree evidence checks read them through the moved summary steps.


**Dated line 2027-01-02 (reviewers A and B, 2027-01-01; owner G3): REMOVED.** The sign draw was dormant from 2026-12-12
(finding-t4-oracle-1212.md) and its owed design (b) was never written. The flag, the bounded solve and its Gram form, the
signed prune and the A/B runner (`sign_ab`, `sign_ab_summary`) left the code; the recorded rows (t4-ab/) stay. What this
means: a grown percept neuron does NOT obey Dale's rule in its output. Its placement sign is a record that nothing reads.
A growth blob saved under the sign draw (`beta_signed`) is refused by name (`BETA_SIGNED_RETIRED`), never installed.
`tests/oracle_attrib3_win32.py` (its sha is frozen in two evidence texts) still passes `signs=` to `heldout_prune` and
stops with a TypeError on this code; to repeat that measurement, use a commit before the removal.
