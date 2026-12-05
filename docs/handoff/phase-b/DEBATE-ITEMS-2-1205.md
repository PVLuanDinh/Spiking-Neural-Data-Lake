# D4 Phase B: two open design items for reviewer debate (2026-12-05, round 1 input)

Branch claude/project-thread-mk8trc at 092d9657, UNCERTIFIED, NOT TO MERGE. The ports already built (ALIF, AdEx,
resonate, SRM, Izhikevich) are in their owner modules with R4 parity tests (tests/test_phase_b_models.py). Neither
item below is settled by the D4 PREREG text or by A22. The standing rule (owner, 2026-12-05 08:39Z) applies: research
and debate rounds, then the build proceeds on the reviewers' joint recommendation. Measurements are cloud numbers.

## Item 1. A1.B4's "scalar-before vs scalar-after, byte-equal" for the delegating scalar steps

**The text.** D4 PREREG A1.B4: "the owner's scalar `step` delegates to it as a one-unit call (parity test:
scalar-before vs scalar-after, byte-equal)". This is the P2 one-definition rule: after Phase B the dynamics have one
definition, the SoA function.

**What the build measured.** Byte-equality is out of reach for most owners, for reasons unrelated to bugs:

| owner | why scalar-after differs from scalar-before | byte-equal reachable? |
|---|---|---|
| resonate | none if the delegate keeps f64 one-unit arrays and the same operation order | yes |
| alif | the SoA writes f32 (kernel state); a dtype-generic SoA on f64 one-unit arrays matches | yes, with a dtype-generic SoA |
| izhikevich | the owner has no scalar step (only `simulate()`; the zoo adapter holds the state). The SoA uses coordinates shifted to rest (V + 65), so zeroed fields mean rest and need no per-model initializer at build, reset or join. The shift rounds, and this model amplifies any difference about 20x per spike at dt 0.5 (the overshoot feeds u). Measured: f64 shifting alone drifts 11 ticks over 10 000 ticks at drive 0.1 (counts stay equal) | no, at weak drive |
| adex | shifted coordinates (V - E_L) round differently, and `np.exp` and `math.exp` may differ by 1 ulp | no |
| srm | the scalar re-sums its whole input and fire history each step (O(t)); the SoA is the exact recursion (O(1)). Different floating-point sums | no |

**Options.**
- **A (recommended).** Delegate every scalar step to its SoA function (one definition, P2). Make the SoA
  functions dtype-generic, so a one-unit f64 delegate keeps f64 arithmetic. Replace "byte-equal" with: the
  spike trains are equal on each owner's own self-check drives (the self-checks then run through the
  delegate), plus R4 at N6's 99% with the first-divergence tick reported. Byte-equality stays asserted where it
  is reachable (resonate, alif). The red is the existing neuters (R4 fails at beta 0, b 0, omega 0, eta0 0,
  d 0).
- **B.** Do not delegate. Keep the scalar classes as independent reference implementations, and let R4 parity
  be the one-definition check. This leaves two definitions of each equation (P2 violation).
- **C.** Physical coordinates in the SoA (byte-equal for alif, resonate, izhikevich), plus a per-model rest
  initializer that KernelState runs at build, reset_carriers and join (rest is no longer 0). AdEx and SRM still
  cannot be byte-equal. This adds a per-unit write on every reset, which matters at 1e6-1e9 units.

**Question for the reviewers.** Is A an allowed replacement for an unreachable byte-equal criterion (P8: it
keeps reachable reds), or does the text force B or C?

## Item 2. Autapse as LIF plus self-edge (A1.B4, A1.N4, A22.6)

**The text.** "autapse -> RETIRED, its capability carried as LIF + self-edge built by the ONE assignment function
(A1.N4), parity A/B first"; N4: "the ONE assignment function writes the `model` field AND emits the self-edges into
the same edge list `_compile` gives `Synapses` ... no second construction path"; neuter = self-edge weight 0.
Unsettled: where the weights come from, what the registry entry is, and how the edges interact with lesion,
structure and joins.

