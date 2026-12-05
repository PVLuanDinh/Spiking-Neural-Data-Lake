# D4 Phase B: autapse delays 2 and 3 (DRAFT design, 2026-12-05, for reviewers C and D)

Status: DRAFT, pre-build, pre-data. Nothing here is built. Branch claude/project-thread-mk8trc, UNCERTIFIED.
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
