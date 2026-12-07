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

## 11. r1 (2026-12-07 ~05:15Z): A+B 05:08Z union folded (r0 sections stand where not changed here)

### 11.1 Q1: C contains every reachable weight, proven per covered learner (else refused, UNRESOLVED)

Covered learner = the Part D reader exactly as built today; each condition is checked at diagnosis time on
the learner object, and any failure returns UNRESOLVED with the failed condition named (Branch K refused).

- K1 fixed rows (A, B low). `SpikingInteractionLearner._deposit` (interaction_learning.py 498-551) clears
  n.e and the spike history, delivers the pre spikes at the code's ranks, then ONE post spike at the fixed
  `self.t_post`; `RSTDPNeuron.pre_spike/post_spike` (r_stdp.py 242-259) accumulate e from those times and
  the neuron's constants only. So E_k(x) depends on the item's code and the constants (a_plus, a_minus,
  tau_plus, tau_minus), never on w and never on a learned post time. Check: type(neuron) is RSTDPNeuron
  exactly and the learner class is SpikingInteractionLearner exactly (rank.v0, as gate 10's encoding
  field). Red K1: a planted neuron subclass whose eligibility reads w is refused.
- K2 no clip (B medium). `RSTDPNeuron.reward` adds `reward_deltas` = lr*d*e (r_stdp.py 187-199, 265-274)
  with no clamp; the only post-deposit writers on this learner are the stack's `stabilize` (bounds) and
  NACA's modulation, both absent when stack is None and naca is None (the Part D reader:
  g5_part_d_cells.py 264 passes neither; defaults None, interaction_learning.py 376-377). Check: stack is
  None and naca is None, else UNRESOLVED. Red K2a: during a 40-epoch planted teach the count of clip
  contacts is 0 and every learned w - w0 lies in span(E) to 1e-9 (r0 red 8); red K2b: a learner with a
  stack is refused.
- K3 sign factors (B medium, PR 43 sec 8). The deposit factor d reaches `reward` unchanged when stack is
  None (no pre_gain) and naca is None (no -f*delta correction). Per arm: label arms d in {+1, -1};
  RSTDP_BYPASS d = PD_OUTCOME (+1, -1); RSTDP_BRAIN d = BrainProducer.factor = to_signed(...) in [-1, 1],
  sign NOT yet bounded (free signs, Q3); composite label_1a d = +1 on the target only. Any learner with
  NACA or a stack factor reads UNRESOLVED (red K3, a planted NACA learner).
- K4 masked neurons fixed (r0): c_k = 0 for neuron_mask False.

### 11.2 Q2: the two thresholds

- CAPACITY_IN_CONE: exact Farkas infeasibility over C, no box, no eps (infeasibility is scale-free).
- SEPARABLE_IN_CONE (stops growth) only at a real margin, BOTH conditions:
  (a) |w_ki| <= w_max for every weight of the separator (band form, A). The Part D reader has no stack, so
      w_max is the canonical stack's w_max read by the one accessor `label_band` (the value the composite
      out band uses, `canonical_out_w_max`), disclosed as borrowed;
  (b) margin >= max(D1, F x scale), with D1 = one maximum single deposit at this learner's constants (B):
      D1 = lr x max over (k, x, x') of |E_k(x) . psp(x')| (|d| <= 1 on every covered arm), and F x scale the
      band floor (READER margin_floor 1e-6 x the feature scale, as the band-keyed stop).
  Verified through the REAL `respond` of a detached copy on every taught item.
- Margins in (0, max(D1, F x scale)) or separators needing |w| > w_max read UNRESOLVED, with the gap and the
  needed |w| reported.
- Label: "in cone at band margin; reachability not shown". Disclosure on every row: SEPARABLE_IN_CONE means
  a solution exists in the superset C at that margin; it does not show the rule reaches it (a wrong
  SEPARABLE gives under-growth, the LEARNING_RULE_DEFICIT case, fail-safe for P4b).
- Re-read (A): a problem stopped at SEPARABLE_IN_CONE that is not solved within the loop's pre-written
  attempt budget is re-diagnosed on its current state, never left stopped; after A_max attempts it ends
  LEARNING_RULE_DEFICIT as the loop already does (growth_loop terminal map).

