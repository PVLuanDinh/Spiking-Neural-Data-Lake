# D4 PREREG A22 (DRAFT): Phase B re-cut onto THE reservoir

Draft, 2026-12-05, cloud thread "Build the Phase B models part", branch claude/project-thread-mk8trc. PREREG TEXT ONLY,
no data. To be appended to docs/handoff/tickets/D4-DYNAMICS/PREREG.md (copy on claude/design-rows-docs-1205 fceb799e)
once both reviewers agree; A22 wins where it conflicts with anything above it. This is the "Phase B (its own
amendment, A2 or later, its own GO + AGREE, frozen before ITS data)" that A1.S and s6 require. Nothing in A0-A21 is
edited.

## A22.0 What changed since A21 (read from git, 2026-12-05)
- K (D11 + D4 Phase A, c0a45dfc) is OUT of ARC7 (D-470) and PARKED (D-484). It is not an ancestor of origin/main
  f37dd1bf. Its five commits cherry-pick onto f37dd1bf without conflict (branch claude/project-thread-mk8trc).
- D14 landed on main K-less: `Brain.reservoir = make_reservoir(seed)` is driven every awake tick, persisted as
  `reservoir_pool.json` (schema `d14.reservoir.v2`, engine/brain.py:97-205), restored at boot.
- Owner ruling 2026-12-05 (docs/handoff/RULING-THE-RESERVOIR-1205.md on PR 21): THE reservoir is `Brain.reservoir`;
  the posed-problem paths read from it; their own pools (`OwnedPartDReader` and every other door) RETIRE.
- Joins: a fed unit joins THE reservoir at its first survival, at sleep (PR 31, JOIN-CALLER-DESIGN-1205.md), through
  one `"join"` ledger row applied by `KernelLsmPool.apply_join`, replayed at boot by the same call.

## A22.1 Landing order (binding)
Phase B code is built on a branch stacked on K and lands only after K has landed, which is the owner's own word (it
is not delegable). A2.N-1's expiry clock starts at K's landing commit, not before. A22 claims nothing about K's A7
tick-cost bar: run4 was registered as the last try; any further K timing needs its own ruling.

## A22.2 Endpoint re-cut (answers Q1; replaces s4 Phase B "Endpoint" and E's "on a posed problem" route)
- **Pool:** every arm's pool is THE reservoir's construction, `make_reservoir(seed, neuron_models=<arm spec>)`, i.e.
  `make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(seed), "carried", window=0)` with the arm's model field
  written in `KernelLsmPool._start` by the ONE assignment function (A1.N1, A22.6). No posed-door pool is built.
- **Read path:** the posed problem reads a per-episode copy of that pool (the reservoir ruling's mechanism, built by
  the posed-door retirement row, ENGINE-BATTERY-OWED item 4). The campaign cannot run before that row is on the
  branch the campaign runs on; A22 does not build it.
