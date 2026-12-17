# Grown units reading earlier grown units' spikes: design note, 2026-12-05 (DESIGN ONLY, for the reviewer debate)

Why: G4 Part D's T2 (PR 36, g4-part-d-amendment-DRAFT-1205.md r4) needs grown units whose drive includes EARLIER
grown units' spikes. Without that, T2 reads NOT RUN, because there is no port to wire. A multi-layer grown network
needs the same thing. Scale target: millions to billions of units, never forgetting (P4b). Nothing here is built.

## 1. What exists today (read in code: PR 18 head 062796df; PR 23's grown_code.py is identical)

- `growth/grown_code.py`. A `GrownUnit` is frozen: `unit_id, w_in (one weight per frozen-code synapse), threshold,
  window, sign, out, active`.
  - `_drive(unit, ranks, tau, t, afferents)` adds two things: the frozen code's PSPs, and an optional
    `afferents` map `{unit_id: [(arrival, weight)]}`.
  - `latency` is the first step where the drive reaches threshold. `segment_psp` and `latencies` call `latency`
    unit by unit, INDEPENDENTLY. No unit sees another unit's spike.
- `afferents` comes from `GrownReturnPort.context` (grown_code.py:353-366). That is a queue of EXTERNAL arrivals
  from named source ids (the G5/G9 return path), already timed when they are queued. It is not unit-to-unit
  propagation.
- One unit-to-unit cascade already exists: `column_latencies` (COL, G7 amendment (h)). It is a causal, step-by-step
  evaluation inside ONE column: k E units and one I unit, coupled by one fixed gamma; each unit spikes at most once;
  a spike at step t acts from t + 1 because psp(0) = 0. This is the incumbent mechanism (P2). Any new cascade must be
  THIS evaluator generalized, never a second one.
- Persistence. Units move by journal rows (`apply_unit_row`: admit / out / silence; ids are never reused; nothing is
  ever deleted). `grown_version` is a crc32 over each unit's fields. On the posed and chat paths, rows are serialized
  by `readout/posed_problem.unit_rows` and restored by `units_from_rows`. The restore requires EXACTLY the seven keys
  (posed_problem.py:436), so a new key is refused on restore today.
- Live path. `chat_grown_drives` / `chat_grown_deposit` (posed_problem.py:956-982) evaluate the segment on every chat
  turn that has a bound G9 context.

## 2. Options

**A. Frozen links at admission, acyclic by id (recommended).**
- `GrownUnit` gains `pre: tuple = ()`, a list of `(src_unit_id, weight, delay)`. It is fixed in the admit row: W1's
  k draws, made once by a seeded draw and journaled, never redrawn. A source id must be SMALLER than the unit's own
  id, so the graph is acyclic by construction.
- One evaluator, generalized from `column_latencies`: units in unit_id order, step by step. A unit's drive adds
  `sum w * psp(t - t_src - delay)` over its links whose source has already spiked. `latency`, `latencies`,
  `segment_psp` and `column_latencies` become callers of it, byte-identical when every `pre` is empty. COL's gamma
  coupling is a link set the column builds; it stays one fixed constant.
