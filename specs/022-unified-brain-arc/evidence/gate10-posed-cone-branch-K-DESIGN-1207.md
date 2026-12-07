# Gate 10 branch K: the per-arm reachable cone on the posed path (rank.v0) -- DESIGN r0 (text only)

2026-12-07, G3 (owner of the gate 10 build on PR 23). For reviewers A+B. Nothing built, nothing run.

## 0. Why this row, and why now

- gate10-posed-certificate-DESIGN-1206.md r1 point 6 left the SEPARABLE branch on Part D unreviewed, and point 9
  predicted that the one-hot (line, rank) lift would rarely give a witness on distinct 256-line pool keys. The
  build measured it: every kind UNRESOLVED on ii.xor, ii.twin and c1d (zero units and 3 units). FINDING DECIDED W
  (A+B 02:29Z Dec 6): no certificate-licensed posed growth on rank.v0; the kernel branch waits for the adopted
  reader, with "branch K on rank.v0" as the fallback when rank.v0 stays.
- rank.v0 stays for now: T131's ladder passed, but adoption waits on the tail row (PR 46), and no reader file may
  change before that. So branch K is the next item under W's fallback.
- 2026-12-07 fixture probe (tests/alpha_retention_fixture_probe.py, report-only): on a port Brain every posed
  certificate reads UNRESOLVED with the cone reason for ii.xor, ii.twin, i.S0C0, i.S0C1, i.S1C1, ac1d, aii. So
  no posed problem can ever grow through the certificate, and "grow only if needed" (Luan, Dec 6 19:18Z) has no
  trigger on the posed path. This blocks: PC-B, the port screen, the judged multi-problem rung, the join
  contrast's counted seeds, and retention (a) with certificate growth.

## 1. The question the certificate answers changes (the main decision for A+B)

Today: "no weights at all, under ANY kernel, read these keys right" (lift witness = CAPACITY). Sound, but on
distinct keys it never fires.

Proposed: "no weights THIS learner can reach under ITS OWN rule and kernel read these keys right". This is the
question "grow only if needed" asks: does the existing learner fail because of the rule it has? It is a
narrower claim and must always be labelled "not reachable under this rule and kernel (rank.v0)", never
"inseparable".

## 2. The cone

