# G10 capacity family, why-not-learned look N-A: CRITERIA (r0, 2026-12-06)

Status: r0, criteria only, for A+B (next rung N, decided 06:31Z; G3 consulted as certificate owner). REPORT ONLY.
No new run, no seed. Nothing is read before both reviewers confirm this text and the build sha. UNCERTIFIED.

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
   - Record the full-state digest (`learner_state`) beside it.
2. **Diagnose on the merged tree** (PR 44 head named in the build line).
   - Load the pickle and recompute the full-state digest. It must equal step 1's digest byte for byte; otherwise
     the run reads **HAND-OFF NOT IDENTICAL** and nothing of it is read.
   - Then run `capacity_certificate.diagnose(learner, texts, labels, units=segment, afferents=<own queue>,
     taught=(texts, labels))` once, on a detached copy.

Feasibility (seed 11, smoke only): a seed-11 end state handed from dd835f59 to PR 44 03be7dfe kept its digest
(1ed8e6ec...) and diagnosed SEPARABLE with the stack-ON label.

## Per run, recorded

- diagnosis kind and the log's `why`, `label`, `reader_config` (stack, bounds, w_max, levels);
- the LP `margin` and `box_contact`, against the reader's pinned floor (READER margin_floor 1e-6 x scale;
  margin_cap 1.0);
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

## Reading the hypothesis (flagged for A+B before data)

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
