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

## r2, 2026-12-05: review fold 1 (reviewers C and D at 1ce77f00: pre-data confirmed, six challenges, conditions)

**Where r2 and sections 1-11 disagree, r2 wins.** Earlier sections are kept as written so the review trail stays
readable. Every value below is a proposal for the reviewers' round 2, not frozen.

### r2.1 The searched objective is deterministic counters only (challenge 1)

Wall-clock latency and resident memory vary run to run, so a J containing them breaks R-RNG. Replaced:

```text
J(x) = (reads(x)/I0 + bytes_written(x)/W0 + rebuild_ops(x)/C0) / 3
```

- `reads`: page/row reads counted by instrumentation inside the derived structures (sqlite page reads of the pointer
  index through a counting hook, decoded-pattern loads and disk seeks in `ProximityIndex`, rows fetched for
  verification), never OS I/O counters. `bytes_written`: bytes the derived structures write, counted at their own write
  calls. `rebuild_ops`: rows folded and pages written by build, checkpoint and restart of derived state. All three are
  integers that the same seed and trace reproduce exactly (R-RNG reads them).
- Denominators: the incumbent's counts on the training split, fixed before the search; all positive.
- Weights: equal (1/3 each) over the three scoreable counters only; latency and memory carry no weight.
- **Latency and memory are BOUNDS, not the primary.** Read on the final held-out configurations only (INC, the four
  controls' picks and SA's pick), 10 repeats each, under the heavy-run lock, cold and warm, reporting median and
  spread. Bound: SA's median p95 latency and median peak resident bytes are each within the incumbent's median x 1.10,
  and SA's worst repeat within the incumbent's worst repeat x 1.10. A violated bound is a FAIL whatever J says. F3 in
  section 3 is now this bound, read after the search, not a feasibility check inside it.

### r2.2 The search space, corrected against the code (challenge 3 and conditions)

- **Dropped: episode recall window capacity and the verification fetch pad.** Both change which candidates reach the
  answer. No structural argument shows a miss falls through to the durable store with the same answer: the window is a
  recency tier whose misses go to deep recall with a different ranking, and a smaller pad verifies fewer candidates.
  Under F1 they would be infeasible almost everywhere; keeping them would only overstate the space. They leave the grid.
- **Never knobs:** `journal_mode` (WAL) and `synchronous` (NORMAL) of the pointer index, and every fsync/durability
  setting (FR-040 durability; PLAN A3).
- **Searchable today** (exist as code parameters): `ProximityIndex.cache_cap` (LRU of decoded patterns, default 256):
  grid {32, 64, 128, 256, 512, 1024}; `ProximityIndex.disk_threshold` (default 4096): grid {1024, 2048, 4096, 8192,
  16384}; `episode_index._BATCH` (default 5000): {1000, 2500, 5000, 10000}, only if T102 keeps it; co-recall grouping
  of derived postings: {chronological, co-recall clustered}.
- **T106 build items, NOT searchable until built:** the pivot count (`ProximityIndex` takes `n_medoids`, but
  `LakeRecall` constructs it with no argument, so the knob is unreachable); the pointer index's `cache_size`,
  `mmap_size`, `page_size` and checkpoint cadence (`LakeIndex` sets only WAL, synchronous=NORMAL and a busy timeout
  today). Each joins the grid only after T106 wires it with a rebuild-equality check; until then the space is the four
  rows above.

### r2.3 Arms, fully specified (challenge 5 and budget conditions)

- **INC is already an LRU-plus-recency policy**: `cache_cap` 256 is an LRU and the episode window is a recency window.
  So the LRU arm is not a separate cache algorithm; it is **LRU-SIZED**: every knob at the incumbent except
  `cache_cap`, chosen by a one-dimensional sweep of its grid on validation J (cost charged). This tests whether SA beats
  simply resizing the incumbent's own LRU.
- **Equal budget:** SA, RANDOM and GREEDY's cap each get E evaluations; an infeasible draw counts as an evaluation for
  every arm. GREEDY, RANDOM and LRU-SIZED are charged their own search and build cost over H, exactly as SA is, and each
  selects its configuration on validation, as SA does.
- **A FAIL in which a control beats the incumbent adopts nothing from this file.** Adopting a control's configuration
  would be a separate, pre-registered change.