- Cost per stimulus: today it is O(N x W x 52) for N units, window W and 52 frozen-code synapses. Links add
  O(N x W x k), so the marginal cost is about k/52 of today's (k = 4: +8%). Memory: k x 24 bytes per unit
  (1e9 units at k = 4 is about 96 GB of links, the same order as w_in's 52 doubles, about 416 GB). The Python loop
  is the ceiling long before that. The P5b route (a measured Rust evaluator) is where scale goes, and this option
  changes no data shape that route would have to undo.

**B. A separate journaled link table** (rows `op: "link"`: src, dst, weight, delay), allowed between any existing
units at any time, cycles included.
- More flexible: later wiring, recurrence, plastic links.
- Costs: cycles force the full step scan for every unit at every step, with no early exit. It adds a second
  append-only store beside the unit rows (P2 pressure). Every restore must replay links against a population that
  has moved since. Plasticity needs its own pre-registration.

**C. Extend GrownReturnPort so an attachment's source may be a grown unit.**
- One attachment mechanism (its rows already carry source, target, sign, weight, delay; its R-STDP apply is
  built).
- Costs: the port is per posed actor / chat context, not part of the population, so links would live outside the
  unit journal and differ by path. Its arrivals are queued before the turn and would have to become computed inside
  the cascade, which rewrites the live return path.

Recommendation: **A**. It is the smallest change, exact, and acyclic. It matches W1 (draw at admission) and G4 F4
("a link whose source is later retired stays as history, never redrawn"). It also keeps one cascade evaluator and one
journal. B stays the named next step if recurrence is ever pre-registered.

## 3. Determinism and never-forget (option A)

- Evaluation has no RNG: integer steps, unit_id order, spike at most once, psp(0) = 0. W1's draw is seeded and
  happens once, at admission. Its result is in the admit row, so a restore reads it and never redraws.
- Never forget: links are part of the admit row, written once and never rewritten. There is no op to remove a link.
  A silenced source simply never spikes. Its links stay in the journal and are counted in every report.
  `grown_version` includes `pre` (packed only when non-empty, so every existing crc is unchanged).

## 4. Reds it needs (each fails on today's code or on a constructed break)

1. Byte identity: with every `pre` empty, latencies, segment_psp, column_latencies and grown_version equal today's
   on a fixture corpus and on a saved chat context.
2. Acyclic: a link naming the same or a later id is REFUSED at admission and on restore, never dropped.
3. Propagation positive control: B's frozen drive is just below threshold. A's spike plus the link fires B; with the
   link weight neutered, B stays silent (the port_charge_probe pattern).
4. Causality: a source spike at t moves the target from t + 1 + delay, never at t.
5. A silenced source contributes 0. Its link remains in the journal and the count.
6. Dale: link weight sign == the source unit's sign. A mismatch is REFUSED, never clipped (C17's rule).
7. Restore: journal replay reproduces grown_version and latencies. An unknown source id refuses the restore.
8. Cost: per-stimulus time at N in {1e3, 1e4} and k in {0, 4, 8}, recorded beside the k = 0 baseline. A ratio above
   1 + 2k/52 reds as a regression to explain.

## 5. What touches the live brain (stays Luan's own yes)

- Building the evaluator, the `pre` field (default empty) and the reds on fixtures changes nothing the live brain
  computes, by red 1. These are cloud-buildable.
- Serialization: `unit_rows` / `units_from_rows` (posed_problem.py) must accept an optional `pre` key, written only
  when non-empty, so every saved row restores unchanged and no migration is needed. That file is in the steps 6-8
  thread's F32 work, so the edit is coordinated with it.
- **Luan's own yes, asked separately:** the first time any unit with a non-empty `pre` is admitted on the live brain
  (a new row kind of content enters the real lake for good). Also the first restart of the live brain on this build.
  The G4 T2 runs on fixtures and dev seeds need neither.

## 6. Open questions for the debate

1. A vs B vs C (recommended A).
2. Delay: an integer >= 0 (recommended; 0 is causal because psp(0) = 0) or >= 1.
3. Whether a link's weight ever learns. Recommended: no in this build; plasticity gets its own pre-registration.
4. Whether `pre` may name planted (non-grown) sources. Recommended: no, grown ids only. Planted witnesses reach the
   learner through C16's embedding (G4 r4/r5).

## 7. DECISION RECORD (plan reviewers A + B, two rounds, relayed 2026-12-05 09:36Z): option A, with conditions

*Corrected 2026-12-05 10:10Z: this heading first said "reviewers C + D" (a relay mix-up). The design was argued by
A and B; C and D reviewed the BUILD (PR 45) and their folds are recorded at the end of this section.*

Decided under Luan's standing rule of 08:39Z / 08:47Z (research + two-reviewer debate, approved as recommended).
Built on draft branch `claude/grown-cascade-design-1205` (stacked on PR 23), fixtures and dev seeds only.

1. **Columns are nodes.** A column is ONE node in the order and is evaluated step by step inside (`column_latencies`,
   unchanged). Links run between nodes and are acyclic. A column's members share one depth.
2. **Kept sources only.** A link may name only a unit that its sleep review has KEPT and that is active. A candidate
   still awaiting its sleep verdict can never be a source.
