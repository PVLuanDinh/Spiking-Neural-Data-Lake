# G10 capacity family, why-not-learned look N-A: CRITERIA (r2, 2026-12-06)

Status: r2. r0 (f9328c97) confirmed with changes 06:34Z (hand-off, marked [H]); margin rule RULED M-M 06:35Z
with G3's facts and hand-off additions (marked [M] and [G]). Build and read wait for A+B's confirm of r2 + the
build sha.

**Build: PR 44 c93306a9** (A+B 06:45Z/06:46Z folds; was 21dc3278). `instruments/g10_why_not_learned.py` (blob
acac79caf1280cb8b7412cd842d28007f3de9b8c)
plus `instruments/g10_latency_look.py` (blob a82491f58eaa92348714cd7b65941b11b2fd7464), both overlaid on
dd835f59 for the dump step. Commands:
- in the scratch worktree, `python -m snn_data_lake.instruments.g10_why_not_learned dump <spent arm-path
  rows.jsonl> <dir> 9920` (and 9921);
- on PR 44 head, `... diagnose <dir> <baseline rows-9920.jsonl rows-9921.jsonl> <out rows>`, then
  `... read <out rows> <dir>`.
Rows go to evidence/g10-capacity-why-not-learned-na/ (pickles stay out of git; their sha256 is on every row).
Cross-tree seed-11 smoke on this build: hand-off IDENTICAL, SEPARABLE, margin 1.0 (CAPPED), w_max 4.0, scale
0.882, max |grown out| 1.93.
REPORT ONLY. No new run, no seed. UNCERTIFIED.

**Label: "why-not-learned look N-A, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds".**

## Hypothesis (written before data; NARROWED to margin only [M])

One-step timing lifts leave only a small separating margin inside the band the learner can hold.

The link from margin to steps (learning rate x steps per attempt) is NOT written here. So this look does not
claim that R-STDP cannot reach the margin within the attempt budget. It reads the margin only.

## Runs read

**Reference (added in r2):** the 3 solved TARGETED runs (9920 w0.i10, 9920 w0.i30, 9921 w1.i70) are read the
same way. They are the reference the hypothesis is judged against, reported apart, and are not counted in the 48.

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

**After load, also [G] (G3's additions, accepted by A):**
- (a) the codec digest equals the one recorded on dd835f59 (above);
- (b) the loaded learner reproduces the recorded run-end reads: `route_text` on every item, on a detached copy,
  equal to the reads recorded on dd835f59;
- (c) the stack's cascade digest (`cascade_digest`) is recorded before and after `diagnose`, and
  `stack_stale(diagnosis, learner)` must be False;
- (d) the stack is stored by state, not by closure: no function object with a closure is reachable from the
  pickled learner. The put-back closures do not deep-copy. Cell `a` carries none, and any found reads
  HAND-OFF NOT IDENTICAL.

Any failure of (a)-(d) reads HAND-OFF NOT IDENTICAL; nothing of that run is read.

**Overlay files:** on dd835f59, `instruments/g10_latency_look.py` (the baseline's replay) and the N-A file,
both new files; `git status` shows those two and nothing else.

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

## Reading: RULED M-M (A, 06:35Z; G3's facts as certificate owner)

**G3's facts (PR 23 HEAD, PR 44 03be7dfe):**
- The margin variable is bounded [0, margin_cap 1.0]; the cone sits in [-1e4, 1e4].
- The stack branches also bound |w| <= w_max, but only when `stack_basis` returns w_max.
- So a margin below 1.0 is the exact maximum and can show "too small". A margin of 1.0 means only ">= 1.0".
- On a scale-free program (w_max None, stack OFF, free w), any separator rescales to 1, so 1.0 says nothing.
- The builder's line reading (r1, above) agrees: grown outputs sit inside the box only.
- The seed-11 smoke's log had `reader_config.w_max` 4.0, so a band was in force there.

**Per run, reported:**
1. SEPARABLE (accepted) or UNRESOLVED (with `why`), or CAPACITY = INSTRUMENT FAULT to G3.
2. Certificate margin, with the band in force on every row: `w_max` and the floor 1e-6 x scale, where scale is
   the certificate's own `max(|psp|, |phi|)`, recomputed by the instrument with the certificate's functions and
   written on the row.
3. **Normalised margin (fixed before data):** margin / (w_max x scale). It is reported only where `w_max` is not
   None.
4. Margin class:
   - **BELOW CAP** (margin < 1.0 with a band): the exact maximum, read against the floor;
   - **CAPPED** (margin = 1.0 with a band): ">= 1.0";
   - **NO BAND** (w_max None): certificate margin NOT INFORMATIVE.
5. The learner's own run-end per-item margins (from the baseline rows): the minimum over the four items, set
   against the 3 solved runs' minima (0.119, 0.188, 0.108 from the signed r1 read).
6. B's 2 runs listed apart.

**Hypothesis line, per run (fixed before data):**
- **NOT RESOLVED:** the run's only certificate evidence is CAPPED or NO BAND, or the reference is unusable (any
  of the 3 solved runs is CAPPED or NO BAND).
- **SUPPORTED:** BELOW CAP, and its normalised margin is below the smallest normalised margin of the 3 solved
  runs.
- **NOT SUPPORTED:** BELOW CAP, and its normalised margin is at least that smallest solved value.
- UNRESOLVED or HAND-OFF NOT IDENTICAL runs carry no hypothesis line. They are counted.

The learner's own margins (item 5) are reported beside the line, not folded into it.

**Grown outputs (A+B 06:36Z) [O]:**
- Every row records `max_out_reached`, the largest |grown output weight| on the run-end learner. It also states
  the bound in force: label inputs |w| <= w_max, grown outputs "unbounded in grown outputs (box 1e4, Dale's
  sign)".
