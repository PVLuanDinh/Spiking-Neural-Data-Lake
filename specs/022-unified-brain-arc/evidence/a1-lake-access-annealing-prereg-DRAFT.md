# A1 / T105: offline lake-access annealing, pre-registration (DRAFT, pre-data)

> **Status: DRAFT. Nothing frozen, nothing run, no code.** Written 2026-12-05 by the CI1 lane at the coordinator's
> routing (engine list section 4 item 16). Anchors read on `origin/main` f37dd1bf; every anchor is re-read at freeze.
> Binds: `spec.md` FR-040 / SC-018; `PLAN-FINAL-2026-09-02.md` "A workstream" (A1/T105); `docs/POLICIES.md` P1 (sample
> size measured), P2, P3, P4b (the lake is the brain; derived state is a cache), P8 (reachable red, control not the
> method, deletion on null). T106 (implement and measure) and T107 (validate and promote) are OUT of this file.

## 0. Raising-ambition record (self-apply)

- **Axis:** rigor of the claim, not breadth of the search. The plan already fixes the method (simulated annealing over
  derived access configuration); the move is to make a held-out win that survives its amortized cost and simpler
  searches, or a clean null.
- **Ladder.** R1: anneal one knob family (the derived pointer index's settings) against "unchanged". R2 (PICKED): the
  full derived-configuration space of section 2 against all four FR-040 controls, with amortization and drift in the
  primary. R3: also search replay selection or physical re-layout. **R3 is ruled out by the plan itself**: "Keep replay
  selection fixed in the first experiment" and "Physical re-layout/compaction ... would need a separately
  preregistered extension with its own migration and learning-attribution proof" (PLAN A1, A3).
- **Outside judge (P8's control that is not the method):** equal-budget random search and greedy search on the same
  trace and evaluator (section 5). Annealing earns nothing a random search with the same evaluations also earns.

## 1. What is claimed, and only that

On a frozen, chronological lake query workload, a configuration of DERIVED lookup state found by seeded offline
annealing gives a lower held-out normalized cost J (section 3) than the incumbent configuration AND than LRU/recency,
greedy and equal-budget random search, after charging search and build cost over a declared horizon, with no
correctness, recall or resource regression. A lower TRAINING objective, or a retained incumbent after a failed search,
is not a passing claim (SC-018). Annealing is a search heuristic; nothing here claims stored data becomes smarter.

## 2. The search space: derived state only

Canonical state is never a decision variable: event order, record bytes, IMMORTAL records, durability/fsync policy,
compaction retention and segment contents are fixed (PLAN A3). Every variable below is a derived structure that a
forward scan of the lake rebuilds (P4b). As found on main:

| Knob family | Where on main | Grid (proposed; author choice, section 8) |
|---|---|---|
| Episode recall window capacity | `engine/brain.py` `_episode_window`, trimmed to the attractor's capacity (else 64) | {0.5, 1, 2, 4} x incumbent |
| LAESA pivot count | `substrate/proximity_index.ProximityIndex` (driven by `lake_recall.LakeRecall`) | {4, 8, 16, 32, 64} |
| Verification fetch pad | `substrate/lake_recall._FETCH_PAD` = 8 | {4, 8, 16, 32} |
| Pointer-index engine settings | `substrate/lake_index.LakeIndex` (sqlite3 WAL): cache size, mmap size, page size, checkpoint cadence | each a 4-step grid around the incumbent |
| Index fold batch | `substrate/episode_index._BATCH` = 5000 (T102's successor deep tier) | {1000, 2500, 5000, 10000} |
| Co-recall grouping of derived lookups | order of derived postings only, never the canonical sequence | {chronological, co-recall clustered} |

**Dependency, stated:** T102 (bounded historical recall, owned by another thread) decides whether `episode_index`
becomes the deep tier or is reverted. This file freezes only after T102's deciding run; if `episode_index` is
reverted, its row leaves the grid and nothing else changes. A knob that changes ANY answer fails feasibility
(section 3), so knobs that could change recall semantics (window capacity, fetch pad) are admissible only where
answers are unchanged; that is checked, not assumed.

## 3. Objective and feasibility

For a feasible configuration x, on a trace split:

```text
J(x) = wL * p95_latency/L0 + wM * peak_bytes/M0 + wI * physical_reads/I0 + wW * write_bytes/W0 + wC * rebuild_cost/C0
```

- Denominators L0..C0: the INCUMBENT's measured values on the training split, fixed before the search, never the
  candidate's. All positive (a zero baseline is refused by name).
- Weights: proposed equal, wL = wM = wI = wW = wC = 0.2 (author choice, section 8).
- **Feasibility is checked BEFORE scoring and acceptance** (no temperature accepts an infeasible candidate):
  F1 every query's verified answer set (`lake_recall` slot-space verification and the exact sub-cue tier) equals the
  incumbent's, byte for byte; F2 every derived structure rebuilds from a forward lake scan to a logical dump equal to
  the candidate's (the T008 `lake_rebuild_gate` shape); F3 peak resident bytes and p95 latency each within the
  incumbent's x 1.10 (secondary bounds, author choice); F4 canonical lake digest unchanged before and after
  (`home.lake_snapshot` / `live_lake_untouched` shape); F5 bounded staleness: the derived state's applied watermark
  equals the lake's at every scored query.

## 4. The workload trace

- **Source (FLAGGED, section 8):** a chronological query trace recorded from a READ-ONLY COPY of a lake (throwaway
  home; the live lake is never opened for write and never migrated). Proposed: a copy of the owner's live lake, because
  a synthetic trace cannot carry the real recency, rarity and drift; the trace and the copy stay on the owner's machine
  and are never pushed. The alternative is a scratch-brain trace generated by the registered problems.
- **Splits:** chronological train / validation / test by query time (proposed 60 / 20 / 20); no test query informs
  the search; the evaluator refuses a test query hash that appears in the train or validation trace.
- **Cases each split carries, counted and reported:** cold cache and warm cache runs; rare queries (bottom decile of
  token frequency) and old queries (top decile of age); an access-drift segment (the test split's last quarter is
  read separately as the drift case).
- **Metrics per run:** p50/p95 latency, peak resident bytes, physical reads, write bytes (write amplification),
  rebuild/checkpoint/restart cost, total optimizer cost (evaluations x evaluator cost + build).

## 5. Arms (all on identical trace and seed pairs, same evaluator, same evaluation budget E)

| Arm | What it is |
|---|---|
| INC | the incumbent configuration, unchanged |
| LRU | measured LRU/recency policy for the window and caches |
| GREEDY | best-improvement single-knob steps until no feasible improvement, capped at E evaluations |
| RANDOM | E uniformly random feasible configurations; keep the best on validation |
| SA | simulated annealing, section 6 |

## 6. The annealing schedule (fixed on training/validation before any test read)

- Neighborhood: change ONE knob by ONE grid step (uniform over knobs and directions); infeasible neighbors are rejected
  before acceptance and still cost an evaluation.
- Acceptance: worse candidate accepted with probability exp(-(J_new - J_cur)/T).
- Initial temperature T0: set so a median worsening move on the training split is accepted with probability 0.8
  (measured from 50 random moves at the incumbent, seeded).
- Cooling: geometric, T <- 0.95 T every 20 evaluations; one reheat to T0/2 after 100 evaluations with no feasible
  improvement; stop at E evaluations.
- E: equal for SA, RANDOM and the cap of GREEDY; proposed 400 (author choice, section 8).
- RNG: `random.Random(seed)` per search (project rule), seed recorded; the BEST FEASIBLE configuration on validation is
  kept separately from the last accepted state.

## 7. Endpoint, decision and P1

- **Primary:** per search seed, the held-out test difference D_c = J(SA) - J(c) for each control c in {INC, LRU,
  GREEDY, RANDOM}, with SA's J including its search and build cost amortized over horizon H (proposed: 30 days at the
  copy's measured query rate; author choice).
- **Pass:** for EVERY control, D_c < 0 by a one-sided test at alpha .05 / 4 (Holm across the four), with no F-bound
  violated on test or on the drift segment. Any regression on the drift segment beyond F3's bound is a FAIL.
- **Unit of replication:** the search seed (the trace is one; seeds vary the search, not the data). Disclosed: this
  measures the search's reliability on ONE workload; it says nothing about another lake.
- **Sample size (P1):** no measured SD exists. A pilot of 4 search seeds (disjoint from the counted block) measures the
  SD of each D_c; the counted seed count follows from it with the mde printed beside every verdict; a null with mde
  above the effect is INCONCLUSIVE. Effect for power: author choice (section 8). Seeds: claimed on the board,
  inside [0, 999999], disjoint from registered blocks (integrator).

## 8. Values this draft does NOT fix (flagged)

- **Data use (the one that may need Luan):** whether the trace may come from a read-only copy of the owner's live lake
  (section 4). Proposed yes, copy stays local. Under the owner's 2026-12-05 08:39Z rule this goes through research and
  a two-reviewer debate; it is not a lake migration, but it reads the owner's private conversations into a
  measurement, so the debate record names that.
- **Author choices for the C+D debate before the pilot:** the grids (section 2), the weights and the F3 bound
  (section 3), the split proportions (section 4), E, T0's acceptance target and the cooling constants (section 6), the
  horizon H and the effect for power (section 7).
- **Integrator:** seed blocks.

## 9. Reds counted before any counted seed (each must fire on its constructed case)

| Red | Planted case |
|---|---|
| R-INFEASIBLE | a neighbor that changes one answer is offered at a temperature where its J would be accepted: it must be rejected before acceptance |
| R-REBUILD | a candidate whose derived dump differs from a fresh rebuild (one planted extra index row) fails F2 |
| R-CANON | a candidate run that changes one canonical lake byte fails F4 |
| R-LEAK | a test query planted in the training trace is refused by the evaluator |
| R-RNG | the same seed run twice gives a byte-identical search path; a different seed gives a different one |
| R-TRAIN-ONLY | a run where SA beats every control on TRAINING J but not on test reads FAIL, never PASS |
| R-AMORT | SA with a planted search cost large enough to erase its gain over H reads FAIL |

A red that cannot fire is deleted, not weakened. A known positive is owed too: a planted configuration with a known
latency win (an index setting the pilot shows faster at equal answers) must be found by SA within E evaluations, or the
instrument is blind and the row is VOID.

## 10. Disposition (fixed now)

- PASS: SC-018's benefit half is met at this workload's scale only; promotion still needs T107 (A3) and, for
  autonomous promotion, T073/T074 and FR-025/OD-2.
- FAIL or INCONCLUSIVE: the incumbent keeps running; the annealer writes one `NULL-RECORD:` line (configurations
  searched, evaluations, seeds, mde, re-test state) and, as a non-owner-drawn mechanism, is deleted on a powered null
  after its one 10x re-test (P8 amendment; scale axis = evaluations E, so the re-test runs 10 E).

## 11. Owed before freeze

1. T102's deciding run (section 2 dependency). 2. The data-use ruling (section 8). 3. The C+D debate on the author
choices. 4. Board seed claims. 5. Every section 9 red counted RED on its planted case (that is T106's build, not this
file's). 6. Both cloud reviewers' acks on this file's sha.
