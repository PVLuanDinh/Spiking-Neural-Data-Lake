# G10 capacity family, why-not-learned look N-A: CRITERIA (r1, 2026-12-06)

Status: r1. A+B confirmed r0 (PR 28 f9328c97) with changes at 06:34Z: the hand-off is settled (folded below,
marked [H]), the margin rule stays OPEN until G3 answers which bound the LP applies. Not built; nothing read.
REPORT ONLY. No new run, no seed. UNCERTIFIED.

**Label: "why-not-learned look N-A, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds".**

## Hypothesis (written before data)

One-step timing lifts give separating margins too small for R-STDP to reach within the attempt budget.

## Runs read

The 48 TARGETED runs that held a run-level latency lift and did not solve, as signed in the 128-run baseline
(PR 28 d6a36461): the 46 "present, not learned" plus the 2 "read right at run end, not solved by the loop's
rule". The 2 are kept and reported in their own row.

## How the end state reaches the carried certificate

The stack-ON carried certificate lives on the merged tree (PR 44, carrying PR 23 f14fb5e2). The runs can only be
reproduced on the spent tree dd835f59. The certificate needs PR 23's stack code, which dd835f59 does not have, so
it cannot be overlaid there as one file. Two steps, both deterministic:

1. **Replay on the spent tree** (dd835f59, tree 3c96368b; scratch worktree; only the instrument file overlaid).
   - Use the same replay as the baseline, with the identity rule unchanged: every spent field, canonical JSON.
   - At run end, write a detached copy of the learner, its segment and its taught texts/labels to a pickle.
   - Record the canonical identity (below) beside it, and the pickle file's sha256 [H].
2. **Diagnose on the merged tree** (PR 44 head named in the build line).
   - Load the pickle and recompute the canonical identity with the same code. It must equal step 1's byte for
     byte; otherwise the run reads **HAND-OFF NOT IDENTICAL** and nothing of it is read.
   - Then run `capacity_certificate.diagnose(learner, texts, labels, units=segment, afferents=<own queue>,
     taught=(texts, labels))` once, on a detached copy.

**One canonical identity function, the same code on both sides [H].**
- The identity is (a) sha256 of the codec's bytes, `json.dumps(learner.state_dict(), sort_keys=True)` (schema
  r2.v1), and (b) the full-state digest `g10_shared_weights.learner_state` (every attribute, stack and RNG,
  covering what the codec does not carry, such as the grown context). Both must match.
- That code is byte-identical on the two trees, so neither side uses its own variant:
  - `readout/interaction_learning.py` is blob 972a82fa8e5d8d94102420ce9b3e3a378002c55a on dd835f59 and on PR 44
    03be7dfe;
  - `instruments/g10_shared_weights.py` is blob e4349f3301a8282e5213dc4ca53c20b818546694 on both.
  - The build re-checks these blobs at run time and refuses if either differs.

**Class shapes [H].** For every object in the pickle (the learner, its stack and rules, every grown unit, and
anything else reached), its attribute set is compared with the PR 44 class it loads into. The PR 44 class's
attribute set is taken from a fresh instance built the same way. Any attribute present on one side and not the
other reads **HAND-OFF NOT IDENTICAL**. A default is never taken. Red: a planted extra attribute turns the
check red.

Feasibility (seed 11, smoke only): a seed-11 end state handed from dd835f59 to PR 44 03be7dfe kept its digest
(1ed8e6ec...) and diagnosed SEPARABLE with the stack-ON label.

## Per run, recorded

