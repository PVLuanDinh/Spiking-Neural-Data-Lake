# Excerpts for the offline search loop question (2026-12-11)

Copied by script from the files named under each heading, with no word changed. Policy text and the owner diagram's
transcription are from the working tree (local `main` at 9986ca487; this thread did not compare them with
`origin/main`). Spec and tasks text is from `origin/main` at 6380fd807. Plan text is from this branch's copy of the plan
(`sources/PLAN-on-this-branch.md`; its notes dated 2026-12-10 are this thread's own and are not on `main`; none of
the lines below is one of those notes). Nothing here is commentary. Line numbers are those of the source file on
2026-12-11 and will move.

## X1. Policy P0, purpose and avenues

Source: `docs/POLICIES.md`, lines 71,98.

````text
## P0 — The brain must autonomously improve itself, by every available avenue

**This is the project's purpose, and it outranks the rest.** P1–P8 describe how to build well; P0
describes what is being built. The brain must not be a fixed artifact that a human upgrades between
releases — it must get better on its own, continuously, through every channel it can reach: **writing
its own code, acquiring knowledge, and growing its own neural substrate.** Where an avenue of
self-improvement is missing, that is a gap to close, not a boundary to respect.

**Owner directive, 2026-08-04 — the avenue list is a BUILD LIST, not a status ledger.** Every
avenue named, **current and future, will be built.** An avenue that does not fire yet is open P0
work; it is never a settled state, never a boundary to respect, and never a reason to narrow this
policy to whatever already works. "Will be built" is a commitment about *work*; it grants no credit
for the capability in advance — the ordering stays exactly as the honesty guard states it: build the
channel, fill it, measure it, and credit it only at the third step.

**The avenues.** Their current firing state is a measurement, not a constitution entry — re-derive
it (the routes and instruments are named per avenue below); the dated status table this section
used to carry is in `docs/POLICIES_EVIDENCE.md`:

| avenue | what it is, and where its state is derived |
|---|---|
| **self-building code** | `engine/brain.py::Brain._maybe_autonomous_self_build` → `infra/self_build_loop.SelfBuildLoop.run`, night-cadenced under `NORD_SELFMOD=1`; pinned by `tests/test_selfbuild_route.py` (route + opt-in gate as its control). Probe with `Brain._selfbuild_last` on a scratch `NORD_HOME` — a run that appends to the live lake is the probe contaminating the subject |
| **knowledge acquisition** | chat ingest → the one durable lake (`substrate/chat_memory.py`), `sensorimotor/web_ingest.py`, reasoning-curriculum growth during sleep |
| **neural growth** | problem-driven growth (P4d): grow column-sized batches on the anatomical map while a problem's solved predicate fails, attempt, repeat, and pause at a budget (UNSOLVED, kept open); sleep prunes and saves after the solve. ONE grower (P2) — the incumbent is sleep-tick growth with retention: `growth/neurogenesis_engine.py` (earn-your-place prune, `growth_state_bytes`/`restore_growth_state`/`substrate_is_retained`), persisted into the ONE lake on two live paths (sleep tick and construction; `Brain._flush_growth` — ONE mechanism, TWO callers), which the problem-driven loop merges with or replaces; ONE stop rule likewise, the incumbent `growth/growth_stop.py` (FR-023). Restart-with-grown-substrate is pinned by `tests/test_brain_growth_restart.py`, whose immediate-exit case carries the reachable red |
| **cortical column construction** | under P4d (owner decision 2026-09-25) a column is the GROWTH STEP, a small layered batch placed on the anatomical map where error builds up; this microcircuit is a candidate source of its layer targets. `reservoir/cortical_microcircuit.py::thalamic_drive` IS the input port (anatomically targeted, L4/L6 only; exactly 0.0 at 0 Hz; refuses a negative rate). Wiring a live caller is the open work; a spatial-PATTERN input (the port carries a scalar rate) is the genuinely absent half |
| **self-recalibration** | `substrate/signal_calibrator.py`, running-baseline forms per P1 |
| **future avenues** | open by construction — a newly identified channel joins this list and is built, on the same terms: named blocker, then channel, then fill, then measurement. Treating the list as complete is the failure this row exists to prevent |

````

## X2. Policy P0, safety

Source: `docs/POLICIES.md`, lines 132,138.

````text
**Safety is what makes aggressive self-improvement possible, not what limits it.** The self-modification
path is sandbox-verified, arm-safety firewalled, and rolled back byte-exact on any gate failure —
which is precisely why it can be left ON. A self-improving system that cannot be rolled back is one
that gets switched off after its first bad night, and then it improves at zero. The safety envelope
(five brainstem files, E-STOP never relaxed) is **not** an avenue of self-improvement and is never a
target of it: the brain may rewrite what it thinks, never what stops it. That boundary is what buys
the freedom in the rest of this policy.
````