- **Problem and readout:** the posed problem G5 Part D registers for its pool (Q1's proposal, unchanged), scored by the
  Brain-owned readout (`OwnedPartDReader`'s learner) on its registered held-out episodes, dev split only.
- **Unchanged from s4:** arms PURE / MIXED-R / SHUF (SHUF seed = recording seed + 7_000_000); d1 = MIXED-R - PURE,
  d2 = MIXED-R - SHUF, one-sided, alpha 0.025 each; pilot seeds 9401-9406; counted seeds 9500 + r; delta 0.02 (session
  call, N6); seq_sim.py pinned by D4 A9.3; n0 > 60 -> INCONCLUSIVE-BY-DESIGN; the dispositions; A1.B2's default change.
- **Where it runs:** Luan's machine under the heavy-run lock (the pinned host). Not in the cloud.

## A22.3 D14 A3.4 (ii): the brain's pool takes `models=` (decision)
`make_brain(neuron_models=spec)` -> `Brain.__init__` -> `make_reservoir(seed, neuron_models=spec)` ->
`KernelLsmPool(..., neuron_models=spec)` -> `_start` -> `KernelTick(..., models=registry_subset)`. Default spec
`("lif",)`: no model field, no extra key anywhere, byte-identical to K. Reason: THE reservoir is the only pool left
after the ruling, so a Phase B that skipped it would measure a pool the brain no longer has (E: scratch-pool artefact).

## A22.4 P4b carrier for long-time-constant fields (D14 A1.1 RE-BIND, A3.4 (iii))
ALIF `a` (tau_a >> one percept), AdEx `w`, Izhikevich `u`, resonate `y` are carried state. They travel in the
KernelState blob inside the kernel capture that `reservoir_carrier` already writes; a non-LIF state saves under the
field-list frame of A22.7. The reservoir binding gains a `models` key (names + behaviour fingerprints + the assignment
rule and its seed) ONLY for a non-LIF spec, with schema `d14.reservoir.v3`; a pure-LIF record stays v2 byte for byte.
A v2 record met by a non-LIF brain (or the reverse) is refused as bound to another build and KEPT, as today. Red:
save, restart in a fresh process, restore, then trains byte-equal (TickTrace.compare) and `fingerprint()` equal; the
same with `a` zeroed in the blob must differ.

## A22.5 Join rows carry the unit's model (fits PR 31's row)
The `"join"` record gains one optional key `model` (a registry name). Absent = `"lif"`, so every existing and every
PR 31 row means exactly what it means today. `apply_join` (the one live and boot path) reads it, refuses a name the
pool's registry does not hold, and starts the new unit's extra fields at the model's rest values (never inherited).
Which model a grown unit gets is the growth group's call (rung 3, P4d one grower); until a growth row decides, the
grower writes no `model` key and joined units are LIF. Disclosed: in a MIXED-R brain, grown units are LIF until then.

## A22.6 The assignment function, and growth
One function, called from `_start`, writes the `model` field from the spec: PURE = all lif; MIXED-R = s4's rank rule on
`w_in` row L2 norms of the units present at construction (K equal bands, band j -> SAFE port j in registry order);
SHUF = same counts, seeded permutation. It also emits autapse self-edges into the edge list `_compile` hands to
`Synapses` (A1.N4). Joined units (index >= the born N) are never re-ranked; their model comes from the join row only.

## A22.7 Frame naming (answers Q7)
Field-list keyed: a pure-LIF state keeps `kernel_state.v1` and its exact bytes; a state with extra fields saves as
`kernel_state.v2` whose blob carries its field list (`model` plus the extra fields present). A v1 blob restores into
the new code as all-LIF. Adding a model later never changes the pure-LIF frame.

## A22.8 Q3-Q5 taken as proposed
Q3: the kernel's LIF (integrates during refraction) is the surviving LIF; `LIFNeuron` stays equation owner until its
own cutover A/B. Q4: dendritic -> dated EXEMPT `wire` to D10; hh retired. Q5: POLICIES P2 "Worked merge" quote gets a
one-line dated pointer, settled by the reviewers' joint recommendation under the owner's 2026-12-05 delegation.

## A22.9 Cost at scale (reported, binding only as stated)
Section 7's <= 5% bar binds the PURE default (one group per partition = K's path, the same array object). The mixed
arms' tick cost is reported beside the verdict, not barred. Indicative (cloud, numpy, membrane step only): LIF + a 10%
ALIF index group costs +20% at 1e6 units vs +60-120% for per-unit parameter gathers, which this design does not use.

## A22.10 Never forgetting
Retiring the zoo adapters, `hodgkin_huxley`, and autapse-as-a-model deletes code, never a lake row. No assignment, join
or model change rewrites a past row.

## A22.11 Open for the debate
- E1. Endpoint: (a, recommended) Part D's readout on a per-episode copy of THE reservoir (above; smallest change to
  the frozen design, waits on item 4); (b) the default path's own consumer (grower features, D14 C3), no wait, but a
  new endpoint whose measured skill floor is unknown for this question.
- E2. Should MIXED-R also type grown units (a rule in this row), or leave that to the growth group (recommended,
  P4d one grower)?
- E3. Is K's landing to be asked of the owner now, with A22 attached, or after the Phase B pilot?