- diagnosis kind and the log's `why`, `label`, `reader_config` (stack, bounds, w_max, levels);
- the LP `margin` and `box_contact`, against the reader's pinned floor. On every row: the floor value in force
  (READER margin_floor 1e-6 x the run's scale, and the scale itself), the margin cap (1.0), and the weight band in
  force (the log's `w_max` and the output box) [H];
- whether the separator passed real-route acceptance on a detached copy (STACK_ACCEPTED);
- beside it, from the baseline rows: the learner's own run-end per-item margins (drives), the latency-lifting
  units and their latencies.

## Labels (one per run; fixed before data)

1. **NOT READ:** the replay crashed or is not identical, or the hand-off digest differs.
2. **SEPARABLE, accepted = LEARNING_RULE_DEFICIT on a timing lift:** a separator exists in the stack-ON reachable
   superset and passed real-route acceptance. The rule did not reach it.
3. **UNRESOLVED (clip / refused):** the certificate refuses. The `why` is recorded (for example, margin below the
   floor, nothing found under the bounds, a premise of the basis failed).
4. **CAPACITY on a run the baseline read as lifting:** a fired check (the baseline's lift and the certificate
   disagree). INSTRUMENT FAULT, routed to G3.

**B's 2 runs [H]:** 9921 gen.cap4r.v1.w1.i40 and 9921 gen.cap4.v1.w1.i10 (read right at run end, never stable;
run-end margins down to 0.015) are listed separately in the reading, beside the hypothesis, never pooled with
the 46.

## Reading the hypothesis: OPEN (A+B 06:34Z; waits on G3's answer about the bound)

**What the builder reads in the code (PR 44 03be7dfe, `growth/capacity_certificate.py`, `grown_separator`),
for the ruling:**
- **Label-neuron input weights, stack ON:** bounded by w_max. Lines 705-712 add `|w_ki| <= w_max` for every
  label k and input i, on the effective weight (eligibility rows times c, plus basis times b). The comment reads
  "inside the band no beaker clips". `w_max` is `cons._w_max` (line 547); 4.0 on the seed-11 smoke.
- **Grown output weights:** bounded only by the box, 1e4, with Dale's sign: `(0.0, box)` for an E unit (line
  670; `box = READER["box"]` at line 644), or fixed at their current value when silent or ineligible.
- **The c coefficients:** box bounds (lines 656-658), with the w_max rows above binding the resulting weights.
- **Margin:** `(0.0, READER["margin_cap"])` = (0, 1.0) (line 671).
- **Learner side:** grown output weights have no magnitude bound either. `chat_grown_deposit` applies only
  `clip_to_sign` (sign only; `grown_code.py` lines 165-171; `posed_problem.py` line 2053).

So a capped 1.0 means: at least 1.0 is achievable with label weights inside the w_max band, but with grown
output weights up to 1e4. A's and B's readings each match one half of the LP.

As written in r0, kept for the ruling:
- (i) the certificate's margin where below the cap;
- (ii) the learner's own run-end per-item margins against the 3 solved runs' margins. A: the primary measure of
  what R-STDP reached. B: context.
- B's alternative: judge only on a margin maximised with every weight, outputs included, inside a learner-held
  band (G3's report-only option); NOT RESOLVED without it.

Rule to be set by A+B after G3's answer; no read before.

## Earlier proposal (r0, superseded by the OPEN section above)

- The LP margin is capped at 1.0 (`margin_cap`) inside a box of 1e4. The seed-11 smoke returned exactly 1.0.
  When the cap binds (`margin == cap` or box contact), the LP margin says only "at least the cap". It cannot
  show "too small".
- So, as proposed, the hypothesis is read on two things:
  - (i) the certificate's margin, and only where it sits below the cap;
  - (ii) the learner's own run-end per-item margins, already in the baseline rows, set beside the solved runs'
    margins.
- **SUPPORTED** only if the SEPARABLE runs' certificate margins sit below the cap and below the 3 solved runs'
  margins. **NOT SUPPORTED** if the margins are at the cap or at least the solved runs'. Otherwise **NOT
  DECIDED**.
- A+B to rule whether a margin read with a bounded weight range (the learner's own |w| range) is wanted instead.
  That would change the reader's bounds, which is G3's code, so it is not proposed here.

## Not read

Why the rule fails; the fresh fixture look N-B (its own criteria, after this, with board-named seeds);
`combined`; the engine; PC-B; the judged rung.

## Sample size (P1)

A why-look on exposed data, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: 48 runs. Looks: one. Spending: none. Futility: none. Cap: 48 runs.