## X3. Policy P1

Source: `docs/POLICIES.md`, lines 142,155.

````text
## P1 — Brain-native / no-hardcode

Every behaviour-arbitrating value must be a **learned weight** or a **running-baseline-relative** form
(three-factor R-STDP / e-prop; running EMA or `SignalCalibrator` quantile), not a
magic constant. Corollary: **never keep a constant fixed** — when a hardcode resists replacement, the
blocking constraint is usually the bug, not the number.

**Honesty guard (defeasible only by gate evidence):** a constant may stay fixed in exactly three proven
cases — (a) it is a fixed point on a **normalized** output (e.g. a threshold on a `tanh` confidence in
[-1,1] is dimensionless, like `p ≥ 0.3`); (b) a running-baseline replacement is **not reproducible from
the persisted policy** (e.g. a durable-reload contract persists weights but not the running baseline);
(c) the constant is **inert** (default-off, zero live callers) so a learned form would never charge.
Reuse anchors: `plasticity/r_stdp.py` (`w += lr*d*e`), `substrate/signal_calibrator.py`, the
`_*_base` running-EMA idiom, `engine/brain.py::_drive_w`.
````

## X4. Policy P1 amendment, sample size

Source: `docs/POLICIES.md`, lines 180,195.

````text
A campaign's seed count is a constant like any other, so P1 binds it: derived, never habitual. **The incident it would
have caught:** E1 (2026-10-19) ran a fixed 8 seeds; its `_plan_w` harm signal needed about 26 for power .8 and
ValenceLearner's about 114, so a replication at 8 seeds would mostly have read INCONCLUSIVE.
1. **Derived.** Every pre-registration carries a "Sample size (P1)" section: the measured SD the target comes from (a
   prior run's paired SD or a pre-registered pilot), the effect the claim needs, and the fixed-sample target at power .8
   (P8 null-scale amendment item 4's bar) after the pre-registration's own multiplicity correction across endpoints.
2. **Sequential where runs allow.** Named looks (seed blocks), a named alpha-spending boundary per look, a non-binding
   futility bound, and a hard cap: the fixed-sample target times the design's inflation factor, so power at the cap is
   still at least .8. A campaign stops only at a look and only on a written boundary; seeds added after an unregistered
   look void the reading. **A futility stop, or a cap reached without crossing, is not a null by itself:** it reports the
   mde at the seed count reached, and P8 item 4 decides (INCONCLUSIVE unless that mde is at or below the claimed effect).
   So a futility stop is taken only at a pre-registered look whose mde, computed from the pre-registered SD at the design's
   alpha, is at or below the claimed effect (in practice a look at or past the fixed-sample target); before such a look the
   campaign continues, and the simulation reports the probability of every outcome, INCONCLUSIVE included.
3. **A fixed count** only for a one-shot run, its power stated before data; a result at an underpowered count is
   INCONCLUSIVE (P8 item 4).
````

## X5. Policy P2, a measurement that exists

Source: `docs/POLICIES.md`, lines 234,237.

````text
**"Better" requires a measurement that exists.** If the two mechanisms cannot be compared by any
benchmark in this repo, the swap is not P2-eligible and the answer is *build the benchmark first*, not
*pick the more fashionable one*. An external framework being newer, more elegant, or better publicised
is not evidence. This guard is what stops P2 from becoming a fashion treadmill.
````

## X6. Policy P4

Source: `docs/POLICIES.md`, lines 384,401.

````text
## P4 — One brain / no replication

**There is only 1 brain.** A build must **utilize** the canonical brain functionality, never
**re-implement** it — that causes bloat. The canonical brain is a clean 3-layer **composition**:
`engine.brain.Brain` (cognition + circadian clock) → composes `engine.live_brain.LiveBrain` (perception
+ workspace) → composes `engine.autonomous_loop.AutonomousArm` (action + reward + arm + SAFETY).

**Composition is NOT replication** (important): `Brain` owning an inner `LiveBrain` + wake/sleep loop is
the *correct* design — it delegates, it does not re-implement. The bloat P4 targets is a **second**
definition of a stack class (a parallel "brain"), a consumer standing up its **own** brain + drive-loop
+ reply engine, or duplicate world-model / Q-learner families.

**Mechanized:** `gates/replication_guard.py` (in `run_selfchecks` CORE) asserts each canonical stack
class (`Brain` / `LiveBrain` / `AutonomousArm`) is defined **exactly once**, in its canonical module,
unless a known duplicate is on the `PENDING_RETIREMENT` allowlist (with a reason). The single sanctioned
construction path is **`engine.brain.make_brain()`** — consumers obtain the brain through it rather than
calling `Brain(...)` directly. "One brain" = one canonical class + one construction path, not a
process-wide singleton (the daemon, a chat session, and a test each legitimately own an instance).
````

## X7. Policy P4c

Source: `docs/POLICIES.md`, lines 438,452.

````text
**Owner directive, 2026-08-04: EVERY CURRENT BUILD IN THIS PROJECT IS PART OF THE BRAIN, AND EVERY
FUTURE BUILD MUST BE PART OF THE BRAIN.**

**There is no "outside the brain" in this project.** Not `research/`, not `training/`, not
`integrations/`, not `gcp/` or `infra/`, not `tools/`, not a script at the repo root. A file that
exists in this tree is either part of the brain or it is retired; there is no third category and
"it is only a helper / only the UI / only the launcher / only a benchmark" is not a disposition.
The directory a build happens to sit in is a fact about the filesystem, never a statement about
whether the build is part of the organism.

**Every FUTURE build lands inside the brain, from the start.** A new build is written into the
governed tree, registered, self-checked and gated as part of the work that creates it -- not parked
somewhere ungoverned to be promoted later. `reasoning/` is not a parking lot. "Build it here now,
integrate it properly later" is how a tree accumulates capability it cannot account for, and every
one of the defects this policy set exists to catch was found in exactly that residue.
````

## X8. Policy P4d, the engine

Source: `docs/POLICIES.md`, lines 541,620.

````text
### P4d — THE ENGINE: TWO NETWORKS THAT GROW TO SOLVE, INSIDE THE ONE LAKE

**Owner directive, 2026-09-25: the owner's diagram SNDL-Engine.drawio (labels verbatim in
`specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md`) and the owner's answers and
four decisions that day. Review-enforced, PROVISIONAL until its gate (below) is built and counted,
which retires the marker in the same commit; its placement, and its wording beyond the source lines and
the (owner decision) tags, are disclosed session calls.** Source
lines: *"Audit any part of the project including POLICIES.md and CLAUDE.md to follow this new
structure"*; *"Weights transport is allowed as long as the engine can work, the repo should be
reorganized to fit the new structure as well. 2 networks are allowed as long as it fits the new engine
structure"*; *"The brain regions should be neurons and not coded like the current work tree structure
on github"*. Its incidents are in `docs/POLICIES_EVIDENCE.md`.

**The engine (a directive; specs/022's G rows build it).** The BRAIN, one network inside the one lake, grows NEW NEURONS to solve a problem and
feeds them into the LIQUID RESERVOIR, a second network into which it also transports weights. READOUT
NEURONS, driven by the reservoir and tuned by the brain through a learning rule, return to the brain,
which recalls anything in the lake because it lives there.

**Organizing unit: grown columns on an anatomical map (owner decision C).** Growth adds small
column-sized batches where error builds up; every grown neuron carries a position, layer, Dale sign,
region label and the problem that grew it, in the lake; wiring follows rules (layer target × distance
kernel × shared-partner bonus), not a copied diagram. A region is a LABEL read off the map and
measured, never a code package; anatomical data is a fitted prior that must beat a shuffled copy; each
part stands on its deciding test (plan G7: T1-T4); the
repository is reorganized to the engine's components (plan G8); each move re-points every path-keyed rule in the
same commit.

**The rules are the directive;** its named mechanisms (liquid state machine, STDP, topographical
clustering, predictive coding, simulated annealing) are examples, chosen by a benchmark that exists
(P2) and credited at measurement (P8). The reservoir is spiking: only spiking candidates are selectable
(owner decision "Spiking only can win").
- Grow only while a problem's solved predicate fails; stop, attempt, repeat. A contradictory problem is
  a data diagnosis, not a trigger; "solved" is a predicate on a normalized held-out score (P1 case
  (a)), fixed when the problem is posed and scored on data the growth did not fit.
- **Pause at a budget (owner decision):** each problem's growth spends a budget relative to a
  persisted running baseline (P1); at the limit the brain reports UNSOLVED, stops growing, and keeps
  the problem OPEN to retry after sleep or new teaching.
- After a solve, sleep prunes and saves the new neurons and the problem's data; the solve requests
  sleep from the daemon's one scheduler (P2). Units are journaled into the lake when grown; a prune
  removes a unit from the active network, never its lake record.
- **Owner, 2026-09-27, verbatim:** *"The brain should still be able to sharpen its understanding while
  sleeping, using synaptic plasticity, just like how the fly brain is still able to learn new skills while
  being a frozen snapshot"*; *"The sleep cycle should be similar to actual human sleep and lasts longer to
  rewire the entire brain to improve capability."* Operational reading, a session call (Astra's
  recommendation the owner had saved, refined by the owner-ordered 2026-09-29 literature check in
  `specs/022-unified-brain-arc/evidence/astra-architecture-2026-09-27.md`): an extended, resumable
  capability-improvement process in which every plastic circuit is eligible, while synapses and structure
  change selectively by strength, activity and tags, judged by held-out retention and cost.

**Permitted, on conditions this file keeps.**
- **Two networks:** two jobs, not P2's additive failure; inside each job exactly one survives (one
  reservoir, one grower, one stop rule, one tuning rule per readout job).
