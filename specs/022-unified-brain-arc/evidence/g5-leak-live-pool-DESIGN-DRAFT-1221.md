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

## 6. r1: lens B folds (dated 2026-12-21; read against main b4480db3). Where 6 and sections 1-5 differ, 6 wins.
**Mode.** Carry only. On main the posed path runs carry alone (OwnedPartDReader refuses other modes,
posed_problem.py:440), so neuter_carry is dropped from this row. It stays a fixture-only result (section 22 of the
follow-ups doc). The frozen carry bars are kept (slow >= 0.90, gain >= +0.10, sign rule), with no per-seed floor:
with 32 held probes, a seed whose true rate is 0.95 falls below 0.90 with p 0.074, so 2 of 16 below is noise. If
per-seed reliability is wanted, the pre-registration adds held probes per seed instead.
**No-harm reader list.** It is regenerated from the pinned census RESERVOIR_READ_SITES
(growth/feed_readout.py:950-1015) at freeze. On today's main the only live readers are the posed actors' readers
(posed_problem.pool_readers, :787-790), each an OwnedPartDReader in arm RSTDP_D or RSTDP_BRAIN. E.S1 is not on
main. No-harm = R in both arms on its own registered problems, with the base-minus-0.03 / 0.95 rule per arm.
**Joins.** The count is fixed and the same in both arms, and no join happens during the judged stream (main makes
no live joins, and R refuses joined lines, posed_problem.py:484). To cover a grown pool, the pre-registration
names a number of joins per seed made BEFORE the stream, through join_fed_unit with the coin off and the same
rows in both arms. Joined units take their slow bit from the same keyed rule (N3).
**Wake feed (B LOW).** With no joins, the wake feed changes nothing a reader sees: a posed read forks the pool,
resets the carriers and zeroes the count. The row states this. Its arms differ only in the decay vector.
**N6, N7 (with the kernel thread).** N6: the vector survives deepcopy and reset_carriers. N7: fail closed via
params() only when a mask exists.
**N8 (MEDIUM, mine): cells.** The posed registry has i.S1C0 with delay_turns 1 only (taught_problems.py:293-295),
and the reader refuses unregistered problems (posed_problem.py:416). Chosen: register the F=16 and F=64 cells
(delay_turns 16 and 64) in the posed registry as a reviewed build item, flag-free (a registry entry changes no
existing problem's bytes, with a red that existing entries are unchanged). Its owner is the posed-registry owner
(T131), or me if they agree. The alternative, running off the posed path, would not test the path this row is
about.
**ENV (B LOW).** ENV adds neuron_models, p_parts and threads, and read.py pins them. Slow counts are recomputed
from the keyed rule (N3) for the claimed block before the run and pinned in read.py, as in 21.3.
**Waiting:** lens A's read of r0; vrls r1 landing (flag off); N1-N8 built.
**Cells the row runs (exact list, for T131's registry build of N8).** Two cells, both i.S1C0:
- i.S1C0 at delay_turns 64 (judged);
- i.S1C0 at delay_turns 16 (no-harm for vrls).
i.S1C1 is dropped from this row: it was report-only on fixtures and says nothing either way, so it needs no
registry entry. R's no-harm cells are its own already-registered problems (census list at freeze).
