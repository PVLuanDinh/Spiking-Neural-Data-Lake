# G3: a separability reader for grown segments -- DESIGN NOTE, DRAFT (2026-12-05), DECIDED by A+B (two rounds)

Status: design only. Pointer, dated 2026-12-06: on the posed path the certificate this note extends runs on the chat learner,
not the taught learner (gate10-certificate-chat-learner-FINDING-1206.md); a reader built for the posed path inherits that gate.  No code, no seed, no change to `growth_loop.py` or `capacity_certificate.py` before review.
Owed by: reviewers A+B's ruling on C16 fold 1 (`g3-c16-port-control-1205.md` section 6): once a unit is admitted the
certificate can read only UNRESOLVED, so `LEARNING_RULE_DEFICIT` cannot occur and a null on a grown arm reads
INCONCLUSIVE as to cause. This reader is owed before any G3 null on a grown arm gets a disposition.
Base: PR 23 head `76773f5a` (branch `claude/g3-separability-reader-1205`).

## 1. What the certificate reads today (checked in the code at 76773f5a)

`capacity_certificate.diagnose(learner, texts, labels, history_texts, units)` on the FULL current code
(`current_keys`: the frozen rank lift plus one (unit, latency) key per grown unit):

1. k > 0 (two items share a full code under different labels): DATA, or STATE / STATE+CAPACITY with history.
2. k = 0 and an exact Farkas witness on the one-hot lift: CAPACITY (growth licensed).
3. k = 0, no witness, **`units` non-empty: UNRESOLVED, unconditionally** (`log: "no grown-segment reader yet (the
   port lands after R2's P1)"`). This is the branch that blocks SEPARABLE after an admission.