- In this LP every certificate margin is obtained with grown outputs bounded only by the box. So every margin
  carries the label "unbounded in grown outputs" beside it, and a margin bought by output magnitude is visible.
- BELOW CAP margins stay readable against the floor, as ruled.
- Builder's reading, flagged for A+B: the label does not change the M-M hypothesis line. A CAPPED margin already
  reads NOT RESOLVED. A BELOW CAP margin is an exact maximum even with unbounded outputs, so a small one is
  small with outputs free as well.
- `band_margin` (G3's follow-up) bounds inputs AND grown outputs by w_max; a run-dependent bound is refused as
  circular.

**Owed measured check (A) [O]:** the largest |grown out| across the runs. The baseline rows do not hold output
weights, so it is taken from the N-A dumps: all 64 TARGETED runs of both seeds are dumped (the 13 no-lift runs
too, for this number only; they get no certificate read). SHAM's grown outputs are held at zero by construction
and are not dumped. The earlier G10 testbed rows (row 3, the PC-A fixtures) did not record output weights. They are not covered here, and that is disclosed in the result.
The maximum and the per-run values are reported against w_max 4.0. If outputs sit far above w_max, that is a
line for Luan (via A+B).

**Reference rule (A+B 06:45Z; stricter stands) [R]:**
- Each of the 3 solved references is tagged "exact" (BELOW CAP) or "lower bound" (CAPPED); the result says which
  were capped. Fewer than 3 usable references (BELOW CAP or CAPPED) reads NOT RESOLVED, tagged "reference: fewer
  than 3".
- **SUPPORTED:** an unsolved run that is SEPARABLE and BELOW CAP, with no box contact, whose normalised margin is
  below the smallest reference value (exact or capped lower bound).
- **NOT SUPPORTED is not issued in N-A.** A run at or above a reference reads NOT RESOLVED. Where it is at or
  above an exact reference it carries the tag "at or above an exact reference", for the band_margin follow-up.
- **Box check (B):** the certificate's `box_contact` (any LP variable at +-1e4, grown outputs included; stricter
  than outputs only, since the LP solution vector is not logged) reads NOT RESOLVED.
- CAPPED or NO BAND runs read NOT RESOLVED. The margin class reads `READER["margin_cap"]`, not a literal.
- Reds: a CAPPED reference with a run below it reads SUPPORTED; a run between a CAPPED and an exact reference
  reads NOT RESOLVED; a box-bound run reads NOT RESOLVED; fewer than 3 references reads NOT RESOLVED.

This supersedes the SUPPORTED / NOT SUPPORTED lines of the M-M section above.

**What the LP holds (settled by A from code, capacity_certificate.py lines 600-700; row text `lp_holds`):**
BELOW CAP is the exact maximum over label weights and grown outputs inside the box, not for the outputs as they
stand.
- Variables: the label weights (w0 + eligibility cone + stack basis, |w| <= w_max) and every active, non-silent,
  eligible grown output, in [0, 1e4] by Dale's sign (lines 662-670).
- Fixed at run-end values: silent or ineligible grown outputs.

The "unbounded in grown outputs" label stays on every row.

**Owed follow-up (dated):** G3 builds an opt-in, report-only `log["band_margin"]`: the uncapped band margin,
with the judged result byte-identical when the flag is off, after the fork merge. A dated follow-up then reads
the hypothesis on it.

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