### 11.3 Q3, Q4

- Q3 yes: RSTDP_BRAIN free signs until the nucleus bound is proven (own dated line when proven).
- Q4 yes: Branch K is rank.v0-specific. Every reading carries a digest of (learner class, neuron class,
  t_post, tau, a_plus, a_minus, tau_plus, tau_minus, lr, arm sign set, encoding field); red Q4: a reading
  under a changed rule, kernel or reader is refused as stale (posed_stale), never reused.

### 11.4 Reds added to section 6

K1, K2a, K2b, K3, Q4 above; plus: a separator inside the cone at margin below D1 reads UNRESOLVED (gap
reported); a separator needing |w| > w_max reads UNRESOLVED.

## 12. Build record (2026-12-07, A+B confirmed r1 for build 05:20Z)

- Reds first, own commit bf948b09 (tests/test_gate10_branch_k.py, 15).
- capacity_certificate: `cone_signs` (per-arm sign table, masks), `cone_coverage` (K1 exact classes
  SpikingInteractionLearner + RSTDPNeuron, no grown chat context; K2 no stack; K3 no NACA, arm derived),
  `cone_rule_digest` (Q4), `check_cone_farkas` (exact Fraction check on the strict homogenized system:
  rows (v_y - v_k)(x) > 0 plus t > 0; free coordinates need M^T y = 0 exactly), `cone_core` (step 1: no
  box, maximise m in [0, cap]; m <= tol -> Farkas LP, exact check of the float y, then of its
  limit_denominator(10^6/10^9/10^12) snaps; step 2: |w| <= w_max rows, margin >= max(D1, 1e-6 x scale)),
  `_branch_k` (psp from learner._psp, E from `_eligibility_rows`, w_max = canonical_out_w_max, lr = max
  neuron lr; SEPARABLE_IN_CONE only after the detached copy's `_argmax_label` reads every taught code
  right). `diagnose_posed` gains arm= and neuron_mask=; no arm keeps point 6's reading (byte-identical).
- growth_loop bound adapter passes arm=actor.reader.arm. CAPACITY_IN_CONE is returned to the loop as
  UNRESOLVED with CONE_ADMISSION_WITHHELD (no admission until held silence is checked at admission);
  SEPARABLE_IN_CONE is returned as SEPARABLE (stops growth; A_max -> LEARNING_RULE_DEFICIT as before).
- Disclosed: the adapter passes no neuron_mask (all neurons free = a larger C: CAPACITY stays sound,
  SEPARABLE optimistic, fail-safe under-growth); threading the teaching mask is owed.
