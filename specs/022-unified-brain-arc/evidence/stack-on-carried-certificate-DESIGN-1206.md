# Stack-ON carried certificate: DESIGN r0 (2026-12-06, PR 23)

Owner: G3 runners thread (capacity_certificate.py). Status: DESIGN ONLY. Nothing is built before
reviewers A and B confirm. Owed row: BATTERY-OWED-PR23.md 01:35Z ("carried certificate with the
stack ON"). Dated P3 pin: tests/test_g3_stack_on_unresolved.py, which expires at this build.
This is the gate for the judged multi-problem rung (RSI contract section 6). It does not depend on
the reader decision.

## 1. The problem

`grown_separator` (branch 3: grown units present, no lift witness) searches the weights the teaching
rule can reach. With the stack OFF that set is the eligibility cone:
`w_k = w0_k + E_k^T c_k`, where the signs of c come from the teaching path. With a stack attached
it returns UNRESOLVED ("stack ON: the constraint list is derived for the stack OFF only (point 7)"),
because the stack also rewrites weights.

Effect today. The loop never grows on SEPARABLE or on UNRESOLVED; the two differ only in the
terminal label (LEARNING_RULE_DEFICIT with its evidence, versus UNRESOLVED; growth_loop.py `run`).
So on a stacked learner, once grown units remove the lift witness, a rule deficit cannot be told
apart from "unknown". That leaves a carried learner with units undiagnosable: transfer cannot be
measured and the port screen cannot read. CAPACITY is unaffected: the lift witness proves
inseparability for ANY weights, stack or not.

## 2. What the stack does to one deposit on label neuron k (code as built)

The default stack is `PlasticityRuleStack` (`tp.canonical_incumbent`), applied in
`SpikingInteractionLearner._deposit`:

1. PRE gain: `d *= pre_gain(k)`. This is short-term gain in [0.5, 1] times the BCM metaplastic gate
   in [0.3, 1], so always > 0.
2. R-STDP deposit: `w_k += lr * d * e_k(x)`. NACA, if present, adds a correction; NACA is handled as
   today (cone dropped, span only).
3. POST, homeostatic scaling: when drive > ceiling, `w_k *= (target/y)^0.5`, a factor in (0, 1).
4. POST, intrinsic plasticity: tunes the cell's rate. Weights pass through unchanged and the readout
   (`_drive`, `route_text`) never reads it.
5. POST, E/I trim: `w_k *= f`, with f in [0.95, 1].
6. POST, Benna-Fusi consolidation, per synapse: the step's change is put into the fast beaker, then
   one diffusion step runs. The effective weight is the fast beaker. Diffusion is linear,
   `u <- A u`, with the SAME A for every synapse. `A = I + dt C^-1 L` (closed chain) is
   row-stochastic and, at the constants as built, entrywise non-negative (smallest diagonal
   1 - 0.1/1 = 0.9). Each beaker is clipped at +/- w_max = 4.0.
7. Rest (`relax`): diffusion only, no deposit.
8. Grown output weights (`chat_grown_deposit`) see the gained d (sign unchanged). They are not
   touched by the POST stabilizers, so their bounds stay as today (Dale's sign, eligibility holds).

## 3. The reachable set with the stack ON (the claim, with its conditions)

For neuron k, let `U_kj` (j = 1..L) be the vector over synapses of level-j beaker values, read from
the stack's cascade at the diagnosis. With no cascade yet, or consolidation off, every `U_kj = w0_k`.

CLAIM: while no beaker clips, every weight vector teaching on this problem's items can reach (with
any number of rests) lies in

    R_k = { sum_j b_kj U_kj + E_k^T c_k :  b_kj >= 0,  sum_j b_kj <= 1,  c_k in the teaching cone }

Why:
- Every operation above multiplies a whole row by a positive scalar, adds a deposit `lr*g*d*e_x`,
  or mixes beaker levels with the same non-negative scalars for every synapse.
- By induction, each level's row stays in span{U_k1..U_kL, e_kx}.
- The U-coefficients of the fast beaker form a row of a product of row-stochastic, non-negative
  matrices, times scaling factors <= 1. So b >= 0 and sum b <= 1.
- A deposit's coefficient keeps its teaching sign: g > 0, factors > 0, A >= 0.

With consolidation off this reduces to `beta * w0 + E^T c`, beta in [0, 1]. With the stack OFF the
reader stays as today (beta fixed at 1), so its results are byte-identical.

Same scope as the stack-OFF cone: a SUPERSET of what the rule reaches, under THIS problem's teaching
only. SEPARABLE means "expressible within the stack-ON superset", not "reachable".

## 4. The reader change (branch 3 only, unless point 7 says otherwise)

`grown_separator` with a stack attached:
- Replaces `w0_k` by the free variables `b_kj` (L per neuron) in the joint LP. The cone on c, the
  grown-output bounds, the margin, the floor and the box are unchanged.
- Adds `|w_ki| <= w_max` for the effective weights. Inside that band the fast beaker does not clip.
- Refuses with UNRESOLVED, giving its reason, when any beaker of any label neuron is AT the clip now
  (the linearity premise fails).
- Runs the real-route acceptance as today: a detached copy carrying the LP's weights must read every
  item right through `route_text`.

The log names: `reader_config = {"stack": "ON", "levels": L, "consolidation": bool, "bounds":
"span(U)+cone"}`, the cascade digest, and the clip check. The terminal LEARNING_RULE_DEFICIT row
carries that log.

## 5. Out of scope, stated

These are the same as stack OFF:
- other problems' teaching, and sleep replay of other items, after the diagnosis;
- a structural rewiring write (`adopt_structural`) after the diagnosis (writes before it are in U).

New with the stack:
- clipping beyond the current state (bounded by `|w| <= w_max` on the fast beaker only; a deep
  beaker clipping later is not modelled; disclosed);
- a stack class other than `HomeostaticPlasticityStack` / `PlasticityRuleStack` is refused
  (UNRESOLVED, "unknown stack").

The posed path (Part D) is untouched: its reader learner has stack=None and `diagnose_posed` never
reads SEPARABLE.

## 6. Reds (planned)

- R-SPAN (soundness): on a stacked fixture learner, random teaching sequences on the problem's items
  with rests, run through the REAL `_deposit` and stack. The final weights must lie in R_k: an exact
  least-squares fit with b >= 0, sum b <= 1, cone signs, residual below 1e-9. Clips are planted out
  by the fixture scale.
- R-A: A built from the cascade's constants is non-negative and row-stochastic. If a constant ever
  changes so that this fails, the reader refuses (UNRESOLVED).
- R-CLIP: a beaker planted at +/- w_max gives UNRESOLVED with the clip reason.
- R-OFF: stack=None gives a result and log byte-identical to today's reader.
- R-C16: the pinned c1d witness fixture (seed 9900) is read on the stacked learner. Its kind is
  REPORTED, not pre-judged. The P3 pin is replaced by this red at the build.
- R-UNKNOWN: an unknown stack class is refused.

## 7. Questions for A+B

1. Branch 4 (no units): today `separating_witness` searches UNBOUNDED weights, stack or not
   (certificate-afferents note). Should the stack-ON reachable set (without grown outputs) replace it
   when a stack is attached? That changes branch 4's SEPARABLE on stacked learners.
2. Timing: A said build after G2's stack repair lands; B said it may be needed before the judged
   rung. The derivation depends on the stack's structure, so a repair that changes an operation's
   form (not only its constants) re-opens section 2. Build now and re-check at the repair, or wait?
3. Is a separate bound on beta needed for the `adopt_structural` re-anchor case, or is "writes before
   the diagnosis are in U" enough?

## r1 (A+B confirmed r0 for build on fixtures, relay 2026-12-06 03:06Z), changes folded

1. **Clip on the teaching path (B, must):** the largest pre-clip |beaker level| each consolidation
   object has EVER reached is kept outside the object, in a module-level weak map
   (`plasticity_rule_stack._CASCADE_PEAK`, `cascade_peak`). The saved checkpoint's attribute set is
   unchanged. It is updated at cascade build, at every deposit (before its clip), after every diffusion
   step, at `relax`, and at `adopt_structural`. A deep copy keeps the record. An object the map does not
   know (rebuilt by a checkpoint restore) reads as UNTRACKED and is refused. Any touch of w_max reads
   UNRESOLVED. This is stricter than "this attempt" (it covers the object's whole life), and is disclosed.
2. **Sign premises (A):** these are refused when they fail: a pre-gain floor (short-term, BCM) that is not
   positive, a homeostatic scale rate that is not positive, E/I max_trim or k below 0, or any E/I
   controller with inhibition below 0.
3. **Cascade digest = staleness key (A, B):** `cascade_digest(learner)` covers every beaker and delta
   reference and is recorded in the log. `stack_stale(diagnosis, learner)` reads True after any cascade
   write or re-anchor; the consumer re-reads, never folds in. The reader also refuses when a neuron's row
   differs from its cascade's fast beakers.
4. **IP red (A):** perturbing the intrinsic-plasticity state moves neither `_drive` nor `route_text`.

Answers ruled: branch 4 uses R_k when stacked (its own commit). Build now on fixtures; every reading
records the stack fingerprint (`stack_fingerprint`: class and every constant the derivation uses).
FORMS red: a sha over the source of every rule form section 2 derived; any change (for example by G2's
repair) turns it red and re-opens section 2 before any counted read. Writes before the diagnosis are
in U.

## Build (branch 3), 2026-12-06

- `capacity_certificate.stack_basis` (the premises and U per neuron), `cascade_matrix`,
  `stack_fingerprint`, `cascade_digest`, `stack_stale`, `KNOWN_STACKS`.
- `grown_separator` with a stack: the variables b_kj (one per basis row, in [0, 1]) replace w0 in the
  margin rows; added rows sum_j b_kj <= 1 and |w_ki| <= w_max; the LP's weights are b.U + c.E;
  real-route acceptance is unchanged. With the stack OFF the program is the same rows, variables and
  order as before (nb = 0).
- `plasticity_rule_stack`: the peak map, `cascade_peak`, and `_BennaFusiConsolidation.__deepcopy__`
  (no attribute added).
- Reds (tests/test_stack_on_certificate.py): R-SPAN, R-A (matrix; planted floor/E-I premise failures),
  R-CLIP (planted clip that recovers), R-COPY (copy keeps the peak; a restored object is untracked),
  R-UNKNOWN, R-IP, R-STALE, R-FORM, R-C16 + R-OFF.
  - R-SPAN: from a mid-teaching state with cascades built, real teaching and rests end inside R_k of the
    start state (L1 distance < 1e-8, per neuron).
- **P3 pin retired at this build:** tests/test_g3_stack_on_unresolved.py is removed (its trigger was
  this build). Its fixture moved into R-C16.
- **R-C16 reading at the build (reported):** the c1d witness on the stacked learner reads SEPARABLE,
  margin 1.0 (cascades not yet built, so one basis row per neuron), where the retired pin read
  UNRESOLVED. That label change is a FINDING, below.
- **FINDING (label change vs today):** on a stacked learner whose grown units remove the lift witness,
  the reading moves from UNRESOLVED (instrument limit) to SEPARABLE, so the loop's terminal row becomes
  LEARNING_RULE_DEFICIT where it was UNRESOLVED. No growth decision changes: neither kind grows. Recorded
  stacked branch-3 readings to re-label: the retired pin's own (fixture). Others are listed with the
  branch-4 commit.
- The plasticity_rule_stack change touches G2's stack file (instrumentation only; no rule changes, and
  the FORMS digest pins the post-change source). Disclosed to the G2 owner via A+B.

## Build (branch 4), 2026-12-06 (A+B question 1: YES, its own commit)

- `capacity_certificate.stack_separating_witness`: with no units and a stack, the separator is searched
  in R_k over the items' own eligibility (no grown outputs). It uses the same premises, b rows, band,
  cone, NACA rule and held-neuron rule as branch 3, maximises the margin under the pinned READER
  program (floor, cap, box), and is accepted only on the REAL `route_text` of a detached copy. The log
  carries `reader_config.branch = 4`, the stack fingerprint and the cascade digest. Stack OFF keeps
  `separating_witness` (unbounded) and an empty log: byte-identical.
- Red: test_branch_4_on_a_stacked_learner_reads_through_r_k_and_stack_off_keeps_the_free_witness
  (stacked ii.twin reads SEPARABLE through R_k; a planted clip reads UNRESOLVED; stack OFF keeps the
  free witness and an empty log).
- **Label comparison at the build (fixture seed 9900, fresh stacked `canonical_incumbent`, every
  registered problem, old unbounded witness vs R_k):** no label changes. U, U_S, i.S1C0 and i.S1C1 read
  DATA; c1d, i.S0C1 and ii.xor read CAPACITY; ac1d, aii, i.S0C0 and ii.twin read SEPARABLE under both.
- **Recorded stacked branch-4 readings checked:**
  - canonical-adapter-problems-1205.md (ii.twin SEPARABLE) and certificate-afferents-1205.md (ii.twin
    SEPARABLE) are both chat-learner readings; tests/test_certificate_live_probe.py still reads
    SEPARABLE under the new reader.
  - g3-c16-port-control-1205.md's UNRESOLVED readings are branch 3, already labelled as instrument
    limits; the retired pin covers them.
  - No recorded label changes, so nothing is re-labelled. If a later stacked reading differs from its
    stack-OFF reading, it is reported as a finding.

## Fold: decision P (A+B, 2026-12-06 03:19Z)

Decided: P. Losing: B's K. Applied on top of 9628d790 / 64ec3043.

1. **No diff to the stack.** The lifetime pre-clip peak map (`_CASCADE_PEAK`), the weak map and
   every line of instrumentation in `src/snn_data_lake/plasticity/plasticity_rule_stack.py` are
   removed; the file is byte-identical to 1e82a898 (`git diff 1e82a898 -- src/snn_data_lake/plasticity/`
   is empty). Reason: it is one of G2's pinned stack files; any change voids G2's block (Folds 12/17).
2. **Clip rule, now.** `stack_basis` refuses (UNRESOLVED, reason "stack ON: a beaker level sits at
   w_max now (clip)") only when some cascade level sits at |level| >= w_max at the diagnosis. No
   history is read. R-CLIP is re-cut to this rule (plant a level at w_max -> UNRESOLVED; just inside
   -> basis built).
3. **No restart rule.** With no lifetime record there is nothing to lose at a restart, so R-COPY is
   retired and replaced by R-RESTORE (a restored learner diagnoses the same as the original).
   R-UNKNOWN (unknown stack class refuses) stays.
4. **Stated limit.** Every non-SEPARABLE stack-ON reading carries `limit` (STACK_LIMIT, code
   text): "no separator reachable by clip-free teaching from this state"; future clips are not
   modelled (past clips were ruled irrelevant). Every stack-ON SEPARABLE carries `label`
   (STACK_LABEL: "a separator exists in the stack-ON reachable superset, not reached"), `accepted`
   (STACK_ACCEPTED, a constant: "passed real-route acceptance on a detached copy"; every SEPARABLE
   row has it by construction, since a separator that fails the detached check reads UNRESOLVED)
   and `margin_at_cap` (margin equals READER["margin_cap"]). No `reached` field is built; it would
   be false by definition on every LEARNING_RULE_DEFICIT row.
5. **Scale caveat.** A level held at +/-w_max refuses every diagnosis of that neuron until diffusion
   pulls it inside the band; on a long-lived saturated neuron this can refuse for long stretches.
   Refusals are counted, never read as a deficit.
6. **c1d finding, signed wording.** Stacked c1d witness SEPARABLE: accepted (passed real-route
   acceptance on a detached copy), margin 1.0 = cap (`margin_at_cap` true), not reached by
   teaching, so LEARNING_RULE_DEFICIT; no growth decision changes. The c1d row did NOT fail the
   detached check (R-C16 asserts SEPARABLE with STACK_ACCEPTED). Wording: "a separator exists in the
   stack-ON reachable superset, not reached".
7. **Re-labelled readings (re-labelled, not deleted).** The retired P3 pin
   (tests/test_g3_stack_on_unresolved.py, last at 9628d790~1) read the stacked fixture as
   UNRESOLVED; under branch 3 the same fixture reads SEPARABLE with the label above. No other
   recorded reading used the stack-ON path.

FORMS digest re-pinned (R-FORM): b38645c5f265775515e547d282bd58fa03570c2c37848738f569be708e0557ad. Later re-pins, each with its dated line in tests/test_stack_on_certificate.py: 2026-12-11 -> ca565629 (reader band ratchet in _deposit); 2026-12-21 -> 9288bb20 (G2 O-16: FORMS gains _post_ctx and _compose; A+B confirmed).
Text fix (A+B 03:23Z): items 4 and 6 brought in line with the code (no code change).
Checked: certificate + gate 10 groups 70 passed, 1 xfailed (H prep, strict), 0 failed. Full suite owed.

## Owed row (dated 2026-12-06; A+B on RSI's merge of PR 23 into PR 44, 649c04ba; relay 04:57Z): stack-ON basis with protected lines

PR 44's held-aware certificate (protected lines = the held set) and this stack-ON basis do not compose.
Neither branch derives the combination, so RSI's merge refuses it closed (STACK_HELD_WHY). A carried
learner with held problems is exactly the multi-problem case, so as built, transfer is NOT MEASURABLE
there (A).

Owed before the judged rung: derive the stack-ON basis with protected lines, as its own short design
plus a red, sha to A+B. A's guess, to be derived and not assumed: protected coordinates are fixed at
their current values and drop out of b and the cone.

Name hygiene: the stack branch's eligibility list in `grown_separator` is renamed `elig_b` at the source
(PR 23, 2f14d64e), matching RSI's rename on PR 44, so it no longer rebinds PR 44's held-aware `elig(k)`.