- **Weight transport into the reservoir** (copied values or driving activity) feeds its activations;
  the e-prop invariant's transport stays forbidden.
- **"The engine can work" is a P8 criterion,** pre-registered: a reachable red (on a problem the current
  network provably cannot solve, the engine with its reservoir removed, or its feed, transport or return
  path neutered, must lose), a control that is not the engine (a presized growth-OFF twin at the same
  neuron budget; random growth), and per-part neuter attribution. A measured null never deletes an owner-drawn part (the two networks, the reservoir, the return path): its implementation is reverted, it is not claimed, and the owner decides on the evidence; a part of decision C whose deciding test reds (plan G7: T1-T4) is deleted and the owner told, as the brief the owner chose C from states, after the one 10x re-test the P8 null-scale amendment requires (owner, 2026-10-23);
  transport, permitted "as long as the engine can work", lapses only on its own measured failure, the
  whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing.
- **Reservoir state in the lake, rebuilt at start (owner decision):** `make_brain()` builds the
  reservoir, the one drive ticks it, and it is gated like any build (P4). No separate store: its seed,
  learned deltas, transport record and fed-in neurons are lake records, and a restart rebuilds it
  exactly. The drawn ellipse is the NETWORK boundary, not the durability boundary.
- **Wired and charged:** each drawn connection is a typed wiring-manifest port with a measured charge;
  named brain neurons consume the readout's return, and their own output changes when it is neutered.
  A connection that charges nothing is reverted, reported, and stays build work (P0), never kept
  because the drawing has it.
