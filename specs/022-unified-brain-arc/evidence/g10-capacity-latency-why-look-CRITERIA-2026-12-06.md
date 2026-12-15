# G10 capacity family, latency why-look on the arm-path solves: CRITERIA (r1, 2026-12-06)

Status: r1. r0 (b554ee48) was confirmed by A+B for build and one replay with eight folds (relayed 04:58Z); r1
folds them (marked [F1]-[F8]). REPORT ONLY. Nothing is replayed before both reviewers confirm r1 and the build
sha. UNCERTIFIED.

**Build: PR 44 bb575d60** (was 3e94777d at r1; A+B cleared r1 05:10Z with A's condition folded here),
`instruments/g10_latency_look.py` (git blob 50cf5340810c4545eb9006b281f4d64dccac7096,
sha256 e8162f6d1b950334225ba6d77e252e141097586527f58d2ee6a8b4df72aaaae2), tests
`tests/test_capacity_latency_look.py`. Replay command, in the scratch worktree, once:
`python -m snn_data_lake.instruments.g10_latency_look <spent arm-path rows.jsonl>
evidence/g10-capacity-latency-why-look/rows.jsonl` (the runner refuses an existing rows file).

**Label: "latency why-look, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds".**

## Purpose

Find out whether item-dependent latency is a real route to separation. If it is, "fires on S" is the wrong measure
of lifting, and that has to be known before any source design is judged.

The signed arm-path look had 3 TARGETED solves. In each, every admitted unit fired on all four items or on none, so
no unit fired on a lifting set. The mechanism was NOT MEASURED because the rows record firing, not latency.

## Targets (spent seeds, read as exposed data; no new seed)

| seed | world | id | units at solve | recorded firing sets |
|---|---|---|---|---|
| 9920 | 0 | gen.cap4r.v1.w0.i10 | 18 | 11 on all four, 7 on none |
| 9920 | 0 | gen.cap4.v1.w0.i30 | 18 | 12 on all four, 6 on none |
| 9921 | 1 | gen.cap4r.v1.w1.i70 | 9 | 4 on all four, 5 on none |

## Replay (deterministic; identity first)

- Each target's TARGETED run is replayed with `arm_run(seed, pid, "TARGETED")`, with the same values as the spent
  run and seeds 9920/9921.
- **Tree: the spent run's tree, dd835f59** (= 811796ea), **tree hash 3c96368bdbd543953ff36b3cfde7982c4e6f2a69**
  [F2]. A scratch worktree at dd835f59 gets only the why-look instrument file overlaid (the blob above, a NEW
  file; `git status` shows that one untracked file and nothing else); no engine, certificate or instrument file
  changes.
- **The overlay only records and changes no behaviour** [F2]. It swaps `arm_run`'s recorder for a subclass whose
  only addition is: after an attempt returns solved, call `measure` (pure reads; the reader's answers and drives
  on a detached copy) and keep the result. The identity check below is what proves it changed nothing; a red
  (mutation-checked: a planted weight change inside `measure` turns it red) pins that `measure` leaves the full
  learner state digest unchanged. **A's condition (05:10Z):** on each real target the replay row records the
  learner's full-state digest (`learner_state`, every attribute + stack + RNG) immediately before and after
  `measure`; if the two differ the target reads **NOT READ** (measure moved the state).
  - Why not the merged head: 649c04ba carries PR 23's stack-ON carried certificate (f14fb5e2). The certificate
    changes the loop's diagnoses on stack-ON learners. Where the spent run read UNRESOLVED, it can now read
    SEPARABLE, so the merged tree takes a different growth path and would not reproduce these solves.
  - Only dd835f59 can reproduce them byte for byte.
- **Identity red before anything is read** [F1]. The replayed `arm_run` row must equal the spent TARGETED row
  (g10-capacity-arm-path-look/rows.jsonl) on EVERY existing field, byte for byte as canonical JSON (sorted
  keys), including by name: the state, the reading, the readings (every diagnosis as kind, size, lift-witness
  size, why), the solved flag and future_solved, the attempts (size, epochs, every epoch-end read, solved), the
  units admitted, every unit's id, firing set and selectivity, the stop reason, the ledger. The overlay adds
  fields only, in a separate record beside the row; it never writes into the row.

  Any difference: the target reads **"REPLAY NOT IDENTICAL"**, the differing field names are listed, nothing of
  it is read, and it is reported.
- **One replay per target, no retries** [F8]. A crash reads **NOT READ** for that target (the exception text is
  recorded); it is never re-run.

## What is measured, on the learner at the solving attempt's end [F5]

The read point is the learner state at the end of the solving attempt: the same state the solve decision read
(recorded inside `attempt`, right after it returns solved, before `future_solved` or anything else runs). Any
other state is not read. If more than one solving attempt is recorded, the count is reported and the last is
read (the loop stops at the first solve, so one is expected).

- **Latencies:** per admitted unit, its latency on each of the four items (`latency(u, code, tau)`, None = no
  spike).
- **Drives:** per item, the grown drive per label (the segment's contribution through its output weights, as the
  reader sums it) beside the frozen drive per label, and the item's margin.
- **The two key sets:**
  - **Real keys:** `current_keys(learner, texts, units, afferents)`, the certificate's own lift with the units'
    real latencies.
  - **Flattened keys** [F6]: computed from the SAME latencies (the real keys themselves) with only the times
    dropped: ("g", j, t) becomes ("g", j, 1) when t is not None, ("g", j, None) stays. The two key sets differ
    in nothing but timing. This is exactly the form the smallest-k search uses; the firing sets are unchanged
    by construction.
- **The real reader's answers:** `route_text` on each of the four items, on a detached copy at the read point.

## What counts as "latency separates" (fixed before data)

**Real-keys side [F4]:** the separator is in hand: the solved learner's own weights. It is cited by checking
that the real reader (`route_text`, at the read point) reads all four items right; the real keys' Farkas result
is recorded beside it. **Flattened side:** the exact rational Farkas witness (`farkas_witness`, then
`check_farkas`), as written.

Labels, checked in this order; each target gets one label; no pooled claim:
1. **NOT READ** [F8]: the replay crashed, no solving attempt was recorded, or the digest moved around
   `measure` (A's condition).
2. **REPLAY NOT IDENTICAL** [F1]: any field differs.
3. **INSTRUMENT FAULT (routed to G3, the certificate's owner)** [F3]: the real reader does not read all four
   items right at the read point, OR the real keys still carry an exact Farkas witness. All three targets were
   solved, so the real reader read every item right; a witness on the real keys would mean the certificate
   contradicts an observed solve. That is a fired check (key extraction or the lift), never a neutral report.
   Also a fault: flattened witness, no real witness, but no unit with unequal latencies (equal times per unit
   make the two key sets the same lift).
4. **NOT LATENCY (firing sets suffice):** the flattened keys carry no witness.
5. **LATENCY SEPARATES:** the flattened keys carry an exact witness, the real keys none, the real reader reads all
   four right, and at least one unit has unequal latencies across the items it fires on.

**If LATENCY SEPARATES appears on any target** [F7], the result note also states how many units have unequal
latencies across items, says those latencies come from the replay of these 3 runs only, and does not extend
the claim to the other runs. It says that "fires on S" undercounts lifting units
and that the source-design row must measure lifting with latencies. A count of 2 of 1,476 is then a lower bound on
lifting by firing sets only, not a measure of lifting.

## Not read

- Any other run.
- SHAM.
- The merged-tree behaviour.
- `combined`, the engine, the chat learner, PC-B, the port screen, the judged rung.

## Outputs

- Rows: evidence/g10-capacity-latency-why-look/rows.jsonl, one row per target. Each row holds the identity check,
  the latencies, the drives and margins, the two Farkas results with witness sizes, and the label.
- Reading: per-target labels.

## Sample size (P1)

A fixture why-look on exposed seeds, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: the 3 solves.
- Looks: one. Spending: none. Futility: none. Cap: the 3 solves.

## Dated amendment 1 (2026-12-06, owed by A+B 05:21Z): all 64 TARGETED + 64 SHAM runs, read at run end

Status: for A+B before any replay. REPORT ONLY. No seed; all data exposed. The r1 three-target read is signed
and unchanged.

1. **What changes: the read point.** r1 read at the solving attempt's end. Here every run is read at the **run's
   end**: the learner state when G3's `run_arm` returns, before `arm_run` builds its row. For a solved run that
   comes after the solve and after `future_solved` (learning OFF). The replay row records the full-state digest
   at the end of the LAST attempt beside the run-end digest, so any state change after the last attempt is
   visible.
   - The digest right before and right after `measure` must be equal. If not, the run reads NOT READ.
   - For the 3 solved targets, the run-end read is set beside r1's signed read. A difference is reported, not
     explained.
2. **Runs:** all 32 ids x 2 seeds (9920 w0, 9921 w1) x {TARGETED, SHAM} = 128 runs, in the spent rows' order.
   Tree dd835f59 (tree 3c96368b), scratch worktree, only the overlay file. Build: **PR 44 03be7dfe** (A+B folds
   of 05:27Z; was ac47d739), blob a82491f58eaa92348714cd7b65941b11b2fd7464, sha256
   b348a973a080b3438f94fd5dee53418b8f60f70bda2dc6963c5323b28ebe13d4.
3. **Identity rule unchanged:** every spent field, byte for byte as canonical JSON. A mismatch reads REPLAY NOT
   IDENTICAL; nothing of that run is read. One replay per run, no retries. A crash reads NOT READ.
4. **Per-unit lift (fixed before data), k\* = 1 form:** a unit lifts when adding its one key per item to the
   frozen lift leaves no exact Farkas witness. Two forms of the same latencies:
   - **latency:** ("g", 0, t), with t the unit's real latency on the item (None = silent);
   - **firing set:** ("g", 0, 1 or None).
   A unit lifting in the firing-set form also lifts in the latency form; the reverse need not hold.
   No selectivity filter is applied; the spent row's `selective` flag stays beside it.
   **Run-level lift (A+B 05:27Z, fold 1):** per run, also whether ALL the run's units' keys added together leave
   no exact Farkas witness on the frozen lift, in both forms (latency, firing set). The k\*=1 per-unit test can
   miss lifting that only a set of units provides.
5. **Reading, per arm (`readall`):**
   - runs read, not identical, not read;
   - units;
   - lifting units by latency and by firing set;
   - runs with at least one lifting unit, in each form;
   - runs whose whole unit set lifts, in each form;
   - **set lift** (fold 2): the whole set lifts but no single unit does, in each form;
   - **"lift present, not learned"** (fold 2): unsolved runs whose whole set lifts (latency form);
   - **INSTRUMENT FAULT, routed to G3 (fold 3, tightened):** ONLY a solved run whose run-level real (latency)
     keys still carry an exact witness. A solved run with no single lifting unit is legitimate joint lifting,
     not a fault. Solved runs whose reader misses an item at run end are counted beside, unlabelled.
   Unsolved runs carry no fault check.
   The latency-inclusive rate is reported as "lifting units by latency / units" per arm, with TARGETED and
   SHAM side by side. No test, no pooled claim across arms.
6. **Commands** (one per seed, in parallel), in the scratch worktree:
   `python -m snn_data_lake.instruments.g10_latency_look all <spent rows.jsonl> rows-9920.jsonl 9920` (and 9921),
   then `... readall rows-9920.jsonl rows-9921.jsonl`. Rows go to
   evidence/g10-capacity-latency-why-look-a1/.
7. **Not read:** why latencies differ; fragility; any merged-tree behaviour; `combined`; the engine; PC-B; the
   judged rung.

### Sample size (P1)

- Measured SD: none. Effect: none tested; report only.
- Target: 128 exposed runs. Looks: one. Spending: none. Futility: none. Cap: 128 runs.