The Part D reader is built with stack=None. Its drive is v_k(x) = w_k . psp(x), psp(x)_i = exp(-(t_post -
r_i(x)) / tau) for the reader's own rank code r(x) (the posed keys of gate 10: `posed_keys`, reset fork, every
driving unit inside the key). Every deposit of the posed teach path is `_deposit(k, code, d)`, which adds
d * E_k(code) to w_k, with E_k(code) the eligibility row of neuron k for that code (`_eligibility_rows`, the
rule's own eligibility code on a deep copy, never a re-derived formula). So every weight the rule can reach
from the current w0 lies in

    C = { w : w_k = w0_k + sum_x c_k(x) E_k(x),  c_k(x) in S_k(x) },

a sum over the TAUGHT items x (the only codes teaching delivers), with S_k(x) a sign set per arm (section 3).
Masked-out neurons (neuron_mask False) are fixed: c_k = 0.

C is a SUPERSET of what the rule actually reaches (it ignores order, exploration and how often each
deposit can happen). So infeasibility on C is sound for the actual learner; feasibility on C is not a
learnability claim (section 4).

## 3. Sign sets per arm, derived from the code (for build review; any arm not derived is refused)

posed_problem.PosedActor._effect_read_teach, interaction_learning.interact, g5_readout_cells:

- Label-taught arms (RSTDP_D and the label branch of interact): `_deposit(tgt, +1)`, and `_deposit(pred, -1)`
  when the answer was wrong. So c_y(x) >= 0 for the item's label y, c_k(x) <= 0 for k != y.
- RSTDP_BYPASS: one deposit on the answer `pred` with d = PD_OUTCOME = (+1 right, -1 wrong). Right means
  pred = y, so again c_y(x) >= 0 and c_k(x) <= 0 for k != y. The r1 text said "plus or minus, unbounded"; the
  code gives the same sign pattern as label teaching. Correction proposed, red below.
- RSTDP_BRAIN: d = producer.factor = to_signed(lr gain of rpe r - expected), r = +1 right / -1 wrong. If the
  nucleus value `expected` stays in [-1, 1], right gives d >= 0 and wrong gives d <= 0, the same pattern.
  That bound is NOT yet proven from the nucleus code: until it is, RSTDP_BRAIN uses free signs (c unbounded in
  sign), which only makes C larger (CAPACITY harder, still sound).
- RSTDP_BRAIN_SHUF / PRODNEUTER: free signs (shifted labels / neutered producer); report only.
- RSTDP_NOTUNE: no deposit; C = {w0}.
- Composite reader_teach (label_1a, label_1a_margin): one helper, +1 on the target only, never -1. So
  c_y(x) >= 0 and c_k(x) = 0 for k != y. (The composite stays refused by gate 10 Q4 until its own key row;
  listed so the derivation is complete.)

## 4. The three verdicts (k = 0 keys; k > 0 keeps today's DATA / STATE rule)

LP in c-space only: variables c_k(x) (labels x taught items) and a margin m. Constraints, for each item x and
each k != y(x): v_y(x) - v_k(x) >= m, with v linear in c. The number of variables does not depend on the
line count (scale, section 7).

- CAPACITY_IN_CONE (growth licensed): the system with m >= eps is INFEASIBLE over C with NO box on c (so a box
  can never cause it). Accepted only through an exact infeasibility certificate (Farkas multipliers on the
  constraint rows, sign-compatible with S, checked in Fraction arithmetic on the recorded float coefficients),
  the same pattern as the lift witness (LP finds, exact check accepts). Doubled-multiplier red.
- SEPARABLE_IN_CONE (no growth, "grow only if needed" stops here): the LP with a box B on c finds m* >= eps,
  and the weights it gives read every taught item right through the REAL `respond` of a detached copy.
  Wording: "a separator exists inside the rule's reachable cone"; never "the learner will learn it".
- UNRESOLVED otherwise (LP numerics, verification fails, or feasible only below eps). No growth, as today.

eps (Q2): the reader's own decision margin. Proposed eps = 1e-9 x max |psp| (the READER tol scaled), with the
gap (0, eps) reported, never read as either kind.

Order inside `diagnose_posed`: k > 0 rule first (unchanged), then the lift witness (CAPACITY, kept: it is the
stronger claim), then branch K. The log names the branch and the arm's sign set.

## 5. What the loop does with it

- `GrowthLoop` (bound adapter): CAPACITY_IN_CONE is treated as CAPACITY for the admission decision, with the
  licence label carried on every admission row ("cone", arm, eps). SEPARABLE_IN_CONE stops growth like
  SEPARABLE: after A_max attempts it ends LEARNING_RULE_DEFICIT (point 6 lifts for branch K only once A+B
  confirm the sign derivation).
- No admission on this licence until the OWED held-silence check at admission (gate 10 folds, A, blocking)
  is built: a licensed unit must be silent on every turn of every held episode.
- After an admission the keys are recomputed (`posed_stale`), never reused.

## 6. Reds (written before the build, own commit)

1. Planted CAPACITY_IN_CONE: a 2-label, 4-item key set whose eligibility rows make the cone infeasible (XOR
   on psp with a shared eligibility shape); exact certificate accepted; a doubled multiplier fails.
2. Planted SEPARABLE_IN_CONE: twin on the same keys; respond on the detached copy reads all items right.
3. Box independence: the infeasibility certificate is checked with no box; a planted case infeasible only
   under the box reads UNRESOLVED, not CAPACITY_IN_CONE.
4. Sign-set mutant per arm: flipping BYPASS to free signs turns a planted CAPACITY_IN_CONE into SEPARABLE (the
   derivation matters, so it is pinned); RSTDP_BRAIN reads with free signs until its bound is proven.
5. Masked neuron fixed: a masked neuron's c is 0 (planted case where unmasking separates).
6. Chat path byte-identical (`diagnose` digests before/after on the existing fixtures).
7. Lift CAPACITY still first: a key set with a lift witness reads CAPACITY with path "lift".
8. The superset claim: on a planted run, every weight the real teach path reaches over 40 epochs lies in C
   (residual of the least-squares fit of w - w0 onto the E rows with the sign set <= 1e-9).
9. Existing pins that move, by dated line: test_gate10_posed_certificate.py:47 and :51 (UNRESOLVED with
   PART_D_CONE) move to the branch K kinds; nothing else.

## 7. Scale line

c-space has labels x items variables (36 at 9 labels x 4 items, 288 at 32 items), independent of lines.
Building E and psp is O(labels x items x n_lines), once per decision. So the LP itself stays small at
millions of lines; the dense row build is the cost and is measured at 256 and 2,048 lines at build
(fixtures), with the refusal above the measured width kept (gate 10 point 8). Taught items grow per problem,
not with the brain.

## 8. Pre-data prediction (fixtures, report only after build)

Under the label sign set, ii.twin and i.S0C0 read SEPARABLE_IN_CONE; ii.xor reads CAPACITY_IN_CONE on the
constructed parts only if the late-ranked lines (the only lines psp weighs, point 9) carry no XOR-separating
pattern; I do not predict which. c1d and i.S0C1: no prediction. The reading is reported per problem with the
LP sizes and times, never used as a claim.

## 9. Earlier posed results that relied on a certificate verdict (A+B ask)

Checked: which earlier results used `diagnose_posed` (the posed certificate) or read a Part D kind.
- gate 10 build kinds table (Dec 6): all UNRESOLVED, reported as UNRESOLVED. Correct.
- Bound-adapter loop tests (test_one_grower_t6b, test_certificate_reads_the_posed_code): planted kinds;
  UNRESOLVED ends UNRESOLVED (growth_loop terminal map: LEARNING_RULE_DEFICIT only on SEPARABLE). Correct.
- Join-contrast A3 screen and pilot attempts 2-3: certificate on the CHAT learner, relabelled Dec 6
  (d0aeb7c1); i.S0C1 INELIGIBLE there was the adapter's item check. Not a posed verdict.
- N-A / N-B testbeds, cause A, S0/S1: arm path (chat-learner certificate); 51 lift runs UNRESOLVED -> idled to
  A_MAX, reported as such. Not posed.
- G10 composition probes (PR 28): their own LPs on witness codes, not `diagnose_posed`.
- Alpha route rows (b), path, feed path, margin, (c), ablation, free check: no certificate read (composite
  refused by gate 10 Q4).
- No result found that reads UNRESOLVED as CAPACITY or SEPARABLE. The one place it could happen is a band
  loop (band-keyed stop maps an unread band to UNRESOLVED, fail-closed), which no posed run used.

## 10. Questions for A+B

- Q1. Accept the changed question (section 1) and its label?
- Q2. eps as proposed, with the gap reported?
- Q3. RSTDP_BRAIN: free signs until the nucleus bound is proven (recommended), or prove it first?
- Q4. Branch K is rank.v0-specific; at reader adoption it is re-derived for the adopted reader (named owed
  dependency, as the lift rules are). Confirm.