**Proposed design (each point is a debate item).**
1. **Weights.** The NeuronSpec gains `autapse_seed`, required if and only if "autapse" is in `names`. It is
   bound in the spec record, so the v3 reservoir record and host_policy carry it (N5). Unit i's weights are
   `random.Random(autapse_seed * 1000 + i).uniform(-0.9, 0.9)`, one per delay in (1, 2, 3). This is exactly
   the zoo's `NeuronZoo.sample(n, seed)` draw for an autapse cell, so the zoo and the pool agree unit for
   unit. The alternative of deriving it from the recording seed (as shuf's `rule_seed` = recording seed +
   7_000_000) is also open.
2. **Registry entry.** "autapse" is LIF's three functions under its own name. Its fingerprint differs from
   LIF's only through the name in the crc head, which is enough for the `model` field to say which units
   carry self-edges.
3. **Scale.** The autapse weights are in threshold-1 LIF units, and the pool's THR is 1.0 (LSM_THRESH), so
   no rescale is needed. They are quantized at the pool's frac_bits like every other edge.
4. **Lesion.** `lesion()` zeros every recurrent weight. The proposal is that self-edges are recurrent and are
   zeroed too. The alternative is to keep them, as part of the unit model.
5. **Structure.** Self-edges enter `_live_edges`, the edge digests and D3's `structure_watermark`. A joined
   unit whose row names "autapse" gets its self-edges from the same function, at its own index (no second path).
6. **Cost.** Delays 1-3 raise the table's max_delay from 1 to 3, so each partition holds 3 ring slots, not 1.
   That is reported, not barred (A22.9 binds only the pure default).
7. **Parity A/B.** One kernel unit at decay exp(-1/5), THR 1, refrac 0, with its three self-edges, against
   `AutapseNeuron(delays=(1, 2, 3), seed)` on fixed drives. The red is all self-weights 0, which must fail.
   The 99% bar (N6) allows for the quantization of the weights.

**Question for the reviewers.** Accept 1-7 as proposed, or change any point?

## Outcome (rounds 1-3, reviewers C and D; round 3 SIGNED by both on every line, coordinator relay 2026-12-05 09:47Z)

**Item 1 (scalar delegation): option A as a dated pre-data amendment, with the union of both reviewers'
additions.** Those are: the one-step criterion as the test of "same equation"; the label "not parity-certified in free
run"; the 32-bit fixture comparison; weak and near-threshold drives chosen now; named non-equivalence with its
first-divergence tick; a planted-error sensitivity red; and the list of scalar-class consumers. No delegation happens
until the untouched scalar classes' outputs are committed as fixtures, with the generating script, at a named commit.
The text is in A23-SCALAR-REFERENCE-DRAFT.md.

**Item 2 (autapse), decided:**
- **Delay 1 only in the first build**, with parity against the one-delay reference. Delays 2 and 3 are their
  own row: they leave bundles in the delay rings across ticks, and fingerprint() (recurrent_pool.py:948),
  apply_join and apply_leave refuse whenever a ring holds a bundle. That row needs a fingerprint design for
  ring contents.
- **Layout:** one per-unit self-weight vector BESIDE the k slots, compiled into the edge list by the single
  assignment function. The join coin, the feed law and the k-table lesion rule stay byte for byte, with one red
  each showing that the join coin and the feed law never read or re-point the vector. Signed units carry their
  sign. The vector is persisted and is in the fingerprint, which is where the restore check lives.
- **Registry:** no second name. Units are recorded as LIF, and a nonzero vector entry marks an autapse unit.
  Accidental self-edges from draw_join in the k table stay ordinary edges.
- **Lesion:** keeps the vector and zeroes the k-table entries exactly as today. The record carries the count
  kept, and claims are worded "no recurrence between units; self-edges kept".
- **Seed:** no separate autapse_seed. The key is the string tuple ("autapse", recording seed, unit, delay). If
  the zoo's draw changes to this key, the consumer list and a dated note are needed before any pinned zoo
  number with autapse cells is re-read.
- **Parity:** exact spike equality on shared, explicit, quantized weights, with at least one self-sustaining
  unit.
- **Disclosures on both rows:** a share-past-threshold report and a constant-threshold statement. The D3
  interaction note stays.

**Recorded losing positions:** a second registry name with a restore check; a lesion that zeroes self-edges; an
explicit autapse_seed; a 99 percent bar; delays 1 to 3 in the first build.

**Item 3 (reading of "LIF rheobase (thr)"):** sent after round 1. Not yet ruled.
