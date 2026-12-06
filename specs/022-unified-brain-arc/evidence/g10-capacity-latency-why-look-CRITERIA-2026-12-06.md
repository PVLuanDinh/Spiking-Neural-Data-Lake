# G10 capacity family, latency why-look on the arm-path solves: CRITERIA (r0, 2026-12-06)

Status: r0, criteria only, for A+B (next rung S, decided by A+B, relayed 04:49Z). REPORT ONLY. Nothing is built or
replayed before both reviewers confirm this text and the build sha. UNCERTIFIED.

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
- **Tree: the spent run's tree, dd835f59** (= 811796ea). A scratch worktree at dd835f59 gets only the why-look
  instrument file overlaid; no engine or certificate file changes.
  - Why not the merged head: 649c04ba carries PR 23's stack-ON carried certificate (f14fb5e2). The certificate
    changes the loop's diagnoses on stack-ON learners. Where the spent run read UNRESOLVED, it can now read
    SEPARABLE, so the merged tree takes a different growth path and would not reproduce these solves.
  - Only dd835f59 can reproduce them byte for byte.
- **Identity red before anything is read.** The replayed row must equal the spent row (g10-capacity-arm-path-look/
  rows.jsonl) on all of these:
  - the state;
  - the units admitted;
  - every unit's id, firing set and selectivity;
  - every diagnosis as (kind, size, lift-witness size);
  - every attempt as (size, epochs, solved).

  Any difference: the target reads **"REPLAY NOT IDENTICAL"**, nothing of it is read, and it is reported.
- One replay per target. The replay is never repeated.

## What is measured, on the learner as the loop left it at the solve

- **Latencies:** per admitted unit, its latency on each of the four items (`latency(u, code, tau)`, None = no
  spike).
- **Drives:** per item, the grown drive per label (the segment's contribution through its output weights, as the
  reader sums it) beside the frozen drive per label, and the item's margin.
- **The two key sets:**
  - **Real keys:** `current_keys(learner, texts, units, afferents)`, the certificate's own lift with the units'
    real latencies.
  - **Flattened keys:** the same, with every unit's latency on every item replaced by the "fires on S" form,
    ("g", j, 1) when it spikes and ("g", j, None) when silent. This is exactly the form the smallest-k search
    uses. The firing sets are unchanged by construction.

## What counts as "latency separates" (fixed before data)

A target reads **LATENCY SEPARATES** only when all four of these hold:
1. the replay is identical;
2. at least one firing unit has latencies that are not all equal across the items it fires on;
3. the **flattened** keys carry an exact Farkas witness (`farkas_witness` with `check_farkas`): the items are
   inseparable with the firing sets alone;
4. the **real** keys carry no witness.

Otherwise:
- **NOT LATENCY (firing sets suffice):** the flattened keys carry no witness.
- **NOT SEPARATED ON THE LIFT:** the real keys still carry a witness. Then the solve came through something outside
  the lift, such as the teaching moving frozen weights the lift does not see, or the reader's real route. Reported
  with the drives, not explained.
- **NOT READ:** the replay is not identical.

Each target gets one label. No pooled claim is made.

**If LATENCY SEPARATES appears on any target**, the result note says that "fires on S" undercounts lifting units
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
