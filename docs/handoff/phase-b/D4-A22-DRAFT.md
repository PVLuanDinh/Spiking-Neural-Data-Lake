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
  d2 = MIXED-R - SHUF, one-sided, alpha 0.025 each; delta 0.02 (session call, N6); seq_sim.py pinned by D4 A9.3;
  n0 > 60 -> INCONCLUSIVE-BY-DESIGN; the dispositions; A1.B2's default change.
- **Seeds (replaces s4's 9401-9406 / 9500 + r, which collide with G3's confirmatory block 9400-9407 and its reserve
  9408-9415):** pilot 46_401-46_406, counted 46_500 + r, outside 9000-9999 (so outside G9's carve) and under the
  brain's 999,999 seed ceiling. A board claim for 46_401-46_406 and 46_500-46_599 is owed before the pilot; a clash
  found by that claim moves the block by a dated line, never after data.
- **What the episode can show (E1 disclosure, binding).** The fork is RESET at each episode boundary (F32, measured on a
  LIF pool), and `reset_carriers` rebuilds the KernelState, so every model field (ALIF `a`, AdEx `w`, Izhikevich `u`,
  resonate `y`) also restarts at rest each episode. Part D's pool runs T_in = 1 (one kernel tick per turn), so an
  episode of L turns is L ticks. Before data the build records L for the fixed problem and, for each ported model,
  its slowest time constant in ticks (ALIF tau_a 200 at the zoo defaults; the others read from their owners). Mixed
  models can therefore show only WITHIN-episode effects. The pilot reports, per port, whether its slow field moves
  within an episode (max |field| over the probe turns > 0 on >= 1 unit per episode, counted). A port whose field never
  moves before the probe is identical to LIF there BY CONSTRUCTION; if that holds for every port, the campaign is
  INCONCLUSIVE-BY-DESIGN (not a null, no deletion) and is not run. If slow constants exceed L, the reading says
  "within-episode dynamics only"; no claim about cross-episode memory is made.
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
same with `a` zeroed in the blob must differ. **P3, the carrier's reader:** the live pool's fired vector is read every
awake tick by the grower's feature vector (D14 C3), which is the engine consumer of the carried slow fields; no
scored Phase B reader reads the live pool (the campaign reads RESET forks). The carrier is claimed for the live
engine's continuity only.
**Per-unit model list on the pool (reviewer D condition).** `reset_carriers` and `apply_join` both rebuild the kernel
through `_start`, so the pool holds each unit's model as a WRITE-ONCE per-unit array beside `signs` (born units at
construction by the assignment function, joined units from their join row), `_start` writes the KernelState `model`
field from it every rebuild, and `__deepcopy__` / the fork carry it; a test asserts a copy's and a rebuilt pool's
model field equal the original's.
**One schema change (with PR 34).** `d14.reservoir.v3` is ONE version shared with the D3 restore thread's join
watermark: v2's keys + `join_watermark` (D3's field, its definition theirs) + `models` = {"names": [...registry order],
"fps": [behaviour fingerprints], "rule": "pure" | "mixed_r" | "shuf", "rule_seed": int or null}. A pure-LIF brain
writes `{"names": ["lif"], "fps": [<lif fp>], "rule": "pure", "rule_seed": null}`. A v2 record is read as models =
pure LIF and watermark per D3's rule; a record whose `models` differs from the booting brain's is refused and kept.

## A22.5 Join rows carry the unit's model (fits PR 31's row)
The `"join"` record gains one optional key `model` (a registry name). Absent = `"lif"`, so every existing and every
PR 31 row means exactly what it means today. `apply_join` (the one live and boot path) reads it, refuses a name the
pool's registry does not hold, and starts the new unit's extra fields at the model's rest values (never inherited).
The join row's digest (PR 31's versioned row) covers the `model` key when present; an absent key is hashed as
absent, so every existing row keeps its digest. Which model a grown unit gets is the growth group's call (rung 3, P4d
one grower; E2 decided); until a growth row decides, the grower writes no `model` key and joined units are LIF.
**Dated no-claim row (2026-12-05):** no Phase B outcome is read as "mixed models help the grown brain" until grown
units are typed by a growth-group row; Phase B's claim covers the born reservoir units only.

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
**Dated correction (2026-12-05, C+D on ZOO-RETIREMENT-SCOPE-1205.md):** "`hodgkin_huxley`" here means the zoo's HH cell
(`_HodgkinHuxleyCell`); `growth/hodgkin_huxley.py` stays as the equation owner (D4 section 3: "hh DROP ... equation
owner stays"). Likewise A1.B4's "autapse -> RETIRED" means the zoo KIND (`_make_autapse` and its NeuronZoo entry);
`growth/autapse_neuron.py` stays as equation owner and parity reference.

## A22.11 Debate record (reviewers C and D, two rounds, 2026-12-05; coordinator relay 09:02Z and 09:04Z)
- E1 DECIDED: option (a), Part D's readout on a RESET fork of THE reservoir, with the within-episode disclosure and the
  INCONCLUSIVE-BY-DESIGN clause of A22.2. Losing position recorded: a CARRIED copy (slow fields only matter with
  history), not taken because F32's measured rule for the posed read is RESET.
- E2 DECIDED: typing of grown units stays with the growth group; the dated no-claim row of A22.5.
- E3 DECIDED: K's landing is asked of Luan AFTER the Phase B pilot, with the pilot's spread and K's measured cost
  attached. Losing position recorded: asking about K now.
- Conditions folded: write-once per-unit model list on the pool + copy check (A22.4); join-row digest covers `model`
  (A22.5); one v3 schema with PR 34's join watermark (A22.4); pilot seeds moved (A22.2).

**Dated line 2027-01-01 (reviewers A and B): WITHDRAWN AS A REGISTRATION, NEVER RUN.** The pilot and the counted run of
A22.2 never started, seeds 46_401-46_406 and 46_500-46_599 were never claimed, and no number of A22.2 exists. The code of A22.3 to
A22.7 was built and is on main since 2026-12-22 (PR 33), switched off: every brain's reservoir is pure LIF unless a caller
passes `neuron_models`. This is no verdict on mixed neuron models: whether a mixed reservoir answers better than a pure one
stays OPEN. It may be asked again only by a new plan with its own sample-size section, written for the readers posed
problems use by then; A22.2 may not be run as it stands.
P3: `neuron_models` has no live caller. Owner: the engine thread. Kept to 2027-04-30, last move (A+B
2027-01-01): the memory units' next run decides by then whether cells with memory are of use. If a signed plan for a reservoir
of mixed cells follows from it, that plan names this option; else the brain's switch goes (`RecurrentPool` keeps its argument).
Plain records stay readable. If a saved brain holds a mixed record, the switch stays until A and B have ruled on that brain. If
none does, the switch goes.