4. k = 0, no witness, no units: `separating_witness` (a Kesler LP over the 52 frozen PSP features, accepted only if a
   deep copy carrying the LP's weights reads every item right through the REAL `route_text`): SEPARABLE, else
   UNRESOLVED.

`GrowthLoop.run` (PR 18's frozen file, lines 716-737): every turn `kind = learner.diagnose()`; SEPARABLE or
UNRESOLVED means no growth, one attempt, `idle += 1`; at `idle >= A_MAX` the terminal state is
`LEARNING_RULE_DEFICIT` if `kind == "SEPARABLE"`, else `UNRESOLVED`. So after the first admission, branch 3 makes
the terminal state UNRESOLVED whatever the code can express.

Two adapters reach it, and they differ:
- `growth_campaign.ArmLearner.diagnose` (G3's arms) passes `units=self.segment`, so it hits branch 3.
- `growth_loop.CanonicalGrowthAdapter.diagnose` (the posed door) passes `units=()` ALWAYS, so after an admission it
  reads the FROZEN code alone and can return SEPARABLE or CAPACITY about a code the learner no longer has (the plan's
  own 2.4 note says "frozen-only diagnosis cannot replace that gate"). That is a second, separate defect: the
  wrong code, not a missing reader. It retires with the posed door (one-grower T6) but must not be used for a
  disposition meanwhile.

Why branch 3 was right when written: the real `route_text` carried no grown segment, so a separator found on the
augmented code could not be checked on the real reader. That premise is gone: `_argmax_label` now adds
`posed_problem.chat_grown_drives(ixn, code)` whenever `ixn._g9_context` is set, so the real reader DOES read the
segment.

## 2. The structure a reader can use

With the segment in `_g9_context`, the real reader's drive for label k on item x is

    v_k(x) = sum_i w_k,i * PSP(t_post - rank_i(x))            (52 frozen synapses, learnable)
           + sum_u out_u,k * phi_u(x)                          (grown outputs, learnable)

where `phi_u(x) = grown_code.segment_psp(...)` is fixed by the units' thresholds, windows, afferents and
`t_post_g` (none of which the rule changes). So the real reader is LINEAR in (w, out) over a fixed feature vector
[PSP(52) ; phi(n_units)], with two constraints the learning rule enforces:
- **Dale's sign**: `clip_to_sign` keeps out_u,k >= 0 for an E unit and <= 0 for an I unit;
- **eligibility**: `out_eligible[u][k] = False` holds out_u,k at its current value (SHAM: all held at zero).

## 3. Options

**A. Joint Kesler LP on the augmented feature, verified on the real reader (recommended).**
Branch 3 becomes: build [PSP(52) ; phi] per item from the learner's own `_g9_context` (never a passed-in shadow);
solve the existing Kesler LP over L x (52 + n) variables, with bounds from the sign (one-sided) and eligibility
(fixed); accept only if a DEEP COPY carrying the LP's w and out (written back through `unit_rows`) reads every item
right through the real `route_text`. Same acceptance rule as today's frozen-only witness, same Separator record,
plus the out rows. Complete for "a reachable weight setting reads every item right", so SEPARABLE then means
exactly what `LEARNING_RULE_DEFICIT` needs: the code can express it under the rule's own constraints.
Cost: variables 9 x (52 + n), rows N x 8 (N = taught items, tens). HiGHS on n up to a few hundred is sub-second.
At scale the LP is over ONE problem's segment, which the budget bounds (FIRST_BUDGET, beta), never the brain's
whole population; a brain of millions of units does not enter it. One deep copy of the learner per diagnosis
(the copy is the 52-wide learner plus the segment rows, not the brain).

**B. Frozen-weights-only LP with the grown drive as a fixed offset (sound, incomplete).**
Hold out at its current values, solve for w alone with the current grown drive as a constant per item and label.
SEPARABLE only when the frozen weights can fix the reads given today's grown outputs. Same cost as today. It
under-reads: a code separable only by moving out reads UNRESOLVED, so `LEARNING_RULE_DEFICIT` stays rarer than
true and a null still cannot be fully attributed. Useful only as a fallback if A's bounds turn out not to match
the rule.

**C. Rule dry-run on a copy (not a certificate).** Teach a deep copy K more epochs with learning on and report
whether it solves. This measures "the rule gets there in K", not separability; it cannot distinguish "no
separator" from "the rule is slow", so it cannot license `LEARNING_RULE_DEFICIT`. Cost K x N teaches per
diagnosis. Listed to be rejected: it answers a different question and costs epochs the budget does not count.

Recommendation: A, with the verification on the real reader as the only acceptance (the LP only finds). If a
reviewer finds the sign/eligibility bounds do not match what `chat_grown_deposit` can reach (e.g. the frozen
synapses carry a bound the LP lacks), B is the fallback and its incompleteness is disclosed in every disposition.

## 4. Reds (each must fire before any disposition uses the reader)

- **R1 separable-but-unlearned reads SEPARABLE.** XOR (frozen code inseparable: Farkas fires with units=()) plus
  G2's `witness_units(problem)` installed as the segment (C16's positive control: the augmented code is separable),
  the learner's weights planted so it reads at most half the items, learning off. The reader returns SEPARABLE, the
  separator's reads equal the labels through the real `route_text`, and the learner's checkpoint bytes are
  identical before and after (no mutation).
- **R2 planted inseparable does not read SEPARABLE.** The same XOR with C16's provably incapable units (each
  latency a function of one word slot): the exact lift certificate fires on the augmented code, so CAPACITY, never
  SEPARABLE.
- **R3 the rule's constraints bind.** A segment separable only with a negative out weight on an E unit (or only by
  moving a held output, SHAM) reads UNRESOLVED, not SEPARABLE.
- **R4 the frozen path is byte-identical.** With units=() every existing certificate reading (twin SEPARABLE, XOR
  CAPACITY, the doubled-multiplier red) is unchanged.
- **R5 C18 reaches LEARNING_RULE_DEFICIT after an admission.** C18's attempt-cap fixture with one admitted witness
  unit and every plasticity path off ends `LEARNING_RULE_DEFICIT` after exactly A_MAX attempts (today it ends
  UNRESOLVED).
- **R6 the context is the reader's own.** A diagnosis whose `units` differ from `learner._g9_context`'s segment is
  refused (no shadow segment).

