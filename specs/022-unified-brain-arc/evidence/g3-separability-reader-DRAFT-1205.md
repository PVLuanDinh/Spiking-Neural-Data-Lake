# G3: a separability reader for grown segments -- DESIGN NOTE, DRAFT (2026-12-05), for the A+B debate

Status: design only. No code, no seed, no change to `growth_loop.py` or `capacity_certificate.py` before review.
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