### r2.4 The trace, defined (conditions)

- **Recording (phase T):** a scratch brain (`persist=True`) on a throwaway home that holds a read-only copy of the lake
  (section 4's source; r2.7 governs it). The copy's recorded inputs replay in their stored order through the brain's
  normal input path; every call into `LakeRecall`, `LakeIndex` and (if kept) `episode_index` is logged as (call kind,
  cue hash, sequence number). Phase T writes only into its own throwaway home.
- **Evaluation (phase E):** a second, untouched copy, frozen. The logged calls replay in order against it; the
  incumbent's verified answers on that copy are F1's oracle. Disclosed simplification: every query sees the final lake
  state, not the state at its own time; the query mix, its order and its drift are real, the lake growth during the
  trace is not replayed.

### r2.5 Unit, margin, multiplicity and P1 (challenges 2 and 4)

- **Unit = chronological test window.** The test split is cut into W contiguous windows of equal query count. Search
  seeds are NESTED: each of S seeds runs every searching arm once on train/validation, and each picked configuration
  is scored on every window. Per window w, D_c(w) = mean over seeds of [J(SA_s, w) - J(c_s, w)], with search and build
  cost amortized over H (proposed 30 days at the copy's measured query rate). S = 4 (seeds vary the search only;
  identical picks across seeds are allowed and reported).
- **Minimum gain:** PASS for control c needs the one-sided test of H0: mean D_c >= -m rejected at alpha .05, with
  **m = 0.02** of normalized J (a gain under 2% of the incumbent's counted cost is not worth a new configuration).
- **Multiplicity:** SA must beat EVERY control (INC, LRU-SIZED, GREEDY, RANDOM). That is an intersection-union test,
  valid with each test at the full .05; no Bonferroni or Holm split is needed (the .05/4 in section 7 was Bonferroni and
  is withdrawn).
- **Zero spread:** counters are deterministic, so a per-window SD of exactly 0 is possible. Rule: if every window's
  D_c is identical, the verdict reads directly: PASS for c iff that common value is <= -m, else FAIL; reported as "zero
  spread". Otherwise the t test applies.
- **One shot, stated reason:** the windows are fixed by the frozen trace; a later look would need new trace data,
  which changes the workload. So there are no interim looks, no spending boundary and no futility look. The analysis
  runs once at W.
- **Sizing W (P1):** a pilot on VALIDATION windows (never test) measures the SD of per-window D_c, for each control.
  Pilot count by the G9 ratio rule: the smallest count whose one-sided 80% upper bound of the SD is at most r = 1.5
  times the point SD, which is **6 windows** (ratio 1.461; 5 gives 1.558). W is sized for power .8 at true effect
  **0.05** of normalized J against the margin m, using the SD's 80% upper bound and the largest of the four controls'
  SDs. **Cap:** the most windows the test split holds at a floor of 200 queries per window. If the required W exceeds
  the cap, the row is declared underpowered BEFORE any test read and reported as INCONCLUSIVE with the shortfall; it
  does not run underpowered.

### r2.6 P8 scale axis (challenge 6)

The axis that speaks to millions of units is the lake, not the search. The null's scale is (lake records, trace
length), with E scaled in proportion; the one 10x re-test runs on a lake with 10x the records and a 10x trace at 10E.
Source for the 10x lake: the owner's lake at a later date, or a scratch lake grown by the registered problems; which
one is flagged for the reviewers, and a synthetic 10x by duplication is refused (it is not a real workload).

### r2.7 Data use: the reviewers' conditions, adopted

Both reviewers support the read-only copy at reviewer level; the coordinator reports it to Luan by name, and nothing
reads the live lake until then. Conditions:
- The copy is taken through `home.lake_snapshot`, or with the brain stopped. The live lake's digest is checked before
  and after, and R-CANON also asserts `home.live_lake_untouched`.
- Committed evidence holds hashes and aggregates only, never query text. New red **R-NO-TEXT**: a planted query string
  in an evidence file fails the evidence check.
- The trace, both copies and any query text stay on the owner's machine and never reach a cloud thread or GitHub.
- Removing the copies afterwards is deleting data and stays Luan's ask.

### r2.8 Known positive, fixed now (before the pilot)

SA starts from a planted handicap: the incumbent with `cache_cap` = 32. Within E evaluations it must reach a
configuration whose training J is at most the incumbent's (`cache_cap` 256). If it does not, the instrument is blind and
the row is VOID. This is fixed now and not chosen from pilot data; if the pilot shows `cache_cap` 32 does NOT raise
counted reads at equal answers, the known positive is void, and r3 must register a new one before any test read.

### r2.9 Cost disclosure, owed before the pilot

Printed before the pilot: evaluator cost per evaluation on the copy, multiplied by (E x 3 searching arms x S seeds +
LRU-SIZED sweep + 10 repeats x 5 final configurations x 2 cache states), plus phase T's replay time. That total, and
the same at 10x for the re-test, are reported before the pilot.

### r2.10 Author choices, final proposals for round 2

Weights equal over the three counters (r2.1); splits 60/20/20; E = 400; H = 30 days; latency/memory bound x 1.10;
effect 0.05 of normalized J; minimum gain m = 0.02; pilot ratio r = 1.5 (6 windows); S = 4; window floor 200 queries.
Reds added in r2: R-NO-TEXT (r2.7). R-RNG now reads the three counters and the search path; R-INFEASIBLE, R-REBUILD,
R-CANON, R-LEAK, R-TRAIN-ONLY and R-AMORT are unchanged.

## r3, 2026-12-05: review fold 2 (reviewers C and D at 0d4e198d: r2's six points closed; one blocker, conditions)

**Where r3 and earlier sections disagree, r3 wins.**

### r3.1 Blocker: today's space is enumerable, so annealing is not testable at this size

r2.2's searchable space is 6 x 5 x 4 x 2 = 240 configurations (60 if T102 drops `_BATCH`), smaller than E = 400.
Every arm could enumerate it, SA could at best tie, and a tie is a FAIL: a null fixed by the design, not by data.
Ruled now:
- **The row freezes only after T106 wires the other knobs** (pivot count, sqlite cache/mmap/page size, checkpoint
  cadence) and the FEASIBLE space, counted after F1/F2 on the pilot, is at least 100 x E. Until then the row is not
  frozen, and no SA claim is made.
- **At an enumerable size the right search is exhaustive.** If the feasible space stays <= 100 x E after T106, the row
  is re-scoped: exhaustive search on validation picks the configuration, it is compared with INC on test under r2.5's
  unit and margin, and the record states plainly that **annealing is not tested at this size**. No null on annealing
  is written from an enumerable space (P8: a null names its scale, and this scale cannot speak to annealing).
- An exhaustive search (EXH) joins the arms whenever the space is enumerable within 10 x E, as an upper bound on what
  any search can reach; SA beating EXH is impossible, and SA's claim is then "reaches EXH's pick at lower cost".

### r3.2 A counted memory term (reviewer D)

Without a memory term, fewer reads always favours the largest cache. Added, deterministic:

```text
J(x) = (reads/I0 + bytes_written/W0 + rebuild_ops/C0 + held_bytes/M0) / 4
```

`held_bytes` = bytes held by the derived structures at the end of each query window, counted from their own sizes
(decoded patterns cached x pattern bytes, index pages resident by the structure's own accounting, window entries x
entry bytes), averaged over windows; never an OS measure. M0 = the incumbent's value on the training split. The x1.10
wall-clock memory bound of r2.1 stays as a separate bound on the final configurations.

### r3.3 Window unit, conditions accepted

- The pilot reports the lag-1 autocorrelation rho of per-window D_c. W is sized on the effective count
  W_eff = W (1 - rho) / (1 + rho) when rho > 0 (rho <= 0 is treated as 0); if |rho| > 0.5 a moving-block method with
  block length from the pilot replaces the t test, registered before the test read.
- The pilot's spread is taken on validation queries NOT used to pick any configuration: validation is split
  chronologically in half, the first half selects, the second half gives the pilot SD.
- **No single seed's pick may lose to a control:** beyond the window test, for every control c and every search seed s,
  the mean over windows of J(SA_s) - J(c_s) must be <= 0; any seed above 0 is a FAIL.

### r3.4 Margin m: OPEN

The coordinator is running one more round. Positions recorded, neither adopted:
- C: m = 0.02, powered at 0.05. The counters are exact and the search and build cost is already charged inside J.
- D: m = 0.05, powered at 0.10. The counters are proxies: a 2% proxy gain can pass while latency is 10% worse, and a
  configuration switch carries risk the proxy does not price.
r2.5's m = 0.02 and r2.10's effect 0.05 are withdrawn as proposals until the round decides; r2.5's W sizing re-runs
at the decided pair.

### r3.5 Owed (added)

7. T106's knob wiring and the counted feasible-space size (r3.1). 8. The decided margin (r3.4).

### r3.6 Margin DECIDED (2026-12-05; reviewers C and D both signed; reviewer-level, nothing needs Luan)

Replaces r3.4. **m = 0.05 of normalized J, powered at a true effect of 0.10.** Weights: four equal terms including the
counted memory term (r3.2). The x1.10 latency and memory bounds (r2.1) stay as a guard on the final configurations.
The pilot reports the relation between J and measured p95 latency across its configurations (rank correlation and
slope), so a proxy gain that buys no latency is visible before the test read. A margin of 0.02 can come back only by a
later dated pre-data amendment, never from data. Losing position, recorded: m = 0.02 powered at 0.05 (C's: the counters
are exact and the cost is charged inside J). r2.5's W sizing re-runs at (0.05, 0.10).

## r3.7, 2026-12-06: T106 enumerated the space (PROPOSAL for reviewers A and B; not adopted, pre-data)

**Where r3.7 and earlier sections disagree, r3.7 wins once both reviewers confirm it.** Record:
`a2-t106-search-space-1206.md` (probes in `a2-t106-probes/`, deterministic, no seed, no trace, no lake copy).

### r3.7.1 What T106 found

- The live recall path has one knob that moves a counted term: the LAESA pivot count (`n_medoids`, about 5 distinct
  values at the 64-episode window). `cache_cap` and `disk_threshold` never act there (window 64 <= 4096, RAM mode).
  The live deep tier is a whole-lake scan with no derived structure.
- The pointer index's sqlite `cache_size` and `mmap_size` move no deterministic counter stdlib can read (VDBE steps,
  rows, answers identical over 24 settings); `page_size` and checkpoint cadence move only on-disk bytes, and not
  byte-deterministically. Python's `sqlite3` has no page-read status, so r2.1's "sqlite page reads through a counting
  hook" has no stdlib hook.