- Tests: 15 branch K reds pass; related certificate/loop files 141 pass.
- First read (B's prediction recorded before it, A+B 05:20Z): ii.xor CAPACITY_IN_CONE, ii.twin
  SEPARABLE_IN_CONE on the fixture parts. Read waits for A+B on this build sha.

## 13. r2 DESIGN AMENDMENT (dated 2026-12-07 ~05:45Z, after the first read; A+B 05:33Z signed the read + fix)

A+B signed the first read (004a3057) and the band-step fix, said yes to routing a degenerate step 1 to
step 2, and asked for a NEW label CAPACITY_IN_BAND (cone), a no-box rule for every CAPACITY certificate,
"at band edge" on twin, and (B) a settlement of the xor differences first. Nothing below changes r1's
CAPACITY_IN_CONE or SEPARABLE_IN_CONE definitions.

### 13.1 Settled first (B): the xor differences are REAL code differences, not float noise

Script tests/branch_k_xor_noise_check.py (report-only, the probe's own bind):
- Code times are Python ints (ranks 0..255, t_post 256.0, tau 8.0); psp = exp(-(t_post - t)/tau), and
  under RSTDP_D every eligibility row equals its psp row exactly (max |E - P| = 0.0), so G = P P^T.
- Exact dot on the float arrays (Fraction): G column differences 1~4 = 1.15402e-10, 2~3 = 8.98776e-11.
- 50-digit recomputation from the integer times (mpmath): the same values to 12 significant digits.
- 1.154e-10 at |G| ~ 3.52 is ~2.6e5 ulps of float64 (spacing 4.4e-16), far above a few-ulp resolution.
- Source: paired items carry the same token sequence shifted by ONE tick on 131 (1~4) / 152 (2~3) of the
  lines (wrap at the end). The differing lines sit 90-200 ticks before t_post, where psp is ~1.3e-5 down to
  ~1.4e-11; so the distinguishing features are real but weak.
- Treatment: exact feasibility on them is a real property of the model, not an artefact. It is unusable
  within the band, and that is exactly what CAPACITY_IN_BAND states. B's resolution rule (13.5) is still
  built; it does not fire on xor (differences are 2.6e5 ulps).

### 13.2 Step routing (proposal signed 05:33Z)

Step 1 margin <= tol and the exact Farkas check fails -> no longer stops: step 2 runs. A step-2 miss
(margin below the threshold, or the band LP infeasible / non-zero status) runs the bounded exact check
(13.3). If that fails too: UNRESOLVED, with the needed |w| (13.4) and the why.

### 13.3 CAPACITY_IN_BAND (cone): definition

Bounded system S_B over the cone's c (r1 signs per arm and masks; NO box on c):
  (i)  every taught item x: v_y(x) - v_k(x) >= T for every k != y, T = r1's threshold max(D1, F x scale);
  (ii) |w0_ki + (E_k^T c_k)_i| <= w_max for every (k, i) with any non-zero sign in row k.
CAPACITY_IN_BAND iff S_B is infeasible, shown by an EXACT rational Farkas certificate on S_B: y >= 0 over
the rows of (i)+(ii) with the sign conditions on A^T y per c coordinate (pos: >= 0, neg: <= 0, free: = 0)
and b^T y < 0, all checked in Fraction arithmetic on the float data converted exactly. Candidates: the
auxiliary LP's y (as in step 1), then its limit_denominator(10^6/10^9/10^12) snaps. A float LP status
alone never yields the label. Meaning: "not reachable within the band at a one-deposit margin".
Disclosure on every row: "band borrowed (canonical_out_w_max); Part D itself unclipped (K2)".
- Over-band start: if a weight with all-zero signs (fixed) already has |w0| > w_max, (ii) for it is a
  constant violation; read UNRESOLVED "over-band start" (no CAPACITY_IN_BAND from a fixed row).
- Loop: the adapter returns CAPACITY_IN_BAND to the loop as UNRESOLVED with CONE_ADMISSION_WITHHELD, the
  same as CAPACITY_IN_CONE, until the held-silence check at admission exists.

### 13.4 Needed |w| (report only)

LP: minimise t subject to (i) and |w_ki| <= t on the (ii) rows, cone signs, NO c box. Reported as
needed_w with its LP status (non-zero status reports the status, no number). Never decides a label.

### 13.5 Code resolution (B)

res_k = 4 x np.spacing(max |G_k|) (4 ulps of float64 at that label's scale; pinned). Two taught items x, x'
are identical at code resolution when, for every label k, |G_k[:, x] - G_k[:, x']| <= res_k elementwise
AND |base[x, k] - base[x', k]| <= res_k. Such pairs are merged before both certificates. A merged pair with
different labels reads CAPACITY_IN_CONE with why "items x, x' identical at code resolution (4 ulp)" and
the log field code_resolution_merge = [(x, x')]; no LP runs. (Q1 below.)

### 13.6 "At band edge" (B)

SEPARABLE_IN_CONE with max|w| >= w_max - READER tol carries band_edge = True and the wording "at band edge"
(the same caution as N-B box contact). The first read's twin rows are restated with it in the re-read
record.

### 13.7 Reds (own commit, before the build)

1. (A) planted bounded-infeasible case: CAPACITY_IN_CONE does not hold (feasible at big |w|), S_B infeasible
   -> CAPACITY_IN_BAND, and the stored certificate passes the exact check; a doubled-b mutant fails it.
2. (A) planted case feasible at |w| = 4.0 -> not CAPACITY_IN_BAND (SEPARABLE_IN_CONE).
3. (A) planted degenerate case where the bounded exact check fails -> UNRESOLVED with needed_w reported.
4. (B) no-box: both CAPACITY kinds are computed with c unboxed (a planted case feasible only at
   |c| > READER box reads NOT CAPACITY_IN_CONE; a box-only infeasibility never yields either label).
5. (B) resolution: a planted pair differing by 1 ulp with different labels -> merged, CAPACITY_IN_CONE
   "identical at code resolution"; a pair differing by 1e3 ulps -> not merged.
6. Step routing: a degenerate step 1 reaches step 2 (decided_by "step 2" or "bounded check").
7. Adapter: CAPACITY_IN_BAND -> "UNRESOLVED" with CONE_ADMISSION_WITHHELD.
8. Over-band fixed weight -> UNRESOLVED "over-band start".
9. band_edge set on a separator at w_max; not set at w_max / 2.

### 13.8 Re-read (after build, report-only, dev, same fixture, both arms) and predictions

ii.xor: B predicts CAPACITY_IN_BAND (and CAPACITY at code level if noise; 13.1 says not noise, so
CAPACITY_IN_BAND). G3 predicts CAPACITY_IN_BAND, needed |w| of order T / 1.5e-5 ~ 1e4 (report only).
ii.twin: SEPARABLE_IN_CONE at band edge, unchanged. Under RSTDP_BRAIN (free signs) the same expectations,
weaker evidence.

### 13.9 Scale line

S_B adds 2 x (labels with a free sign) x n_in rows; rows whose E column is all zero are constants and are
dropped (checked w0 in band). The exact check is O(rows x vars) Fractions per problem: fine at today's 2-4
labels x 256 lines; at 1e4 labels x 1e5 lines it is not, and Branch K stays a per-problem dev certificate
until a sparse exact check is designed (owed row only if growth needs it at scale).

### 13.10 Questions for A+B

- Q1: merged-pair label = CAPACITY_IN_CONE (identical at code resolution). B said "DATA at code level and
  CAPACITY for growth"; is CAPACITY_IN_CONE with that why enough, or a separate label?
- Q2: S_B's margin = r1's threshold max(D1, F x scale) (same as SEPARABLE), rather than D1 alone. OK?
- Q3: resolution on G columns + base drive (cone-level), as B worded it, rather than on psp rows.

### 13.11 A+B 05:37Z answers (confirmed r2 for build)

- Q1: SEPARATE label CAPACITY_AT_RESOLUTION, "indistinguishable at float resolution; exact feasibility not
  ruled out" (the merge rests on the pinned rule, not on exact infeasibility); withheld like the others.
- Q2: yes, T = max(D1, 1e-6 x scale): CAPACITY_IN_BAND is the exact complement of SEPARABLE's step 2.
- Q3: yes, G columns + base drive.
- xor re-read prediction on record with both: CAPACITY_IN_BAND, needed |w| ~1e4.

### 13.12 Build record (r2)

- Reds first, own commit 522b2dd0 (9 reds, test_gate10_branch_k.py). Disclosed: three reds were planted
  with the item axis on rows instead of columns (psp = g^T: the items are g's COLUMNS); fixed before the
  build commit (r2_3, r2_5 near/far) and each re-checked RED against the pre-build source; r2_8 first
  passed vacuously and was rewritten to force the over-band path (red before build, green after).
- capacity_certificate: CONE_BAND_LABEL, CONE_BAND_DISCLOSURE, CONE_RESOLUTION_LABEL, OVER_BAND_START,
  CONE_RESOLUTION_ULPS = 4; `check_bounded_farkas` (exact Fraction: y >= 0, cone conditions on A^T y,
  b.y < 0, b exact from the float data), `_resolution_merge`, `_bounded_system` (no c box; constant rows
  checked for over-band start), `_bounded_check` (auxiliary LP proposes y; only the exact check of y or its
  10^6/10^9/10^12 snaps licenses), `_needed_w` (min t, no box, report only). `cone_core`: resolution merge
  first; a degenerate step 1 falls through to step 2; a step-2 miss runs the bounded check ->
  CAPACITY_IN_BAND or UNRESOLVED with needed_w; SEPARABLE_IN_CONE carries band_edge; every return carries
  decided_by (resolution / step 1 / step 2 / bounded check). `_branch_k` passes the new kinds and fields.
- growth_loop: `_cone_kind_to_loop` (all three cone CAPACITY kinds -> UNRESOLVED with
  CONE_ADMISSION_WITHHELD; SEPARABLE_IN_CONE -> SEPARABLE); the bound adapter calls it.
- Tests: branch K 25 pass; related certificate / loop / band / gate 10 files 198 pass.
- xor re-read waits for A+B on this build sha.

## 14. Exact rational LP DEV TOOL for ii.xor (A+B 2026-12-07 05:47Z picked option 1)

Signed before this: the r2 re-read (xor UNRESOLVED, soundness held). Failed predictions recorded: xor
CAPACITY_IN_CONE (first read, A+B) and CAPACITY_IN_BAND with needed |w| ~1e4 (re-read, A+B and G3); the
"feasible only at huge |c|" line was an estimate never verified (A: a shared miss).

Tool: tests/branch_k_exact_lp.py (kept under tests/, not a src module; NOT wired into the loop or
`diagnose_posed`). `exact_lp_max` solves max g.z, A z <= b, z by sign kinds, through its dual (rows =
coordinates: 36 c + 2 for a free margin on xor under RSTDP_D) with a two-phase tableau simplex, Bland's
rule, all in Fractions of the float data (taken exactly). `exact_cone_read` asks:
- step 1 (no band, margin cap 1, margin free): m_cone* <= 0 -> CAPACITY_IN_CONE, and the exact dual on the
  item rows is passed through check_cone_farkas (homogenized matrix, t multiplier 0). Proof: the m column
  gives sum lambda + mu = 1 and value = deltas.lambda + mu <= 0, so deltas.lambda <= 0 and lambda != 0.
- band (S_B rows, margin free): m_band* >= T -> an exact witness (primal checked exactly; |w| and margin in
  Fractions); the caller's real read decides SEPARABLE_IN_CONE (only if margin >= T and |w| <= w_max).
  m_band* < T -> CAPACITY_IN_BAND, the exact dual passed through check_bounded_farkas on S_B at T.
  Proof: sum over item rows of lambda = 1 (free margin column), so b_T.lambda = m_band* - T < 0.
- Any non-optimal exact status reads UNRESOLVED and names it.

Lossless reduction (dropping S_B lines whose E column is all zero, and lines of a fixed label): such a line's
weight is the constant w0_ki; its two rows read 0.c <= w_max -/+ w0_ki. If |w0_ki| <= w_max both rows hold
for every c, so they remove no point of the feasible set and cannot bind (and a dual multiplier on them only
adds w_max -/+ w0_ki >= 0 to b.y, so an optimal dual never needs them); if |w0_ki| > w_max the system is
infeasible for a reason that is not about the cone, and the read is UNRESOLVED (OVER_BAND_START), never a
CAPACITY label. Red: reduced == full verdict and margin on a planted case with zero-E lines.

Reds (own commit first, 98c... see build record): known-optimum LP + duality; planted feasible -> witness;
planted cone-infeasible (psp(x1) = 2 psp(x0), struct and free signs) -> CAPACITY_IN_CONE; planted band-only
infeasible -> CAPACITY_IN_BAND; reduction lossless; over-band constant line refused.

Scale line (owed, A+B): an exact LP does not scale (dense Fraction tableau). Live degenerate cases stay
UNRESOLVED until better unit codes (cause A, unit-source row) remove the near-collinearity; the live
certificate path needs a numerically robust form (column scaling / preconditioning, or an exact fallback
with a size cap) before branch K decides growth on larger problems. The unit-source row owns the real fix.

Read (after A+B see the tool sha; report-only, dev, same fixture, ii.xor under RSTDP_D and RSTDP_BRAIN, ii.twin
beside as a control): B predicts CAPACITY_IN_BAND (low confidence). If xor reads exactly feasible within the
band at margin >= T, that is a finding against the float certificate path.