- **Unchanged:** the envelope (the five `brainstem/` files move or change only with explicit owner
  approval; no growth into a scaffold region), determinism for every network's tick, the retention
  rule, e-prop.

**Gate specification:** an engine-works red composed from its rows under the plan's paired-seed rule;
a reservoir rebuild check in the `lake_rebuild_gate` pattern with a planted-divergence red; a
provenance check (every grown-unit record carries its position, layer, sign, label and the problem that
licensed it, and a saved record the sleep that kept or pruned it; an unlabeled unit is refused); the
drawn connections as manifest ports with port charges. Count each before promoting; a rubber-stamp-sized
output kills that gate, not the directive. The engine-works red is a campaign: counted once, by G9, then
review-enforced. **Not claimed:** fluid intelligence from a liquid plus a readout, a
sleep-pruning or sleep-plasticity benefit, growth from a unit count.
````

## X9. Policy P8, what an invented method owes

Source: `docs/POLICIES.md`, lines 923,942.

````text
### What an invented method owes

The licence is broad, so the burden is explicit. An invented method ships with:

1. **A success criterion with a reachable RED.** Construct the input that makes it fail, and record
   it. If no such input exists, the criterion is **deleted, not weakened** (F11). This is the whole
   policy in one line: invention is free, a metric that cannot fail is not.
2. **A control that is not the method itself** — an untrained twin, a permutation or label-shuffle
   null, or a neuter-A/B. `tools/charge_probe.py` is the template: it carries an external positive
   control proving the harness is sensitive at all before any verdict it returns means anything.
3. **Attribution** — which part of the invention produced the gain, by per-item neuter rather than by
   the total moving.
4. **Unprompted disclosure** of contamination, overlap, or a precondition that makes a check vacuous.
5. **Deletion on a null.** An invented method that measures nothing is removed, not parked behind a
   flag. **That is the licence working, not the licence failing** — and it is the outcome P8 expects
   most often.

**The transferable rule, and it is the one that should survive if the rest of this section is ever
forgotten: an invented method's debt is not proportional to how clever it is — it is proportional to
how load-bearing its output is.**
````

## X10. The owner diagram: connections and callouts, as transcribed

Source: `specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md`, lines 21,36.

````text
Connections:
1. Brain -> New neuron(s). The brain generates new neurons to solve a problem.
2. New neuron(s) -> Liquid Reservoir: "Neurons is fed into the Reservoir".
3. Brain -> Liquid Reservoir: "WEIGHTS TRANSPORTED BY THE BRAIN".
4. Liquid Reservoir -> Readout neurons.
5. Brain -> Readout neurons: "THE BRAIN TUNES NEURONS VIA A LEARNING RULE (e.g.: STDP, Topographical Clustering,
   Predictive coding)".
6. Readout neurons -> Brain, a return path: "THE NEURONS GAIN RELATIONAL PROPERTIES AND INFORMATION TO CONNECT TO THE
   BRAIN".

Callouts, the owner's rules of operation:
- "AFTER GAINING NEW NEURONS, THE BRAIN STOP GENERATING NEW NEURONS AND ATTEMPTS TO SOLVE THE PROBLEM. IF THE PROBLEM
  DOES NOT GET SOLVED, THE BRAIN REPEATS TO GENERATE MORE NEURONS UNTIL PROBLEM IS FULLY RESOLVED."
