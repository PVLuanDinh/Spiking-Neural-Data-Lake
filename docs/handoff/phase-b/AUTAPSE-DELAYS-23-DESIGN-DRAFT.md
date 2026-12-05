# D4 Phase B: autapse delays 2 and 3 (DRAFT design, 2026-12-05, for reviewers C and D)

Status: FOLDED after C and D's round 2 (three rounds, both signed; coordinator relay 2026-12-05 10:20Z). Section
"Decided" below supersedes P4 and P5 where they differ. Pre-data. Branch claude/project-thread-mk8trc, UNCERTIFIED.
Context: debate item 2 (DEBATE-ITEMS-2-1205.md) built delay 1 only (1b2c1c32) and made delays 2-3 their own row,
because a delay of 2 or more leaves bundles in the KernelTick delay rings across a percept boundary, and three
paths refuse whenever a ring holds a bundle: `KernelLsmPool.fingerprint()` (recurrent_pool.py ~988),
`apply_join` (~917) and the leave path. Engine saves call `fingerprint()` through `reservoir_carrier`, so any
spec naming delay 2-3 would make the live brain unsaveable today. That is the hard reason this design must land
before any spec carries a delay above 1.

Facts read from the code (kernel_tick.py): a bundle key is (pre, partition, delay), partition = post % P, routed
on a spike into slot (tick + delay) mod (max_delay + 1) and drained one tick early into the partition's int64
accumulator. The k-table is all delay 1, so after a tick every bundle left in a ring is an autapse self-edge
bundle: posts = [unit], one quantized weight. Adding unit N does not move any existing unit's partition.

## Proposals (each with its red)
**P1. Weights.** Delays 2 and 3 get their own keyed vectors, key ("autapse", recording_seed, unit, d), d in
{2, 3}, uniform(-0.9, 0.9), Dale-signed, exactly as delay 1. Present in params() and both fingerprints only when
the spec names autapse. Red: every delay-2/3 weight zero must fail the parity check below.

**P2. Ring size fixed by the spec, never by the edges.** A pool whose spec names autapse compiles its table with
max_delay = 3 passed explicitly (compile_bundles already takes it), so a pool whose delay-3 weights round to 0
cannot shrink its rings. Cost: 4 ring slots per partition instead of 2; memory O(P), independent of N.

**P3. Ring-content fingerprint, independent of P.** fingerprint() stops refusing on in-flight bundles and instead
folds in the sorted, de-duplicated triples (offset, pre, delay), where offset = slots until delivery relative to
tick_index. De-duplicating over partitions makes it P-independent: which units fired and the table's delays fix
the set, P does not. The bundles' contents are already in the fingerprint via the live edges. Reds: (a) two pools
equal in every carrier and differing only in one in-flight self bundle give different fingerprints; (b) the same
run at P = 1 and P = 4 gives the same fingerprint mid-flight.

**P4. Carry and restore.** The reservoir record gains `in_flight` (the P3 triples) and a restore re-routes them
into the rings at their offsets. Recommendation: bump the schema to d14.reservoir.v4 (honest version for a new
state member); v3 records restore with empty rings, which is exact for every pool built before this row since
their rings are always empty at a boundary. Red: save mid-flight, restore, and continue 200 ticks byte-identical
to the uninterrupted twin; a record with its in_flight removed must fail the fingerprint check on restore.

**P5. Join and leave with bundles in flight: narrow the refusal, never drop charge to a survivor.** Replace "refuse
if any ring holds a bundle" with "refuse if any in-flight key whose posts include a surviving unit would resolve to
different (posts, weights) under the staged table than under the live one". Since a join never touches an
existing unit's self-weights (the delay-1 join-coin red already shows this), joins pass. A leave of unit u drops
only u's own in-flight self-charge, which targets u alone, so no surviving unit loses charge (P4b: nothing a
surviving unit was owed is forgotten). The dropped count goes into the leave record. Reds: a staged table that
re-points an in-flight self bundle onto another unit is REFUSED; a leave's record names the self-charge dropped.