- Every r2.2 knob wired on every path (live, standalone whole-lake, `episode_index` if T102 adopts it) gives at most
  11,520 configurations that move J, against r3.1's bar of 100 x E = 40,000. The three knob groups act on separate
  structures, so J is additive across groups (not across knobs: `n_medoids`, `cache_cap` and `disk_threshold`
  interact in disk mode inside the standalone index).
- Co-recall grouping of postings is a posting-format change, not a setting; it leaves the space.

### r3.7.2 Proposed rule

1. **r3.1's feasible-space count is of configurations that move J**, not raw grid points: two configurations whose
   counters are identical on the pilot count once. Otherwise a plateau of inert settings could pass r3.1 and every arm
   would tie on it.
2. **Disposition now (author's recommendation, option P):** T105 is NOT frozen and SA is NOT built. A dated line is
   recorded: "A1 annealing not testable at this size: J-moving feasible space <= 11,520 < 100 x E; no null on annealing
   is written (P8: the null would not name a scale that can speak to annealing)". **Reopen trigger:** a derived lake
   structure whose J-moving feasible space is at least 100 x E, re-enumerated by T106's probes (first candidate: T102
   ADOPT plus a per-token or per-tier access policy at a lake size that puts the window in disk mode).
3. **Alternative (option X), not recommended:** r3.1's exhaustive re-scope on the live path: EXH over the `n_medoids`
   grid on validation, compared with INC on test under r2.5 and r3.6, recorded as "annealing not tested". Against it:
   it needs the private-lake trace (r2.7) and T107's promotion machinery to tune one integer with about 5 values, and
   it does not touch SC-018, which asks for annealing.