- "AFTER PROBLEM IS SOLVED, THE BRAIN RUNS A SLEEP CYCLE TO PRUNE AND SAVE THESE NEW NEURONS AND DATA OF THE PROBLEM.
  THE BRAIN DO SO USING A METHOD (Either Simulated Annealing or something different)"
- "THE BRAIN CAN RECALL ANY INFORMATION WITHIN THE SAME DURABLE DATA LAKE ENVIRONMENT BECAUSE IT LIVES INSIDE THE SAME
````

## X11. Plan, combined architecture: the annealing line

Source: `the plan on this branch`, lines 1110,1115.

````text
                                     ^       |
                                     |       v
                              bounded delayed NS feedback (N, experimental)

measured lake workload -> offline annealing -> validated derived cache/index plan
                                         -> guarded activation or keep incumbent
````

## X12. Plan, combined architecture: what annealing searches

Source: `the plan on this branch`, lines 1130,1134.

````text

The lake is memory, not itself a learner. Retrieval provides evidence or a replayable example;
the existing neural learner changes weights. New units must earn retention on untouched data,
not on a replayed training example. Fluid state supplies candidate temporal features, not an
answer oracle. Annealing searches storage/access configurations, not truth, labels or safety rules.
````

## X13. Plan, order of the A workstream

Source: `the plan on this branch`, lines 1154,1159.

````text
   persistence subsystem. No claim of end-to-end continuity precedes both sets of restart proofs.
3. N1-N5/T096-T100 keep their Phase 2 exit and Phase 4 consumer prerequisites. B1 precedes N2;
   when N4 selects durable recall/replay as its task, R1-R3 must first supply that accepted path.
4. A1/T105 records the workload and feasible search space after R1; A2/T106 can evaluate copies
   offline. A3/T107 activates only a proven candidate after affected R2/R3 continuation tests.
   Neither A nor N bypasses T073/T074, Phase 4's exit or FR-025/OD-2 for autonomous promotion.
````

## X14. Plan, the A workstream (T105 to T107)

Source: `the plan on this branch`, lines 1278,1320.

````text
### A workstream - simulated annealing for lake access, not memory deletion (T105-T107)

**A1 / T105; FR-040, SC-018.** Pre-register an offline/sleep-time discrete search over bounded
derived-cache membership and index/access configuration on a frozen, representative query trace.
Co-recall grouping may reorder DERIVED lookup structures, never the canonical event sequence.
Keep replay selection fixed in the first experiment to isolate storage effects. Record warm and
cold cache runs, rare/old queries, access drift, p50/p95 latency, peak resident bytes, physical
reads, write amplification, checkpoint/rebuild/restart cost and total optimizer amortization.
Use chronological train/validation/test query splits; no held-out query informs the search.

For feasible configuration x, preregister normalized scales and nonnegative weights in:

```text
J(x) = wL * p95_latency/L0 + wM * peak_bytes/M0
     + wI * physical_reads/I0 + wW * write_bytes/W0 + wC * rebuild_cost/C0
accept worsening proposal with probability exp(-(J(new)-J(current))/temperature)
```

Every denominator is positive and fixed from the baseline, never the candidate. Feasibility is
checked BEFORE scoring/acceptance: exact retrieval/retention/rebuild correctness, bounded staleness,
memory/latency/append limits and source-event order are hard constraints, not cheap penalty terms.
No temperature can accept an infeasible candidate. Pin neighborhood moves, initial temperature,
cooling/reheat policy, seeded RNG, evaluation budget and stopping rule on training/validation;
keep the best feasible configuration separately because the last accepted state may be worse.

**A2 / T106.** Reuse incumbent storage/measurement primitives. Compare annealing with unchanged
configuration, measured LRU/recency cache policy, greedy search and equal-budget random search.
Score all candidates on identical trace/seed pairs and actual end-to-end costs, including search
and build cost over a declared deployment horizon. Require a prospective held-out primary benefit
over the incumbent AND simpler search controls without violating any secondary bound. A-R1
rejects invalid candidates and bad acceptance/schedule/RNG behavior using constructed controls;
A-R2 fails on no benefit, hidden search cost, trace leakage or a regression after workload drift.
An optimizer returning a lower training objective is not a demonstrated lake improvement.

**A3 / T107.** Write candidates only to disposable derived state against a recorded lake
watermark. Validate logical equality, source digests and continuation before an atomic manifest
switch at a safe boundary; concurrent appends require watermark reconciliation or a retry, never
a stale switch. Keep the prior derived configuration recoverable and refuse corrupt/incompatible
candidates. Persist accepted config, workload/evaluator hashes, RNG/search state, costs and lineage
in the existing lake state/retention system; a missing cache is rebuildable, not amnesia.
Fault-inject interrupted builds and switches and demonstrate recovery with an unchanged canonical
lake. A-R3 also refuses wake-path optimization, unbounded search and self-reported candidate scores.
Autonomous later promotion needs T073/T074 and FR-025/OD-2; no new approval for protected surfaces
````