**P6. Parity reference.** Exact spike equality against growth/autapse_neuron.py AutapseNeuron(delays=(1, 2, 3))
on shared explicit quantized weights and fixed drives, with at least one self-sustaining unit, as delay 1 did.

## Alternatives considered (recorded)
- Keep the refusal and make callers drain the rings (zero-input ticks) before a save or join: changes state, and a
  self-sustaining autapse unit may never drain, so a save could wait forever. Rejected.
- Store in-flight charge by value (a future-accumulator buffer per offset) instead of keys: P-dependent and a new
  kernel buffer; the key form already resolves against the live table, which P5 keeps unchanged. Rejected.
- Keep schema v3 with an optional `in_flight` member: smaller change, but an older v3 reader would silently restore
  without it. Weaker than P4's bump.

## Questions for the reviewers
1. P4's schema bump (v4) versus an optional v3 member.
2. P5's narrowed refusal, in particular dropping a leaving unit's own self-charge.
3. Whether the share-past-threshold disclosure and constant-threshold statement from item 2 carry over unchanged.

## Decided (C and D, 2026-12-05 10:20Z), supersedes P4/P5 where they differ
**(a) Schema.** v3 keeps the meaning this branch built (`models` alone). ONE v4, defined once by one owner, the
restore thread (PR 38), in one commit this branch cites: `models`, `structure_watermark` and `in_flight` all
required; an empty `in_flight` is valid; a v4 record missing any member is refused. A v3 record reads as watermark
by size match with rings empty, except that a v3 record on a home whose journal holds a leave row for that pool is
refused (red); v2 as before. The commit that cites v4 corrects the comment at engine/brain.py:102 ("ONE v3 with
D3's watermark"). An older build refusing v4 is a one-way door in the restart plan: Luan's call. Losing: one v3
redefined; optional members; a bump per branch.

**(b) Leave.** A leaving unit's in-flight self-charge MUST be dropped and its self-weight entries zeroed. Red: a
self-sustaining autapse unit leaves and never fires again over 200 ticks (delay 1 too; owed where PR 33 meets
PR 31, which holds the leave path). The leave row carries a digest of the dropped charge in a stated canonical
byte form (dtype, byte order) and the self-weight values it zeroed; on an un-leave the keyed stream wins and a
mismatch refuses. Two replays from the same record give the same digest (red); a replay from an older record may
differ, which is logged and never refuses. Losing: count only; digest with an equality check.

**(c) Also decided.**
- The narrowed join refusal (P5) lands together with the carry, not before.
- Restore order: structure up to the record's size, then carriers and in_flight, then the remaining rows.
- "Bundle contents are already in the fingerprint" is a CHECKED precondition: an in-flight bundle that is not an
  autapse self bundle of delay >= 2 (a delayed non-self edge) refuses.
- Ring size enters the params fingerprint only when the spec names autapse; red: a pool with no autapse keeps
  today's fingerprint exactly.
- The staged-table comparison covers delay and ring size.
- A reset copy has empty rings and accumulators (red).
- Save / restore / continue red at every offset after a spike.
- A separate "a tick is running" guard replaces the fingerprint's ring refusal.
- Disclosures carry over, with the share past threshold on the three-delay sum, the count of self-sustaining units
  per delay, and the measured share that never stop firing.
- The join-coin and feed-law reds extend to all three vectors.
- The first live save with delays above 1 is Luan's.

## Build order on this branch
Now (needs no v4): P1 weights for delays 2-3; P2 ring size from the spec; P3 fingerprint with the checked
precondition and the tick-running guard; ring size in params only with autapse; reset-copy red; P6 parity;
join-coin and feed-law reds over three vectors. Until v4 lands, the reservoir carrier refuses a pool with a bundle
in flight (today's behaviour kept), and joins keep today's refusal.
After PR 38's v4 commit: carry/restore, the narrowed join refusal, the save/restore/continue reds, the brain.py:102
comment. Where PR 33 meets PR 31: the leave drop, digest and its reds.