## 5. What changes in frozen files (each a dated amendment through reviewers A+B)

- `growth/capacity_certificate.py`: branch 3 only (the `if units:` return) becomes Option A; `separating_witness`
  gains the augmented features and bounds; the module docstring's branch list updated. No change to branches 1, 2
  and 4.
- `growth/growth_loop.py` (PR 18's frozen loop): **no change to `GrowthLoop.run`**: its SEPARABLE -> idle ->
  `LEARNING_RULE_DEFICIT` path simply becomes reachable after an admission. `CanonicalGrowthAdapter.diagnose`'s
  `units=()` stays as is (it retires at T6) but gets a dated note that its post-admission readings are frozen-code
  only and carry no disposition.
- `g3-growth-loop.md` 2.4: the "no verified real-reader separator" clause gains the grown-segment reader; the
  2026-12-05 C16 fold 1 note is answered; C18 gains R5.
- Until the amendment lands, a G3 arm's terminal UNRESOLVED after an admission stays reported as "attempt cap
  reached, separability not readable" (fold 1's wording).

## 6. Open questions for the debate

1. Do the LP bounds match the rule's reachable set? Frozen synapses are unbounded in today's frozen-only witness;
   is any frozen-weight clip in the deposit path that the LP must carry?
2. Should the reader read on the canonical incumbent with the plasticity stack OFF only (fold 2's binding), and be
   re-read on the repaired stack when G2's repair lands?
3. Afferents (the grown return port) change phi when they learn. Is phi read at the diagnosis moment (as today's
   latencies are), with that disclosed, or must the reader hold the return rows fixed for the attempt it licenses?

## 7. DECIDED (reviewers A and B, two rounds, both signed, 2026-12-05 ~09:51Z): the joint text, folded

Losing positions recorded: option B now and A later; no reader change until G2's repair lands.

1. **Option A** (the joint LP), accepted only when a deep copy reads every item right through the real
   `route_text`. B stays the disclosed fallback; C is rejected.
2. **Bounds = every HARD limit in the deposit path, with its line** (code at 76773f5a; plasticity stack OFF, see 7).
   Slow dynamics are not bounds. Each limit becomes an LP bound and R3 gains one case per limit:

   | limit | where | LP bound |
   |---|---|---|
   | frozen deposit is w += lr*d*e with NO clip (stack OFF): `RSTDPNeuron.reward` | `plasticity/r_stdp.py:265-273` (`reward_deltas` :187) | none on magnitude |
   | frozen eligibility is causal only (inputs delivered at their ranks, post at t_post), so every change to neuron k's weights lies in the span of the TAUGHT items' eligibility vectors e(x) | `readout/interaction_learning.py:530-543` (`pre_spike`/`post_spike`, then `n.reward`) | w_k = w0_k + E^T c_k (c free): the reachable set is an affine subspace, not all of R^52 |
   | NACA correction is additive and proportional to the local delta | `interaction_learning.py:545-553` | stays in the same span (no new bound) |
   | readout eligibility mask holds a whole label neuron | `interaction_learning.py:517-526` (`if not mask[li]: return`) | w_k fixed at w0_k for a held neuron |
   | grown output: Dale's sign at every deposit | `readout/posed_problem.py:990` -> `growth/grown_code.py:165-171` (`clip_to_sign`) | out_u,k >= 0 (E) / <= 0 (I) |
   | grown output: eligibility hold | `posed_problem.py:983` (`not c["out_eligible"][k][li]`) | out_u,k fixed at its current value |
   | grown output: inactive unit, or a unit silent on every taught item, never gets an update | `posed_problem.py:982-983` (`unit.active`, `t is None`) | out_u,* fixed; its feature is 0 on silent items |

   The frozen neuron's own deposit (the line A asked for) is `interaction_learning.py:530-543` plus `r_stdp.py:265`: no
   clip with the stack OFF; the stack's `stabilize` (`plasticity_rule_stack.py:318`) bounds weights only when the stack
   is ON, which is out of scope until 7's re-derivation. If a limit on the grown outputs cannot be written, option B
   is used and its incompleteness is stated in every disposition; if a limit on the frozen weights cannot be written,
   the reader returns UNRESOLVED for that configuration. The claim is worded "**expressible under the rule's
   constraints**".
3. **LP.** The margin is an LP variable, maximised under a cap, accepted only above a pinned floor relative to the
   feature scale (the fixed 1.0 under-reads once outputs are held at non-zero values), then verified on the real
   reader. Free weights sit in a pinned box. Box contact alone does NOT read UNRESOLVED (correction, A, ~09:52Z:
   maximising the margin pushes weights to the box whenever scaling helps): box contact reads UNRESOLVED only when
   the margin is below the pinned floor; otherwise it is recorded and the real reader decides. Never inseparable. Inactive
   units and units silent on every item are fixed (feature 0, cannot move).
4. **Solver.** Method, thread count and tolerances fixed in code; the solver version is recorded in every row.
5. **Lake bytes unchanged after a diagnosis** (red), beside R1's learner bytes.
6. **UNRESOLVED keeps its stated meaning:** nothing found under the bounds and the exact witness did not fire; no
   growth; the run ends at the attempt cap (C16 fold 1 wording). Turning infeasibility into a growth-licensing
   witness is a later amendment.
7. **Stack OFF only, now.** Every disposition is labelled with it AND counts toward no G3 claim or rule decision. The
   reader is bound to the configuration it ran on. When G2's repair lands, the constraint list is re-derived by a
   dated amendment and R1-R6 are re-run.
8. **Phi at the diagnosis moment**, with a digest of the return rows beside the verdict. The deficit counts only if
   EVERY idle turn read SEPARABLE, else UNRESOLVED (in the G3 disposition rule and its log; the frozen loop is not
   touched). Where afferents learn (G5, G9): its own dated line before any disposition.
9. **current_keys defect (A, from the code), NOT fixed here.** `current_keys` calls `latencies(units, r, tau)` with
   no afferents, while the real reader uses `segment_psp(..., afferents=aff)`; so branches 1 and 2 (including the
   CAPACITY witness that licenses growth) read a different code once a return port is non-empty. It is its own
   dated change with its own red (an afferent moves one unit's latency and the keys follow) and review, because it
   changes the growth licence on the live path; the first live restart on that build is Luan's and the ask names it.
   In this build: a red that G3's arms have an empty return port, and a refusal inside the G3 instrument when
   afferents are present.
10. **Extra reds:** R7, an arm's trajectory with an admission is byte-identical before and after the change (only the
    terminal label moves); R8, the held-at-non-zero margin case (outputs held at non-zero values: a fixed margin of
    1.0 would under-read, the LP margin does not).
11. **Posed door:** the frozen-only `CanonicalGrowthAdapter.diagnose` carries no disposition and gives no arm number
    until T6 (it can keep returning CAPACITY after an admission).
12. **Cost:** the per-diagnosis cost (one LP plus one deep copy) is measured and reported before the build reaches the
    live brain. Using a LEARNING_RULE_DEFICIT reading to retire or replace a rule needs its own rounds.

## 8. Second fold (A+B CONFIRM 513d6203, ~09:55Z): the span is a hard limit; the cone

- **The span goes in the program.** Solve for the coefficients c in w_k = w0_k + E^T c_k (a smaller program than free
  w). **E is built** from the problem's TAUGHT items only (the teach split the arm teaches, `problem.teach_epochs(seed,
  1)`'s texts), one row per item, through the rule's own eligibility code: a deep copy of the learner's label neuron
  receives `pre_spike(i, rank_i)` for every input and `post_spike(t_post)` exactly as `_deposit` does
  (`interaction_learning.py:530-532`), and the row is that neuron's `e` (never a re-derived formula).
- **Answer to the owed question: the coefficients are NOT free in sign; the reachable set is a cone.** The teaching
  path (`interaction_learning.py:644-650`): on a taught item with label y, `_deposit(tgt, code, +1.0)` ALWAYS (the
  target neuron moves by +lr * e(x)), and `_deposit(pred, code, -1.0)` only when the learner's own answer pred != y
  (the wrongly-firing neuron moves by -lr * e(x)). With e(x) >= 0 (causal eligibility only, `r_stdp.py:141-148`) and
  the stack OFF (no `pre_gain` sign change; NACA adds a delta proportional to the local one), each taught item can
  only push its own label's neuron UP and other labels' neurons DOWN. So per neuron k and item x:
  c_k,x >= 0 if y(x) = k, c_k,x <= 0 if y(x) != k. These sign bounds are added; the bound is tighter than the span.
  (The scalar-reward path, `:651-652`, is not used by G3's teaching and is out of scope; stated, not bounded.)
  Disclosed as NOT bounded: whether the learner ever predicts a given wrong label on x (a negative c_k,x needs pred = k
  at some deposit). That is trajectory, not a hard limit; the cone over-approximates it, so SEPARABLE stays "expressible
  under the rule's constraints", not "reachable by this trajectory".
- **R3 gains** a case where a separator exists only OUTSIDE the span (and one only outside the cone). No real code is
  known to produce one, so the case uses a MARKED stubbed eligibility (labelled in the test as a stub).
- Point 3 takes A's box wording (folded at 57501ea8).
- **Still in debate, not built:** whether the existing frozen-only witness (`separating_witness`, units=()) gets the
  span/cone in this same amendment (A) or as its own dated change with an interim label and a P8 record of earlier
  readings (B). The grown-units reader build proceeds on everything else and leaves branch 4 untouched until ruled.

## 9. Round 3 (A+B, ~10:03Z) and the build

**Frozen-only witness (branch 4): settled.** The reader note keeps branch 4 byte-identical with an interim label; a
follow-on dated amendment replaces it with the same span-bounded program as the reader, with a P8 record of the
earlier readings. Losing position recorded: change the witness inside this note. In the build the label lives in
the G3 disposition: a deficit read with no grown segment is disposed `LEARNING_RULE_DEFICIT (frozen-only witness,
interim)` (`growth_campaign.disposition`); the posed door's diagnosis carries `"frozen-only licence"` (G3 thread,
PR 23 dda8fe07).

**P8 record of earlier readings (for the follow-on amendment).** Checked from the code path, not from each run's
log. Only two callers reach `capacity_certificate.diagnose`: `CanonicalGrowthAdapter.diagnose`
(`growth/growth_loop.py:1153`) and `ArmLearner.diagnose` (`instruments/growth_campaign.py:384`). Through the live
adapter no separable-branch diagnosis could run on a Brain carrying the event sink since 18ca5695 (2026-10-13;
the probe's deepcopy raised on the Brain's RLock until PR 23 92519df5), so no rule-deficit reading exists there
from that point. Bare-learner readings committed on the branch: `evidence/g3-c16/rows.jsonl` (144 rows: 38
CAPACITY, 35 UNRESOLVED = the pre-reader branch 3 "no grown-segment reader yet", no SEPARABLE) and
`rows-horizon.jsonl` (48 rows, 32 CAPACITY). No committed row reads SEPARABLE or LEARNING_RULE_DEFICIT. The 35
pre-reader UNRESOLVED rows stay as recorded (VOID for cause, not re-read).

**Closed before the build (B, round 3):**

- **NACA.** The cone holds only without the neuromodulatory correction: `_deposit` tests `self.naca`
  (`interaction_learning.py:545-553`) apart from `self.stack`, and its correction `-f * delta` flips the net
  deposit's sign when f > 1. Every G3 arm has none: `canonical_incumbent` builds `SpikingInteractionLearner(...)`
  with no `naca=` (`readout/taught_problems.py:516-518`; default `naca=None`, `interaction_learning.py:376,448`),
  and no SpikingInteractionLearner in `src/` is built with one. The reader still checks: with a NACA object present
  it drops the sign bounds and keeps only the span (`log["bounds"] = "span only (NACA present)"`), red included.
- **E against the real teach path.** A red checks that each row of E equals the eligibility the real deposit
  leaves in `_last` for that item and its target neuron.
- **Grown outputs are bounded by sign only**, not by an affine span: `clip_to_sign` runs at every deposit, so the
  reachable set of out_u,k is the sign half-line (fixed where held, inactive or silent).

**Built (DRAFT, uncertified):** `capacity_certificate.grown_separator` (branch 3), `READER` pins (HiGHS dual
simplex, 1 thread, tol 1e-9, box 1e4, margin cap 1.0, floor 1e-6 x feature scale), solver version, return-rows
digest and bounds kind in every log; `growth_campaign.ArmLearner.readings` and `disposition()` (7.7, 7.8). Point 9:
the G3 thread has since fixed `current_keys` to read afferents (PR 23 e6942f38, its own dated change) and
`diagnose` refuses units without their queue (be5c56c9); the reader also refuses afferents that are not the
learner's own queue. G3 arms carry an empty return port (red). Reds in `tests/test_g3_separability_reader.py`:
R1 (learner bytes), R2, R3 (SHAM, Dale, outside the span, outside the cone), R4, R5, R6, R7, R8, NACA, E-vs-teach,
lake bytes and no sink call on a REAL Brain's learner, disposition rule. `test_capacity_certificate`'s
`test_diagnose_reads_the_grown_segment` now expects R6's refusal (a shadow segment), the one existing pin moved.

**Finding (copy hygiene).** `copy.deepcopy`'s memo cannot strip a plain function sink: functions are atomic and
are returned before the memo is read, so a copy would SHARE a lambda/closure sink. The reader's copy sets every
sink to None after copying (red). `separating_witness`'s copy (G3 thread's 92519df5) strips the Brain's bound
method correctly but would share a plain-function sink; reported to its owner, not changed here.

**Point 12, cost (cloud box, 4 cores, one diagnosis):** c1d with the 2-unit witness (32 taught items, 9 labels):
0.30 s for one LP plus one deep copy. The LP has K x (N + U) + 1 variables and N x (K - 1) rows, so it grows with
taught items times labels, not with the lake; re-measure before the build reaches the live brain.

**Confirmed by both (B ~10:13Z, A ~10:13Z at df3dd915); folds:**

- **The reader owns its taught set (B, medium; reader-side fix).** `diagnose(..., taught=(texts, labels))` is
  required with grown units and refused without them or empty; E and the cone are built on the taught items, the
  margin constraints on the diagnosed items; the log records `taught_digest`. `ArmLearner.diagnose` passes its own
  teach split (`problem.teach_epochs(seed, 1)`). Red: missing/empty refused, the arm's digest matches, and swapping
  the taught labels on ii.twin turns the cone away (UNRESOLVED). The live adapter's units/queue fix (G3 thread) must
  pass its pre-frozen teach schedule's items here.
- **Disposition reads a terminal snapshot (B, low).** `run_arm` stores `arm.terminal_readings` at the terminal
  turn; `disposition` reads only that and refuses an arm without one. Red: a diagnosis after the run (report, C9)
  appends a reading and the label does not move.
- **Grown outputs are also direction-limited (A), and the sign-only bound cannot over-read.** The grown deposit
  runs inside the same `_deposit` with the same label and sign as the frozen one (`posed_problem.py:982-990`), so
  out_u,k can only rise if unit u fires on some taught item of label k, and only fall if it fires on some taught
  item of another label. The program allows any move within the sign. A blocked move never helps a constraint: if u
  fires on no label-k item, raising out_u,k raises v_k only on items of other labels y (each constraint there is
  v_y - v_k >= m), so it can only hurt; if u fires only on label-k items, lowering out_u,k lowers v_k only where k is
  the target, so it can only hurt. Any separator the program finds therefore stays a separator with those moves
  undone, and the real-reader check runs on it either way. (A's check, recorded; the claim stays "expressible under
  the rule's constraints".)
- **The shared plain-function sink in the old frozen-only witness (B, low)** is fixed and recorded in the follow-on
  witness amendment, not here.