## X15. Plan, Phase 5: the self-build proposer, evaluator and archive

Source: `the plan on this branch`, lines 2268,2278.

````text
*DATED NOTE 2026-09-10: the T071 conjunct is DISCHARGED (evidence/s2-exit.md); Phase 5 still waits on Phase 4 -- T070, T077-T082 all OPEN.*

*DATED NOTE 2026-09-15 (T070 panel of 2026-09-14): T070 ran 2026-09-10 (campaign run 2 at `c1aac92`, pin `ab09b9b`;
evidence/t070-integration-kernel.md 3.3: verdict NOT MET; tasks.md T070 `[X]` at `c56a730`); the port's fate per 3.4's
adjudication: DELETED under 2.6 in `994ff0b`. Phase 5 still waits on Phase 4 -- T077-T082 open, no c-exit.*

- **T072** proposer un-latched (rank 7 incl. its `note_cycle` clause: a futile set counts as exhausted for
  its source); red: `distinct candidate keys reachable` ≤ 1 (red today); positive control: two hand-named
  operators yield 2 keys. **T073** evaluator cascade on harness-only evidence, stage 2 = Phase 4's
  benchmark (why this phase waits). **T074** archive + MAP-Elites cells (adopted, disclosed — not a P8
  invention) as an IMMORTAL record class with its bytes/tick ceiling and P4b red. **T075** cockpit rows.
````

## X16. Plan, row G9: where the campaign runs

Source: `the plan on this branch`, lines 2047,2047.

````text
  2026-09-25.)* Run in scratch brains (throwaway homes, never the live lake) on G2's problems, taught through G0's
````

## X17. Spec FR-025

Source: `specs/022-unified-brain-arc/spec.md on origin/main at 6380fd807`, lines 145,145.

````text
- **FR-025**: Proposals MUST be diffs against named parents on declared mutation surfaces, evaluated by a staged cascade on harness-only evidence with resource terms, archived with MAP-Elites descriptors; the evaluator, invariant set, surface declaration, and envelope are hash-pinned outside the surface; diffs touching them require owner approval. **The proposer is INTERNAL-ONLY (owner, 2026-08-19): no external LLM, API, or third-party model generates candidates — generation is declared mutation operators + the transform registry + the brain's own faculties as they mature (P4: one brain; the brain relies on no model other than itself).**
````

## X18. Spec FR-040

Source: `specs/022-unified-brain-arc/spec.md on origin/main at 6380fd807`, lines 166,166.

````text
- **FR-040** (A, 2026-09-22): Simulated annealing MUST first search only derived cache/index/access configurations offline on frozen training/validation query traces, with finite seeded search budgets and hard retrieval, retention, durability, watermark and resource constraints. It MUST compete with unchanged, LRU/recency, greedy and equal-budget random controls on held-out workloads including amortized optimizer cost. Promotion requires SC-018 and a recoverable validated atomic switch; autonomous promotion additionally requires T073/T074 and FR-025/OD-2. No canonical memory deletion/relabeling/reordering, reduced fsync durability, new durable store, protected-surface modification or revival of the retired neuron pager is permitted by this workstream.
````

## X19. Spec SC-018

Source: `specs/022-unified-brain-arc/spec.md on origin/main at 6380fd807`, lines 209,209.

````text
- **SC-018** (A, OPEN): annealing MUST demonstrate preregistered held-out primary benefit over incumbent and simpler search controls after including search/build amortization, without correctness, recall or resource regression (A-R1/A-R2). Interrupted build/switch, stale watermark, corrupt state and invalid-promotion controls MUST preserve source records and recover/refuse explicitly (A-R3). A lower training objective or a retained incumbent after a failed search is not a passing improvement claim.
````

## X20. Spec OD-2

Source: `specs/022-unified-brain-arc/spec.md on origin/main at 6380fd807`, lines 224,224.

````text
- **OD-2**: Promotion of any self-modification diff touching the evaluator, invariants, mutation-surface declaration, or safety envelope requires per-instance owner approval (FR-025).
````

## X21. Plan, the A workstream: what the first search cannot do

Source: `the plan on this branch`, lines 1320,1330.

````text
Autonomous later promotion needs T073/T074 and FR-025/OD-2; no new approval for protected surfaces
is implied here. A failed candidate leaves the incumbent running and its failure evidence visible.