3. **Admission order.** Links are drawn first. Their weights are FITTED at admission under the sign rule (a link's
   sign is its source's sign), on taught data only, the same way in every arm of a wiring contrast, then frozen.
   The threshold crossing is fitted with afferent input included. The verdict and admission guards run on the linked
   unit.
4. **Where links live.** In the one-grower birth rows (PR 23), inside their digest. The evaluator reads a unit's links
   through one accessor. Field names are shared with the return port: `source, sign, weight, delay`.
5. **Evaluate only what is asked.** Only the requested units and their ancestors are evaluated, level by level, from
   a depth stored at admission. A red checks stored depth == recomputed depth. Cost is restated below and measured
   on that path (red 8).
6. **Window, delay and placement.** A link whose delay or depth cannot land inside the target's window is refused at
   admission. Delay is an integer >= 0 from a stated rule on the wiring record, never hand-set. No linked unit is
   admitted on map positions still marked provisional.
7. **Silencing (ABSOLUTE).** Silencing a unit that any active unit links to is refused (red), with a per-unit reader
   count. A subtree can be retired leaf first. The percept commit and the signed prune must apply the same rule
   (owners named to the coordinator). From the first run, report the share of active units with at least one reader
   and the count of silencings refused. The named relaxation (silencing allowed after a journaled retention read
   covering every saved problem with a descendant of the unit among its solved units, at the save-time margin,
   refused if it cannot be computed) enters only by its own dated amendment, and its first live use is Luan's.
8. **Not in this build.** No link learning. No planted sources. Journal fetch by unit id is owed on PRs 20/22.

**Stated rules (builder's, under the conditions above).**
- Delay rule: `delay = floor(distance_um / um_per_step)`. Each link carries its receipt (`distance_um`, `um_per_step`),
  and the check recomputes the delay and refuses a mismatch. The growth loop checks `distance_um` against the two
  units' birth-row positions (`math.dist`). `um_per_step` is a value on the wiring record, with no default here: no
  measured conduction value exists in the repo yet.
- Depth and window limit. A root spikes at step >= 1. A spike at t acts from t + delay + 1 (psp(0) = 0). So the
  earliest step at which the deepest chain into a unit can act is `chain(u) = max over links (chain(src) + delay + 1)`,
  with roots at 1. A link is refused when `chain(src) + delay + 1 > window(target)`. With delay 0 the depth limit is
  therefore `depth <= window - 1` (11 for the registered window of 12).
- Cost. Evaluating a set R of requested units touches R and its ancestors only. With at most k links per unit, the
  reach is bounded by `|R| x (k^(D+1) - 1) / (k - 1)` (at most `|R| x (D + 1) x k^D`), D = the deepest stored depth
  in R, independent of the population size N. Per touched unit the cost is O(W x (52 + k)). The full-segment calls
  (`latencies`, `segment_psp`) touch all N once (level by level, every unit at most once), so they stay
  O(N x W x (52 + k)). Red 8 measures both paths.
- Kept. Today no row kind in the lake says "kept by its sleep review" for a grown unit, so the growth loop takes a
  `kept` reader from its caller and refuses a linked batch without one. Binding it to the sleep verdict is owed with
  the join-at-first-survival wiring (PR 31) and T6. Restore does not re-check "kept" (it is a fact at admission).
- Threshold. Today's sources use the registered constant threshold 1.0 and train `w_in`. "Fitted with afferent input
  included" is read as: the fit's crossing step (t_ref) is computed on the drive WITH the links' arrivals; the
  threshold value itself is not newly fitted. Disclosed; a fitted threshold would be a new rule.

**Losing positions (kept for the record).**
- B, a journaled link table with cycles: unbounded cost, and no pre-registered need for recurrence.
- C, return-port sources: the port is per context, on a path being retired.
- A retention-read exception to the silencing rule in the first build (A's round 2 position): enters only by its
  own dated amendment.
- Links with unfitted (drawn) weights.

**Still Luan's, in one later ask.** The first live admission of a linked unit; the first live restart on this build;
the one-way door (older builds refuse rows carrying `pre`). Recurrence or learned links is a new plan.

**Red 8 measured (cloud box, fixture population, best of 3; `grown-cascade-cost-1205.json`).** Full-segment cascade
per stimulus: N = 1,000: 0.079 s (k = 0), 0.084 s (k = 4, ratio 1.06, bound 1.15), 0.078 s (k = 8, 1.00, bound 1.31).
N = 10,000: 0.79 s, 0.84 s (1.06), 0.80 s (1.00). No regression. Time scales with N (10x), as stated. The requested
path for the deepest unit (depth 11) touched 37 / 95 units at N = 1,000 and 56 / 156 at N = 10,000 (k = 4 / 8), far
under the k^depth bound because sources are shared. Disclosed: in the fixture, links stop at depth 11 (the window
limit) and k = 8's flat ratio means the frozen 52-synapse drive dominates; the cost of links is not yet the ceiling.

**Build review folds (reviewers C and D, first read of PR 45 at 81e29047, 2026-12-05).**
- Chain stored. `GrownUnit.chain` is written at admission beside `depth` (0 without links) and checked equal to the
  value recomputed from the sources' STORED chains, so admission and replay cost O(k) per unit, never a walk over
  paths (k^depth = 8^11 at the registered limits). Red: admission at depth 11, k = 8 reads at most 4k sources.
- Placement fails closed. A linked unit and each of its sources must carry a `placement_source` registered in
  `MEASURED_PLACEMENT_SOURCES`; the set is EMPTY until G4 Part B records a density (added by dated amendment). So no
  linked unit can be admitted through the growth loop today.
- One `um_per_step`. The growth loop takes the wiring record's single value (`GrowthLoop(um_per_step=)`); a link with
  any other value is refused, so no delay can be hand-set through the receipt.
- Declared distance law. `hypot(dx_um, dy_um)` over the position's x_um / y_um, same region only; a cross-region link
  is refused until a law for it is declared. ap / dv / depth are fractions and are not counted (laminar depth
  disclosed as not counted: no cortical thickness is registered).
- Zero links refused. A link of weight exactly 0 reads nothing but would pin its source under the silencing rule:
  `check_links` refuses it, and the caller drops zero-weight links after `fit_linked`.
- Percept units are never sources (static red through `grower.is_percept_ledger_row`).
- Silencing-site gate. `SILENCING_SITES` lists every silencer with whether it enforces the rule; no linked unit is
  admitted through the growth loop until every row is True (today 1 of 4).
- Open (owners elsewhere): `posed_problem.unit_rows` silently DROPS `pre` on save today (D, HIGH; owner asked to make
  it raise); a restore from a state snapshot where reader and source are both silenced must not re-apply the
  active-source check (needed when the posed format gains links).

**Confirmed by C and D at 6d5610d2 (2026-12-05 10:15Z), with three remaining conditions.**
1. An owner flipping a `SILENCING_SITES` row to "enforces" lands a red for that site in the same commit (stated
   beside the table).
2. D's HIGH on the posed save stays open until the steps 6-8 thread lands the `unit_rows` refusal.
3. Snapshot restore: a one-pass check of a final-state segment would wrongly refuse a chain correctly retired leaf
   first; the posed-format restore must replay in order or skip the active-source check for silenced readers.

**Measurement masks: signed wording (reviewers C and D, 2026-12-05).** "A measurement mask on a copy may silence a
unit only together with all of its active descendants (readers, their readers, and so on). Its result is attributed
to that subtree, and the subtree size is reported with it. A search proposes only such closed masks. A saved mask
must be a closed set and is applied leaf first inside one transaction. A subtree result never licenses a durable
silencing of the root alone, and no claim credits the root alone." `candidate_lifecycle.silence_units` copies are
exempt, with a red that a copy is never saved or journaled and a free `check_silence` assertion.

**Same-segment sources (reviewer D, 2026-12-05).** A link names only a unit of its reader's own segment: the growth
loop dry-runs the admission against `learner.segment`, and `check_links` refuses any source not in it. A
cross-segment source has no carried form in this build; carrying one would need its own plan.

**Owed before PR 45 heads for main (plan reviewers A + B, 2026-12-05 23:17Z).** G4 Part B ended REFUSED and the
placement density is adopted as ASSUMED (PR 36). Two reds must be green first: the assumed-density source can never be
a member of `MEASURED_PLACEMENT_SOURCES` (exact set guarded), and `check_wiring` refuses a linked admission whose
positions carry the assumed source. Built when PR 23 carries PR 36.