4. Either way SC-018 stays OPEN and T107 does not start (T073/T074 are unbuilt).

### r3.7.3 Reviewer A's changes (A at f4a7d12: enumeration CONFIRM; rule CONFIRM WITH CHANGES; P over X), folded

- **Counting rule, replaces r3.7.2 item 1:** r3.1 counts J-equivalence classes MEASURED by running T106's probes on
  the pilot trace (configurations with identical J vectors are one class), never argued from code. Two classes are
  distinct only if their J differs by at least the smallest effect of interest (r3.6: 0.10 of normalized J), so a
  0.03% split (the `cache_cap` disk-read difference at 6,000 episodes) cannot inflate the count past 100 x E.
- **Reopen trigger, extends r3.7.2 item 2:** it also fires when ANY live recall path's index runs in disk mode
  (window capacity above `disk_threshold` 4096, or whole-lake recall going live), not only on T102 ADOPT. On any
  trigger, re-enumerate with the same probes under the counting rule above.
- **Dated line, replaces r3.7.2 item 2's quote:** "A1 annealing not testable at this size: J-moving feasible space
  <= 11,520 < 100 x E at today's window capacity (64 episodes, RAM mode); no null on annealing is written (P8)".
- Option P over X, SC-018 OPEN, T107 not started: unchanged. Reviewer B's answer pending; r3.7 is final only once B
  confirms.

