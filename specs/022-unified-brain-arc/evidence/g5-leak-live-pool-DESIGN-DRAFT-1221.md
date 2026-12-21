# G5 follow-up: leak mix on the brain's live pool, read by vrls r1 on the posed path (DESIGN DRAFT r0, 2026-12-21)

Status: draft for lenses A+B. Nothing is built and no seeds are claimed. Follows the fixture-pool result in
g5-d1-followups-DESIGN-1215.md section 22 (MET; PR 25 e6c4f10a, with doc folds to 4abaf2ff).

## 1. Question
Does the same leak point (a seeded random quarter of units at 0.99; every other unit at the pool's lam) let
T131's vrls r1 reader, on the posed path, read the i.S1C0 cue after 64 filler turns on the brain's own pool?
The pool must be built by make_reservoir and fed through the wake path, with joins. Carry is judged.

## 2. Order (A+B)
1. **vrls r1 lands first, flag off** (T131 thread: ONLINE-RIDGE-READ-R1-DESIGN-1221.md). This row cannot start
   before then.
2. **Per-unit decay build, flag off** (proposed owner: the Phase B kernel thread). Section 3 lists what this row
   needs from it.
3. **The row** (section 4): fresh block, one read.
4. **Switch-on is a separate, later decision**, not part of this row. It needs a fresh brain or a refit from the
   journal for every learner that reads the pool, a retention red, and a switch-off path built first.

## 3. What this row needs from the per-unit decay build
- **N1 kernel input.** KernelTick takes a per-unit decay vector as a real input, not a scalar override.
  - Today the constructor takes one scalar (`float(decay)`, kernel_tick.py:468-475), and `model.integrate(...,
    self.decay, ...)` passes it to every (partition, model) group (:550).
  - The vector is indexed per group (`decay[m]`).
  - It is valid with several partitions and several model groups. The fixture's array override was shape-safe
    only with one partition and one LIF group.
  - The range check (0, 1] applies to every entry.
- **N2 flag-off identity.** A red shows that with the flag off (no mask) every tick is byte-identical to today's
  scalar path, including the pinned pool CRCs, on 1 and more partitions and on several model groups.
- **N3 keyed mask.** The slow mask comes from a keyed rule on (seed, unit id), not from a draw over the whole
  pool. Joined units use the same rule. The mask, its rule id and the slow decay value go into the reservoir
  record (`_reservoir_binding`, brain.py:191-207). A record written with no mask keeps its exact bytes.
- **N4 restart.** A red shows that kill and restart, including after a join, equal a live twin bit for bit
  (v, spikes, decay vector).
- **N5 read access.** The posed path can read the decay vector, so a row can check the realized slow count
  against the keyed rule (the equality check of 21.3).

## 4. The row (to be pre-registered after N1-N5 and vrls r1 land)
- **Pool.** The brain's own pool from make_reservoir, fed through the wake path with joins. The point is
  0.25 / 0.99, with no re-tuning.
- **Reader.** vrls r1 is the only judged reader. It reads float v at the probe, before reset_carriers, online
  in stream order, with lambda 1 (no forgetting).
- **Cells.** i.S1C0 at F=64 is judged; F=16 is the no-harm cell; i.S1C1 is report-only.
- **Modes.** Carry is judged (the live pool carries). neuter_carry is reported.
  - Open: should carry alone be judged, given that carry was the weaker mode on the block (0.949, 2 of 16 below
    0.90)?
- **Rules.** The 21.3 rules and order (VOID, NOT MET, UNINFORMATIVE, MET), with the 21.4 run binding (clean tree
  first, no resume, exit codes, pinned blobs, canary, redump).
  - The guards owed from lens A are added to read.py: every score finite, in [0, 1] and a multiple of 1/n_held;
    a duplicate row is VOID.
- **No-harm covers every reader of the pool.** That includes spike readers: the incumbent posed reader R, the
  E.S1 event reader and the learners that read the pool, at F=16 and on their own cells. A spike reader that
  loses more than its bar is NOT MET, even if vrls gains.
- **Block.** A fresh block, claimed through the coordinator, with size and power restated from the 21.3 sign
  table.
- **Scale line (report).** RLS P is O(N^2). The row states the pool width and the memory and time per update at
  that width.

## 5. Open questions for lenses A+B
1. Is carry alone the judged mode (above)?
2. The no-harm reader list: which learners count as reading the pool on today's main?
3. Should joins during the episode stream be fixed (a set count per seed) or left to the wake path as it is?