This first search cannot delete or downgrade IMMORTAL records, rewrite facts/labels, change
durability/fsync policy, mutate canonical segments, alter compaction retention, resurrect the
retired neuron pager, or create a second learned-memory store. Physical re-layout/compaction or
adaptive replay optimization would need a separately preregistered extension with its own
migration and learning-attribution proof. Simulated annealing is a search heuristic, not a claim
that stored data becomes intrinsically more intelligent. Earlier
[annealed data-placement research](https://research.ibm.com/publications/improving-server-performance-on-transaction-processing-workloads-by-enhanced-data-placement)
motivates a comparison, not a performance prediction for this brain.
````

## X22. Plan, row G6: (a) incumbent pruners and (b) the sleep mask search

Source: `the plan on this branch`, lines 1934,1952.

````text
  - (a) Measure the incumbent sleep pruners first. Each owes a pre-registered neuter-A/B bar; a
    miss retires it or requires a justified P3 exemption.
    *DATED 2026-10-28 (owner #1039):* the three capabilities retired on 2026-10-13 (automatic replay/deposit,
    Benna-Fusi rest/rebind, automatic `attractor.sleep` learning) are not incumbents to measure here;
    `AttractorNet.downscale_prune` and the structural rewire remain (`evidence/g6-sleep-durable-memory.md` A3 and
    2.3).
  - (b) Neuron-mask annealing by JOINT-MASK VALIDATION:
    - fit and replay on training episodes;
    - score masks with the readout refit on training data only;
    - select on validation constraints;
    - judge the frozen winner once, on untouched future and rare-task tests;
    - charge search and restart costs.

    It runs against no-prune, the incumbent, greedy and equal-budget random search. A1-A3 cover lake
    access only and are not this row.
    *(Added 2026-09-25, the engine.)* The mask ranges over the solved problem's new neurons and their feed, readout
    and return synapses. The solved predicate on untouched validation is a HARD constraint: a mask that unsolves the
    problem is infeasible, not merely penalized.
    *(Astra, owner-saved 2026-09-27.)* Keep that solved-problem mask as one arm; a separate eligible-brain arm may
````

## X23. Plan, red G-R6

Source: `the plan on this branch`, lines 2390,2390.

````text
| G-R6 | (a) an incumbent pruner misses its pre-registered neuter-A/B bar (it is then retired or given a justified P3 exemption); the annealed mask breaks a retention bound on untouched tests, its savings vanish after costs, it does not beat greedy or random search at equal budget, pressure gives no budget-matched pressure-specific retention gain, or a restart loses a lesson or diverges; *(added 2026-09-25, the engine)* a mask that unsolves the problem is accepted, or a fresh process does not re-solve a saved problem without regrowth or new teaching; *(2026-09-25, the docs panel's fold)* or a kept or pruned unit's saved record does not name the sleep that kept or pruned it; *(Astra, owner-saved 2026-09-27)* extended sleep gives no registered held-out capability gain over equal-compute replay/plasticity controls, exceeds the old/rare-task interference bound, accepts fabricated evidence, lacks measured eligible-brain participation, or loses its accepted gain or stage on fresh-process restore | no-prune, incumbent, greedy and random search; clock-only and shuffled-pressure schedules; the uninterrupted twin; each incumbent pruner's neutered twin; *(2026-09-25)* the solved-predicate constraint, the fresh process; *(2026-09-27)* no/uniform/staged replay, fixed-topology plasticity ON/OFF, structural plasticity ON/OFF, matched short/extended work budgets, stage-order shuffle when credited, untouched evaluation with learning OFF | G6 / T114, PLANNED |
````

## X24. Plan, the engine audit: what sleep already does

Source: `the plan on this branch`, lines 1651,1655.

````text
  - the sleep tick overwrites those weights (rewire, relax) and replays its ring.
- **Sleep already prunes.** The sleep tick runs R-STDP replay, `StructuralRewiring.rewire`, the
  Benna-Fusi relax, `AttractorNet` downscale-and-prune (measured 2026-08-05: real removal, no
  demonstrated benefit) and the earn-your-place prune. No simulated annealing exists in the tree.

````

## X25. Plan, the audit table row on self-improvement

Source: `the plan on this branch`, lines 552,552.

````text
| self-improvement | the self-build route fires, has kept zero self-modifications, breaker latched | audit P0 row |
````

## X26. Plan, Part I, item 2

Source: `the plan on this branch`, lines 2552,2556.

````text
2. Read this file (`specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`). Find the first task whose exit
   artifact (`evidence/<phase>-exit.md` or the task's evidence file) does not exist on `main`. O4 and O5
   are ratified (2026-09-02), so W1 onward needs no further RATIFICATION gate; every task
   keeps its own reds, a scene or loader change stays an envelope-approval event, and C2's `reason_out`
   deletion is asked when C2 lands.
````

## X27. Plan, the N workstream: null disposition and backward passes

Source: `the plan on this branch`, lines 1414,1424.

````text
4. **Null disposition by charge.** Any SC-014 branch that does not wire the coupling to a live consumer under N5
   DELETES the solver and coupling modules in that fold (the re-landable hash is kept). P4d's rule that a null never
   deletes an owner-drawn part protects the reservoir, not this fluid coupling, which the engine drawing does not show.
5. **Backward passes are scoped by what the tape touches.** No adjoint or backward-in-time tuning of the brain's learned
   weights (2026-09-15 note 1). An adjoint solve is allowed only as an offline design instrument whose tape is confined
   to fluid state, with the filtered activity r[k] exogenous; a tape that reaches any membrane, spike or filtered-
   activity variable is forbidden. The adjoint module declares its symbol `EXACT_GRADIENT` in its own `GRADIENT_CLAIM`
   (the form `gates/gradient_claim_gate.py` reads), and that holds only while the symbol RETURNS a gradient and never
   steps an optimizer, and only under POLICIES' live-path reachability scope, not because it is called offline. Its
   reds are separate constructed tapes that reach a membrane, a spike and a filtered-activity variable, each of which
   must be refused, beside an accepted fluid-only tape; the declaration alone proves nothing (review-only, POLICIES).
````

## X28. Tasks T072 to T074

Source: `specs/022-unified-brain-arc/tasks.md on origin/main at 6380fd807`, lines 170,172.

````text
- [ ] T072 [US4] INTERNAL-ONLY proposer (FR-025 as clarified — no external LLM/API): mutation surfaces declared as an explicit PER-FILE (per-SYMBOL where feasible) ALLOWLIST — directory-prefix surfaces FORBIDDEN, so no gate/invariant/instrument file can ever fall inside a surface; hand-named mutation operators + the DEHARDCODE_TRANSFORMS registry as generators, diff-vs-parent Proposal records in the lake; composes SelfModHarness sandbox/rollback (ported forward, CRLF anchors fixed, `_TARGET_TIER` replaced by the allowlist); in `basal_ganglia/proposer.py`
- [ ] T073 [US4] Evaluator cascade — P8 invention #5: stage-0 (imports/contract/surface-confinement) → stage-1 (seeded short run + invariants) → stage-2 (capability benchmarks + gate battery); fitness dict WITH resource terms; HARNESS-ONLY evidence (candidate-emitted text ignored — the DGM red reproduced as a test); hash-pinned evaluator/invariants/surface/envelope; held-out twin evaluator; owner-routing for pinned-byte diffs (OD-2); in `basal_ganglia/evaluator.py`
- [ ] T074 [US4] Archive-not-champion + MAP-Elites cells on brain descriptors (resident-vs-paged, page-fault rate, spikes/sec, participation breadth, bytes/tick) with island threads + additions-counter migration; the archive is an IMMORTAL lake record class (tag + migration disposition + P4b restart red: write cells, kill, read back); in `basal_ganglia/proposal_archive.py`
````

## X29. Task T100

Source: `specs/022-unified-brain-arc/tasks.md on origin/main at 6380fd807`, lines 223,223.

````text
- [ ] T100 [N5] After N-R1-N-R5 and budgets pass, register and wire declared live wake/recall consumers and repeat the gates there; add provenance and bounded Phase 5 viscosity/filter/coupling mutation surfaces only after T073/T074 and existing prerequisites, with lake lineage/archive/retention and FR-025/OD-2 protections. N-R6 must reject premature/out-of-surface/fabricated/resource-violating candidates. Record SC-014's measured verdict; no new instrument is claimed already in CI.
````

## X30. Tasks T105 to T107

Source: `specs/022-unified-brain-arc/tasks.md on origin/main at 6380fd807`, lines 234,236.

````text
- [ ] T105 [A1] Pre-register the non-destructive annealing workload, hard feasibility constraints, normalized objective, finite seeded search/cooling/neighborhood schedule and amortization horizon (FR-040/SC-018); train/validation/test query traces include cold/warm, rare/old and drift cases. Initial search changes only derived cache/index/access configuration; replay policy and canonical records remain fixed.
- [ ] T106 [A2] Implement and measure offline annealing against unchanged, LRU/recency, greedy and equal-budget random controls using incumbent lake primitives (FR-040/SC-018); preserve best feasible candidate, reject invalid proposals before stochastic acceptance, and demonstrate constructed acceptance/RNG/constraint faults (A-R1). A-R2 held-out benefit includes search/build cost and all correctness/regression bounds; record a null honestly, never weaken the criterion.
- [ ] T107 [A3] Validate/promote only earned derived configurations at a reconciled lake watermark (FR-040/SC-018): logical/source-digest equality, restart and interrupted-build/switch tests, atomic recoverable activation, bounded sleep-only execution, persisted lineage/search state and provenance (A-R3). Retain incumbent on failure. Autonomous promotion additionally requires T073/T074, Phase 4's exit and FR-025/OD-2; no canonical deletion, fsync reduction, protected-surface change or neuron-pager revival.
````