### r3.7.4 Reviewer B's items (B at f4a7d12: enumeration CONFIRM; rule CONFIRM with a definition; P), folded. r3.7 SETTLED by A+B: option P

- **"Moves J" (B's definition):** a configuration moves J if at least one counter in J differs somewhere on the pilot
  trace. The count is taken before any search and recorded. Disclosed: configurations identical on the pilot trace
  but different on other traces are merged, so the count is a LOWER bound on the space. For r3.1's bar, A's rule
  (r3.7.3) then merges classes whose J differs by less than 0.10; both counts are recorded.
- **The 0.10 class count is a procedure** (B at 543f17e: "differs by at least 0.10" is not transitive, so a chain of
  0.05 steps has no defined count): the count for r3.1's bar is the size of the LARGEST set of feasible configurations
  whose normalized J values on the pilot trace are pairwise at least 0.10 apart. J is a scalar per configuration, so
  this is exact by sorting the J values and keeping each value at least 0.10 above the last kept one.
- **Greedy is scoped across groups** (r3.7.1 wording): within a group knobs interact (`page_size` with checkpoint
  cadence; `n_medoids`, `cache_cap` and `disk_threshold` in disk mode).
- **How often the live window index rebuilds** (`lake_recall.LakeRecall.refresh`, `engine/brain.py:2627-2634`): the
  window is a ring of the lake-persisted episodes trimmed to capacity; the index rebuilds at the first recall after
  any content change (the census is a content fingerprint). Once the ring is saturated, every persisted episode
  slides it, so the index rebuilds once per new episode that a recall follows, never more than once per recall. So
  the pivot-count trade-off (build VP calls 2 x m x n vs query calls, probe 1) depends on recalls per new episode:
  near 1, fewer pivots win (m = 4: 512 + about 52 calls per recall vs 1,024 + about 47 at the default); at many
  recalls per episode, the query side dominates. This sign is a measured fact about the trace, not settled here.
- **Footprint terms** (`page_size` and checkpoint cadence on-disk bytes) enter J only through a deterministic proxy
  (for example pages written counted at the structure's own write calls); otherwise they stay out of J (R-RNG).
- **Dated line, final wording:** "A1 annealing not testable at this size: J-moving feasible space <= 11,520 < 100 x E
  at today's window capacity (64 episodes, RAM mode); no null on annealing is written (P8)". Never "annealing
  failed". SC-018 stays OPEN. Tuning the pivot count, if anyone wants it, is a separate small report-only engineering
  measurement, never labelled annealing.
- **Reopen trigger, final wording:** re-enumerate with T106's probes under r3.7.3/r3.7.4 when (a) T102 ADOPTs
  `episode_index`; or (b) any live recall path's index runs in disk mode, whether because declared retention or a
  measured production rate pushes the window capacity past `disk_threshold` (4096) or because whole-lake recall goes
  live; or (c) a new derived lake structure with its own settings lands.
- **T107 stays not started until T073 and T074 exist.**

**Disposition (settled 2026-12-06 by reviewers A and B under the owner's 2026-12-05 delegation): T105 is NOT frozen,
SA is NOT built, no null on annealing is written; the row is parked with the dated line and reopen trigger above.**
