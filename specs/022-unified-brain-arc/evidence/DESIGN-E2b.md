# LANE E2b -- BUILDING the four readiness pieces (DESIGN, the honest phase 2)

> **Gate 10 label (2026-12-06, A+B ruling):** pointer only. E2b's loop is built through `CanonicalGrowthAdapter.for_brain` with `diagnosis=False`: the certificate was OFF, so this record carries no certificate outcome. Finding: `specs/022-unified-brain-arc/evidence/gate10-certificate-chat-learner-POINTER-1206.md`.

Worktree `fcc-e2-1116`, base origin/main f93f94f9. Design round: `src/` is untouched;
this document plus `tests/test_fcc_e2b_pieces.py` are the deliverables. It supersedes
`DESIGN-E2.md` (phase 1), whose verdict -- relax `require_ready` -- is REJECTED.

## 0. The binding finding, and what "honest phase 2" means

The orchestrator ran `e2-round1-src.patch`: it makes the phase-1 reds pass by making
`CanonicalGrowthAdapter.require_ready` stop raising, but it BREAKS two tests that pass
on base:

- `tests/test_g9_growth_adapter.py::test_actual_adapter_admits_only_after_durable_birth_and_survives_restart`
  (lines 158-165): pins `adapter.readiness()` to the four-name tuple and
  `adapter.require_ready()` to raising with "G6 deciding mask/progress carrier" in the
  message; the restart child (lines 122-124) pins the same tuple in a fresh process.
- `tests/test_g9_growth_adapter.py::test_attempt_uses_actual_writer_and_resumes_schedule_in_fresh_process`
  (lines 184-204): the same readiness pin at the head of the attempt/resume scenario.

Those pins are TRUE statements about the base: the four named pieces do not exist.
Relaxing the gate would declare readiness for capabilities that are not there
(`docs/POLICIES.md` P3 no-dormancy, P8 invention burden: a green that over-reads).
So phase 2 is the opposite move: BUILD the four pieces, and only then let `readiness()`
say `()` -- because it has become true. The two restart tests' pins are amended in the
SAME commit as the capabilities, with `tests/test_fcc_e2b_pieces.py` (one red per piece,
each failing on base because the capability itself is absent) as the evidence that `()`
is earned. The round-1 patch cannot make those reds green: it creates none of the four
capabilities.

## 1. Where the four names live (the contract being truthed)

- `src/snn_data_lake/growth/growth_loop.py:921-945` -- `readiness()`. The bound branch
  (937-942) hardcodes the four names; the unbound branch returns `_MISSING` (636-641);
  the beta rule (930, 943-944) is separate and stays.
- `growth_loop.py:947-949` -- `require_ready()` raises `G9_A_UNREADY` unconditionally.
- `growth_loop.py:465-466` -- `GrowthLoop.__init__` calls `require_ready` on a canonical
  adapter (the loop gate); `growth_loop.py:797-809` `_require_engine` revalidates the
  binding (owner identity, latch, sha256, actor factory) on every read.
- Pins on base: `tests/test_g9_growth_adapter.py:158-165` and `:122-124` (the four-tuple,
  bound); `tests/test_growth_loop.py:866-900` `_canonical_missing()` and `:1084-1125`
  (the unbound `_MISSING` list and its refusals). The UNBOUND list is a different, also
  true statement (an unbound adapter lacks even the ports) and is NOT amended here.

The four names, with their definitions' homes:

1. `retention_select`
2. `actual grown-source/admission binding`
3. `G6 deciding mask/progress carrier`
4. `retention final read (G9_RETENTION_FINAL_UNRECORDED) until durable consumption exists`

## 2. Dependency order

Build order 2 -> 1 -> 3 -> 4 (names above), then the readiness amendment (section 7):

- **Piece 2 (grown-source/admission binding) first**: nothing deciding can run until
  the loop can grow through the adapter at all -- the loop produces the solved record
  every later piece consumes, and its gate opens only at the end anyway.
- **Piece 1 (retention_select) second**: the select read exists mechanically; the
  missing half is the verdict (`retention_ok`) that the carrier's evaluate consumes.
- **Piece 3 (the G6 carrier) third**: it consumes pieces 2 and 1 (a solved record, real
  feasibility) and produces the frozen winner whose digest keys piece 4's record.
- **Piece 4 (durable final read) last**: it is keyed to piece 3's frozen winner and is
  refused today at its own site (`growth_loop.py:842-854`).

## 3. Piece 2 of the build -- "actual grown-source/admission binding"

### 3.1 What it must do (spec and ticket evidence)

- G3 pre-registration `specs/022-unified-brain-arc/evidence/g3-growth-loop.md` 2.5: THE
  TRACE-TRAINED CANDIDATE SOURCE -- one capacity candidate's input row trained on the
  multiclass residual with an eligibility trace and a FIXED RANDOM feedback vector,
  never a transposed forward weight (2.9 C7). Implemented at
  `growth_loop.py:367-399` (`trace_train`) with `label_probabilities` at 402-406.
- 2.6: the loop grows in column-sized batches through the one source; write-ahead
  births; the ticket consumed by the single append (`grown_code.admit_rows`,
  `growth/grown_code.py:210-228`).
- `specs/022-unified-brain-arc/tasks.md` T111 [G3] (line 250): the grow-attempt loop,
  growth in column-sized batches, each neuron carrying G7's label. T117 [G9] (line
  257): "attempt; grow and feed (T111)" -- the engine end to end.

### 3.2 What exists already (P2: reuse first)

- `trace_train` is BUILT and pinned: deterministic per seed, moves the row, zero
  learning rate leaves it fixed (`tests/test_growth_loop.py:822-834`), and the transport
  gate finds no weight transport in the module (`:846-849`; the transposed-readout red
  at `:852-863`).
- The admission half is BUILT: `adapter.admit` (`growth_loop.py:956-1004`) requires
  durable births (`G9_DURABLE_BIRTH_REQUIRED`, 973-977) and source-owned projection
  columns (`G9_PROJECTION_REQUIRED`, 986-987), installs through
  `owner._g9_apply_source` (`engine/brain.py:5612-5714`), and is pinned end to end by
  `tests/test_g9_growth_adapter.py:150-181` (admit refuses without durable birth;
  restart restores the actor byte-equal).
- The loop's mechanics are BUILT and pinned against a scripted learner
  (`tests/test_growth_loop.py`): `_grow` (growth_loop.py:496-558, write-ahead births at
  529, spend before admit at 537, the segment check at 549-557), `_attempt` (572-578,
  the solved_sink emit at 576-577), `run` (580-626, the budget pause).

### 3.3 What is missing

No source is bound to the adapter's frozen construction items, so the loop has never
run with the canonical adapter: nothing draws trace-trained candidates from
`adapter._texts`/`adapter._labels` (frozen at `__init__`, growth_loop.py:672-687), and
`readiness()` names the piece because the loop-level binding
(draw -> G7 admission -> `adapter.admit` -> durable install -> `attempt` resumes the
schedule) has never executed. The loop's fuel does not exist as an engine capability.

### 3.4 Smallest real implementation

One method on `CanonicalGrowthAdapter` (growth_loop.py; the class spans 629-1044):

```
def grown_source(self):
    """A fresh independent draw of trace-trained candidates from the frozen items."""
    # items frozen NOW from adapter._texts/_labels and adapter.learner's current
    # drives (the 2.5 item shape: (ranks, onehot, label_probabilities(drives)));
    # per-candidate seed = self.seed + index (SEED_BLOCK 9000-10000,
    # growth_loop.py:410; refuse a draw that would leave the block, mirroring the
    # batch-seed block test);
    # frozen parameters = the tested trace_train calls (tests/test_growth_loop.py:824):
    # w0=(0.1,)*learner.n_in, threshold=1.0, window=12, tau=8.0, eta=0.05, epochs=20;
    # unit ids: per-source counter from 0; out=(0.0,)*len(responses) (sign-safe,
    # both signs);
    # batch shape: exactly one inhibitory unit, the LAST (the loop's pre-registered
    # shape, tests/test_growth_loop.py:676-677);
    # returns (units, evaluations), evaluations = epochs * len(items) * n -- the
    # matched-search-budget currency the loop already journals (growth_loop.py:505-507).
```

Each `grown_source()` call returns an INDEPENDENT draw (fresh counter); the loop is the
only journaling consumer in this slice, and a colliding second journaling source is
refused by the ledger's `known_unit` (named, honest). Changing any frozen parameter is
a pre-registration change and must change the red in the same commit.

### 3.5 Existing tests

- `tests/test_canonical_adapter_ready.py::test_the_growth_loop_accepts_a_fully_bound_canonical_adapter`
  (98-110) turns green when the gate opens -- but it does NOT discriminate the fake
  (the round-1 patch also turns it green). The discriminator is the new red below.
- `tests/test_g9_growth_adapter.py:150-181, 184-204` keep their admit/attempt/restart
  pins unchanged (they pass on base and test the admission half, which is built).

### 3.6 New red (a fake cannot pass)

`tests/test_fcc_e2b_pieces.py::test_the_loop_grows_trace_trained_candidates_through_the_bound_adapter`
-- fails on base with `AttributeError` at `adapter.grown_source()` (the capability's own
API does not exist), then pins: the drawn rows EQUAL an independent `trace_train`
computation on the adapter's frozen items (a placeholder or random source fails); the
one-inhibitory batch shape; and the loop run -- durable births == charged spend ==
`adapter.segment` (a gate relaxation alone leaves nothing to run, and a stub source
produces rows the provenance check refuses). Controls: `9 <= rec.spend_units <=
rec.budget` (the budget pause still binds the real source) and the terminal state is
SOLVED or UNSOLVED, never a crash. The loop is constructed with `diagnosis=False` and
`epochs=1`: the chat learner's certificate is orthogonal to the engine path (actor
teaching never touches the chat learner, so its kind is neither readable without
running nor relevant to growth provenance), and with the certificate off the loop is
deterministic -- it grows whole batches until the budget pauses (45 of 52) or an
attempt solves, whichever comes first, and both terminals are asserted.

### 3.7 Owner decisions / frozen pre-registrations

None new: 2.5/C7 pre-registered the rule; the parameters above are the already-tested
`trace_train` calls. The choice of WHICH learner's drives freeze the items (the bound
chat learner, `adapter.learner`, the same learner the certificate diagnoses) is a
design call consistent with the adapter's existing binding, disclosed here for the
panel.

## 4. Piece 1 of the build -- "retention_select"

### 4.1 What it must do (spec evidence)

- G6 A14 (`specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md:679-690`):
  for every old task the retention bound reads, `retention_select` is frozen before any
  search and is "read by `retention_ok` inside the search to reject masks". C26: a
  planted search that reads `retention_final` or `future` during selection must red.
- G3 2.6: `growth_loop.retention_ok` is the planned name (fixed at P3); it is C11's
  factual check, `growth_loop.py:101-103`: `(before - after) <= f_bound`, learning OFF.
- T114 [G6] (tasks.md line 254): the mask search's feasibility is the solved predicate
  plus old-task retention.

### 4.2 What exists already

- `RetentionSets.for_problem` freezes validation->select, future->final
  (`instruments/joint_mask_search.py:98-103`); `read_select` (128-129) with the
  snapshot/restore/reset boundary (111-126).
- The Brain-bound select read is BUILT: `adapter.read_retention(problem_id)`
  (growth_loop.py:855-879) reads real old-task actors learning-OFF
  (`_retention_read`, 811-837), R2-latch-closed on restore failure, no lake writes;
  pinned by `tests/test_g9_growth_adapter.py:206-244` (state restored byte-equal, no
  lake bytes, early/repeat final refused).
- `bind_engine` freezes the sets per OLD task at bind (growth_loop.py:776-781).

### 4.3 What is missing

The CONSUMPTION: nothing turns a select read into a `retention_ok` verdict that can
reject anything. `read_retention` returns raw (answer, label) pairs; no caller counts
the correct answers, applies the factual bound, or refuses a mask/batch on it. The
name in readiness is true: the select half of A14 exists as a read, not as a decision.

### 4.4 Smallest real implementation

One method on the adapter (~10 lines), reusing both existing halves (P2: no new read
path, no new writer, no second recording mechanism):

```
def retention_feasible(self, problem_id, *, before, f_bound=0):
    """A14/C11: the old task's select read consumed as a retention_ok verdict."""
    after = sum(answer == label for answer, label in self.read_retention(problem_id))
    return retention_ok(before, after, f_bound)
```

`before` is supplied by the CALLER (the carrier, piece 3, reads it from the old task's
own record) -- the adapter does not invent a durable baseline store in this slice.

### 4.5 Existing tests

None turns green only when this piece exists: the select-read mechanics are already
pinned green (`tests/test_g9_growth_adapter.py:206-244`), and the readiness pin
(`:158-163`) asserts its absence from the ready list. The new red below is the piece's
first green-when-built evidence.

### 4.6 New red (a fake cannot pass)

`tests/test_fcc_e2b_pieces.py::test_an_old_tasks_select_read_decides_retention_feasibility`
-- fails on base with `AttributeError` at `adapter.retention_feasible(...)`, then pins
BOTH polarities over a real old task: `before=observed` is feasible (control: an old
task that retains everything it reads does not reject), `before=observed + 1` with
`f_bound=0` is NOT (a lost old-task read rejects), and `f_bound=1` forgives exactly
it. A constant-True stub fails the rejection; a constant-False stub fails the control;
a stub that never reads cannot match `observed` (computed independently from the raw
`read_retention` pairs). Control: the old actor's state is byte-equal after the
verdicts.

### 4.7 Owner decisions / frozen pre-registrations

None new: A14/C11 are frozen and this consumes them exactly. The `before` provenance
(the old task's recorded correct count at its own solve) is the carrier's duty (5.4),
disclosed as an open seam: until the carrier records it, callers pass the factual
reading they hold.

### 4.8 Round 2 amendment (E2c review fix 4): the select read's FLATTENED return shape

`read_retention`'s no-meter return is a FLAT tuple of `(answer, label)` pairs
(`growth_loop.py`: `tuple(pair for episode in select for pair in episode)`). This is a
deliberate change to an existing method's return shape, named here. The BASE it
replaces: base `read_retention` (`growth_loop.py:855-879`, cited in 4.2) returned
`sets.read_select(**args)` directly -- `RetentionSets._read`'s per-episode grouping
(`joint_mask_search.py:85-137`), a tuple with one entry per frozen select episode, each
entry the per-episode tuple of that episode's `(answer, label)` probe pairs
(`joint_mask_search.py:111-126`, `_read`).

Pieces 1-3 need it flat: 4.4's verdict sketch consumes `sum(answer == label for
answer, label in self.read_retention(...))`; piece 3's per-old-task baseline
(`SolvedMaskProblem._baseline`, 5.4) counts the same flat pairs; and the 4.6 red
computes its `observed` control independently from them. No protected pin nests the
base grouping: the g9 retention pins assert truthiness, immutability and lake-silence
only (`tests/test_g9_growth_adapter.py:206-244`), all of which a flat tuple keeps true.

Pinned by `tests/test_fcc_e2b_pieces.py::test_read_retention_returns_flat_answer_label_pairs`:
each element is a length-2 tuple of strings, and the length equals the frozen
validation schedule's probe turn count, recomputed from the Problem record alone. On
BASE f93f94f9 it reds at the shape itself: an (ii) problem's select episodes carry
exactly one probe turn each, so each base entry is a length-1 tuple CONTAINING a pair
-- the length-2 assert fails there.

## 5. Piece 3 of the build -- "G6 deciding mask/progress carrier"

### 5.1 What it must do (spec and ticket evidence)

- `instruments/joint_mask_search.py:9-18` (the frozen contract): a mask problem
  exposes `n` mask elements and four reads -- `cost` (the masked network's parameter
  count), `evaluate` (refit on teach, the solved predicate and `retention_select` on
  validation; one call = one evaluation, A13), `judge` (the untouched `future` and
  `retention_final`, once, only after freeze, C26), `work_per_tick` -- and "the
  deciding run supplies a problem built from G3's solved ProblemRecord (waits: 2.10)".
- G6 2.5: the solve-trigger subscribes to `GrowthLoop(solved_sink=...)` -- the loop's
  hook is BUILT (`growth_loop.py:478-480`, emit at 576-577; pinned at
  `tests/test_growth_loop.py:164-170`).
- T114 [G6] (tasks.md line 254): "a solve-triggered sleep arm, the solve requesting
  sleep from the one scheduler; the mask ranges over the solved problem's neurons and
  their feed, readout and return synapses, the solved predicate a hard constraint".
- T117 [G9] (tasks.md line 257): "sleep, prune and save (T114)" inside the engine arc.

### 5.2 What exists already

The entire fixture-grade search: the arms at equal budget B, `decide_b` (A3), the
Meter and RetentionSets guards, `mask_digest` (the one function, R2 imports it), the
CoverFixture; the lake writer for G6's kinds (`Ledger.record_event` /
`record_sleep_save`, growth_loop.py:345-356, pinned at
`tests/test_growth_loop.py:782-800`); the adapter's select read (piece 1); the actor's
real masks (`neuron_mask`/`return_mask` through `_g9_apply_source`,
`engine/brain.py:5722-5750`); the return port's G6-facing eligibility
(`grown_code.py:562-573`).

### 5.3 What is missing

The carrier: nothing builds a mask problem from a solved record over the REAL
admitted population; nothing subscribes to `solved_sink`; the search has never run on
real tissue (the module docstring says so: "This module builds NO brain and touches no
lake"). This is the piece the adapter's own docstring names
(growth_loop.py:632-634: "The deciding loop remains closed until the independent G6
mask/progress consumer is built").

### 5.4 Smallest real implementation

`SolvedMaskProblem(adapter, record)` in `instruments/joint_mask_search.py` (the
contract's home; 588 lines today, the class adds ~110 -> ~700, under the 800-line
rule):

- `n = len(adapter.segment)` -- the mask elements are the grown units (T114's range;
  their feed columns, out rows and return rows are masked with them).
- `cost(mask)` = the maskable surface only: per active unit
  `1 + len(w_in) + len(out) + its feed column + its return rows`. The reader/pool are
  the unmasked front-end (disclosed; the fixture contract's "active synapses of the
  masked network" is read as the maskable synapses).
- `evaluate(mask)`: restore the construction snapshot; teach the frozen schedule
  through `owner.learn_part_d_episode` with the unit-derived
  `neuron_mask`/`return_mask`; read validation through `owner.read_part_d_episode` +
  `tp.solved`; retention through `adapter.retention_feasible(old_pid, before=...)` per
  old task (piece 1); return `(solved_and_retention, validation_score)`. ONE call =
  ONE evaluation (A13).
- `judge(mask)`: the untouched `future` read and `retention_final` through the adapter
  (piece 4's durable path); once, on the frozen winner (A14/C26 -- the Meter and
  RetentionSets guards already enforce this; the carrier must route through them).
- `work_per_tick(mask)`: the executed-work counter (A11): the per-tick count of
  unit/synapse operations the masked network actually performs, masked units SKIPPED
  (C25's "skips pruned units reads W_live < W_neutered").
- The record is provenance (which problem/population); the search's feasibility
  re-derives solved itself (T114: "the solved predicate a hard constraint") -- a
  record claiming SOLVED is never trusted unchecked.
- The solve trigger: the carrier is handed to `GrowthLoop(solved_sink=...)` (the
  existing hook); the carrier asks the one scheduler for sleep. THE SCHEDULER (sleep
  timing/pressure, A7) and the CAMPAIGN (arms at budget, `decide_b`, seeds 12111-12118)
  are G6's P4 -- NOT this slice.

### 5.5 Existing tests

None: the breaking tests pin this piece's absence (`:158-165` names it in the required
refusal message). The new red below is its first evidence.

### 5.6 New red (a fake cannot pass)

`tests/test_fcc_e2b_pieces.py::test_a_record_builds_the_real_mask_problem_over_the_admitted_population`
-- fails on base with `ImportError` at the class import (inside the test function, so
the module still collects), then pins the contract over REAL tissue: `n` equals the
admitted segment; `cost` equals an INDEPENDENT count from the actor's public surfaces
(`adapter.segment`, `actor.feed`, `actor.port.rows` -- control: not self-reported) and
`cost(all-off) == 0`; `evaluate` returns the feasibility pair; `work_per_tick` drops
when the last unit is masked (A11/C25: the carrier must actually skip masked work);
and the C26 guard through a real `Meter`: `judge` before freeze raises `SelectionLeak`.

### 5.7 Owner decisions / frozen pre-registrations (a finding, not a failure)

- FROZEN and governing: A3 (`decide_b`), A12 (transactional apply), A13 (budget), A14
  (sets), C26, the confirmatory seeds 12111-12118 (A5). The carrier must not invent
  arms or rules (P2: `run_instance` and the arms are reused as-is).
- OWNER DECISION: when G6's P4 campaign runs. The engine slice ships the carrier and
  the trigger seam; the campaign is G6's, and 2.10's wait (b) also names G5's
  readout/return synapses -- T113 [G5] is OPEN (tasks.md line 253). The return port
  exists (`grown_code.py:236-573`), so the carrier masks what exists; G5's variants
  are not owed here.

## 6. Piece 4 of the build -- "retention final read (G9_RETENTION_FINAL_UNRECORDED) until durable consumption exists"

### 6.1 What it must do (spec evidence)

- G3 amendment A2 (2026-10-15): "a final read with a meter raises
  G9_RETENTION_FINAL_UNRECORDED until durable consumption exists. Selection is not
  untouched final judgement." A5 C11: "the real once-only final reader remain owed
  before a retention verdict".
- G6 A14 (g6-sleep-durable-memory.md:682-683): `retention_final` is "read ONCE, on
  the frozen winner"; A3 step 2 (ii) makes passing it an eligibility condition.
- The debt's own statement, `growth_loop.py:847-850`: "The consumed-once flag lives
  only in this adapter's RetentionSets, which a rebind or restart recreates; no
  durable record of consumption (keyed to the frozen experiment/winner and old task)
  exists in the carrier/journal yet."

### 6.2 What exists already

`RetentionSets.read_final` (joint_mask_search.py:131-137) with the once-only flag and
both `SelectionLeak` guards; the refusal site (growth_loop.py:842-854) with the frozen
Meter check; the refusal pinned across rebind and fresh process
(`tests/test_g9_growth_adapter.py:432-452, 455-497`).

### 6.3 What is missing

The durable consumption record: a lake row keyed to the old task and the frozen
winner that (a) permits exactly one final read, (b) survives rebind and restart so a
second read is refused BY THE RECORD, not by process memory.

### 6.4 Smallest real implementation

Extend `read_retention`'s meter branch (growth_loop.py:842-854):

- On a frozen `Meter`, derive the key `(problem_id, tuple(meter.winner))`; look the
  consumption row up in the lake fold (the owner's `knowledge_path`, reached through
  `_require_engine`'s owner).
- PRESENT -> refuse `G9_RETENTION_FINAL_CONSUMED` (the message keeps the
  `G9_RETENTION_FINAL` prefix so the existing regex pins survive amendment).
- ABSENT -> write the consumption row FIRST (write-ahead, mirroring A12's
  verdict-before-apply: a crash can never yield two judgments; a crash between the
  row and the read spends the judgment without reading it -- disclosed), THEN
  perform `sets.read_final(**args)` with the same snapshot/restore/read_off
  discipline as the select path, and return the pairs.
- Written through `Ledger.record_event` (growth_loop.py:345-352), the public entry
  for another owner's row (it refuses only the ledger's own kinds).
- Keying upgrade: when piece 3's A12 prepared rows exist, the row carries
  `mask_digest(prepared_row)` (joint_mask_search.py:56-71); the minimal slice keys
  on (old task, winner).

### 6.5 Existing tests

`tests/test_g9_growth_adapter.py::test_final_retention_is_refused_across_same_brain_rebind`
(432-452) and `::test_final_retention_is_refused_in_a_fresh_process` (455-497) PASS on
base pinning the debt; at the build they are AMENDED: the first read consumes and
writes the row; every later read -- same adapter, rebound adapter, fresh process --
is refused BY THE DURABLE RECORD. My phase-1 control
(`tests/test_canonical_adapter_ready.py:144-152`) is superseded (its hand-bound fixture
has no lake) and is replaced by the new red.

### 6.6 New red (a fake cannot pass)

`tests/test_fcc_e2b_pieces.py::test_the_final_judgment_consumes_once_and_the_durable_record_refuses_every_later_read`
-- fails on base at the FIRST frozen-meter read (`G9_RETENTION_FINAL_UNRECORDED` --
the piece's own named refusal), then pins: the first read returns the untouched
judgment AND the lake bytes change (the consumption is durable -- a fake that only
flips the in-memory flag cannot pass this); the second read is refused; a REBOUND
adapter with a fresh frozen Meter is refused too (only the durable record can refuse
a fresh adapter's first read); controls: select reads stay available and the
unfrozen Meter still raises `SelectionLeak`.

### 6.7 Owner decisions (a finding, not a failure)

- The row KIND is not among G6's frozen kinds (A8/A12: `sleep_verdict`, `sleep_save`,
  `sleep_bout`, `sleep_mask_prepared`, `sleep_mask_commit`); a NEW kind on the one
  lake (P4b) is an owner decision. Proposal: `retention_final` with
  `{problem_id, winner, consumed: true}`.
- The write-ahead order is the design's recommendation (A14 forbids a crash-window
  double read; write-ahead trades that for a crash-window spent-but-unread judgment).
  A14's runtime is frozen, so this needs G6/owner confirmation, recorded as a dated
  amendment to the G3 A2 text if accepted.

### 6.8 DATED AMENDMENT 2026-11-17 (owner decision D-545; pre-data)

OWNER DECISION D-545 answered 6.7's two open questions with the verbatim "Yes, allow
both". This section is the dated amendment to the G3 A2 text (2026-10-15,
`specs/022-unified-brain-arc/evidence/g3-growth-loop.md` section A2, whose sentence
stood: "`CanonicalGrowthAdapter.read_retention` reads old-task selection sets with
snapshot/restore through `RetentionSets`; a final read with a meter raises
`G9_RETENTION_FINAL_UNRECORDED` until durable consumption exists. Selection is not
untouched final judgement."). Amended to read: a final read with a meter CONSUMES one
durable record before the read. Two clauses, both owner-ruled:

- **The record kind.** A NEW lake record kind `retention_final` with fields
  `{problem_id, winner, consumed}`, written through `Ledger.record_event` on the ONE
  lake (docs/POLICIES.md P4b) at the owner's `knowledge_path`, following the writer
  the G6 `sleep_*` kinds already use (GoalStore `_T_GOAL` pass-through event rows).
  The key is `(problem_id, the frozen winner the Meter carries)` -- never a
  self-minted mask. A PRESENT row refuses the read with `G9_RETENTION_FINAL_CONSUMED`
  (the `G9_RETENTION_FINAL` prefix kept); an ABSENT row permits exactly one read.
- **The write-ahead order.** The consumption row is written durably BEFORE the final
  read, so a crash can spend a judgment unread but never yield two. This is the
  deliberate trade of 6.7, now accepted; "Selection is not untouched final judgement"
  and all other A14/A2 sentences stand unchanged.

The refusal holds across rebind AND restart: a fresh process reads the row out of the
lake fold (pinned by a first-read-in-a-fresh-process refusal naming CONSUMED), not out
of any adapter's memory. Nothing else in A2 is weakened: selection reads stay
non-final, the Meter/leak guards keep freeze-order and once-per-arm semantics, and the
untouched `future`/`retention_final` schedules are read only on the frozen winner.

### 6.9 DATED DISCLOSURE 2026-11-17 (E2e review fix 1): "never yields two" is bounded by the lock's process

The once-only final read is CHECK-THEN-WRITE-THEN-READ, and since E2e all three legs run
inside the owner's R2 lock -- the engine's existing lock that already guards g9 lake
appends (`_g9_apply_source` folds and appends inside it; `_append_learner_event` is its
common writer) -- so two metered reads under one key issued to readers bound to ONE
owner cannot both pass the absent-check and both consume. E2f, both reviewers: the lock
is PER OWNER INSTANCE (Brain sets `self._r2_lock = threading.RLock()`,
engine/brain.py:5756), not per process -- it serializes readers bound to THIS owner;
POLICIES P4 (one brain is not a process-wide singleton) makes the residual TWO WRITERS
OF ONE LAKE: two processes, or two Brains in one process. The two-thread pin covers the
same-owner half; the two-Brains-in-one-process half has no pin. Pinned by
`tests/test_fcc_e2b_pieces.py::test_two_concurrent_metered_reads_under_one_key_consume_exactly_once`
(two readers, one a REBOUND adapter with a fresh Meter so no in-memory RetentionSets
guard can mask the record race; the window is widened by fault injection at `BinLog.append`
-- the real durable append still runs).

The lake's append path carries NO cross-process exclusion. No existing lock covers it,
so the limit is disclosed here rather than claimed:

- `GoalStore` is statedly SINGLE-WRITER (growth/learning_progress.py, class docstring:
  "Exactly ONE GoalStore may write a given lake at a time; concurrent readers are fine")
  -- a caller precondition, not a lock.
- The only exclusion under a lake append is `BinLog.append`'s IN-PROCESS
  `threading.RLock()` (substrate/binlog.py; `home._log`'s per-path cache shares one
  BinLog per process). E2f, both reviewers: that lock serializes a single append, NOT
  a fold-check-append triad, so the shared BinLog does NOT make the R2 lock sufficient
  even in-process -- a second Brain instance in ONE process holds its own `_r2_lock`
  and can interleave its absent-check and write-ahead append between this owner's legs.
  The append itself is ONE fsync'd write, so a second WRITER can never TEAR a frame
  ("a second process cannot interleave between the length and the payload and tear a
  frame"), but two writers each hold their own lock and both can write.

Therefore D-545's write-ahead clause reads: "never yields two" holds for SERIALIZED
calls, for CRASHES (one durable row, written ahead), and for READERS BOUND TO ONE OWNER
(that owner's R2 lock, which covers its threads); NOT for TWO WRITERS OF ONE LAKE --
two processes, or two Brains in one process: both pass the absent-check on their own
fold and both append consumption rows for the same key. GoalStore's SINGLE-WRITER
precondition (growth/learning_progress.py, class docstring: "Exactly ONE GoalStore may
write a given lake at a time; concurrent readers are fine") is the stated guard for
BOTH residual writer cases -- a caller precondition, not a lock. Closing the gap by
construction means owner-scoped single-writer arbitration over the lake append; no such
mechanism exists in the tree today, and inventing one here would be a new mechanism under
a frozen pre-registration -- an owner decision, not a lane edit.

### 6.10 DATED SECTION E2f (2026-11-17; E2g reword, final-round FC2): the G9 isolated-home scope, the STOP, and what the not-landed test does NOT show

THE SCOPE, STATED FIRST (both reviewers, final round FC2, 2026-11-17): the FC BLOCKER
is withdrawn for this branch on this reading. On origin/main f93f94f9 the WHOLE G9
engine path already refuses the daemon's live home at every entry, at three gates,
each read on this tree, cited by symbol and not by line number:

- `Brain._g9_birth_records` calls `require_isolated_home()` before
  `GoalStore(knowledge_path()).events()` -- the engine's g9 lake fold reads only
  behind that gate.
- `Brain._g9_reconcile` calls `require_isolated_home()` (its empty-population early
  return aside) and then builds `Ledger(knowledge_path(), BudgetValues(52, None))` --
  the SAME constructor call the metered read uses for its absent-check, already
  live-home-guarded on main.
- `Brain._g9_apply_source`, inside `self._r2_lock`, calls `require_isolated_home()`
  before any fold or append.

Therefore the metered read's `Ledger(knowledge_path(), ...)` refusal on the live home
is the EXISTING isolated-home scope of the whole G9 path -- growth_loop.py's
"ISOLATION (2.12a)" rule ("the ledger takes an EXPLICIT lake path and refuses the
live home") and its `_refuse_path` -- NOT a restriction E2d or E2e introduced. On the
daemon the metered branch is unreachable before its own Ledger: every bind, admission
and effect reaches the lake through `_g9_apply_source`, and that gate refuses first.
Both reviewers withdrew the FC BLOCKER for this branch on that reading (final round
FC2, 2026-11-17); this section's earlier framing of the live-home refusal as THE
DEFECT of this branch is retracted accordingly.

THE STANDING FACT, REFRAMED (the old "THE DEFECT" paragraph, facts kept): the metered
branch of `CanonicalGrowthAdapter.read_retention` (growth_loop.py, the
`with binding["owner"]._r2_lock:` section) builds `Ledger(knowledge_path(),
BudgetValues(52, None))` for the absent-check and the write-ahead row. `Ledger.__init__`
calls `_refuse_path`, and `_refuse_path` ALWAYS calls `substrate.home.assert_not_live_home`
-- THE shared live-home guard. On the daemon's real home (the live home) that raises
`LiveHomeRefused` BEFORE the absent-check, before the write-ahead row and before the
read -- the same refusal every other G9 lake touch on main raises there. So the
once-only durable final read works in isolated homes, like the rest of the G9 path;
every existing test passes because every existing test uses a throwaway home, like
every existing G9 engine test. This is the scope E2 is offered under, not a defect
of this branch.

SCOPE STATED: E2 (require_ready, retention_final, the once-only read) is offered for
integration under the isolated-home scope G9 has on main. Opening the G9 path to the
daemon's live home is an OPEN OWNER DECISION and its own engine row; it is not part
of E2. The routing material below is therefore NOT a defect of this branch: it is
what a future live-home routing would have to solve, recorded so that decision
inherits the measurements already made.

OWNER DECISION D-558 (2026-11-17, in the orchestrator's chat, verbatim: "Open G9 to live
home"; recorded by the orchestrator, it REPLACES D-556 and the "offered" sentence
above): opening the G9 path (pose appends, reconcile, the retention read) to the
daemon's live home is a NEW engine row with its own design and review. E2 WAITS for
that row: this branch is NOT offered for integration before it.

THE MANDATED ROUTING (owner D-556, "Live-lake writer") AND THE STOP IT CAUSED. The lane
ordered the absent-check and the write-ahead row routed through "the engine's EXISTING
live-lake writer, the one the owner Brain already uses for its g9 lake appends inside
`_r2_lock`", naming `_g9_apply_source` and the `_append_learner_event` family, with one
explicit escape: if that writer cannot carry this row kind, STOP, change no src, and say
exactly why. It cannot; the escape fired, with the measurements that closed it:

- `Brain._append_learner_event(kind, slots)` (engine/brain.py) refuses any kind not in
  `KIND_SPECS` (substrate/learner_events.py has no `retention_final` kind) and requires
  every slot value to be a `str`. The D-545 record-kind clause (6.8) pinned the row as
  `{kind: retention_final, problem_id, winner, consumed: true}` -- winner the frozen
  Meter's tuple, consumed a bool -- following "the writer the G6 `sleep_*` kinds already
  use (GoalStore `_T_GOAL` pass-through event rows)". The episode writer cannot carry
  that row in that shape.
- Any new episode-stream kind is bound into R2 restart: `SpikingInteractionLearner.hydrate`
  (readout/interaction_learning.py) raises `ValueError("R2 unbound effect: ...")` for
  every kind outside teach/turn/sleep/sleep_bout/sleep/posed_problem/percept, so a Brain
  restart in a home that holds such a row would close the R2 latch until a second src
  file grew a new hydrate branch -- a new mechanism, not a reuse of one.
- `home.LEARNER_EVENT_KINDS` (substrate/home.py; this lane may not edit that file)
  classifies every kind outside it as an AUTOBIOGRAPHICAL episode
  (`is_autobiographical_episode`), so a retention row in the episode stream would
  pollute the live daemon's autobiographical replay uncorrectably inside this lane's
  file boundaries.
- The two green pins bind the row to the OTHER stream:
  `tests/test_fcc_e2b_pieces.py::test_two_concurrent_metered_reads_under_one_key_consume_exactly_once`
  reads the consumption row back through `Ledger(...).events()` (a GoalStore `_T_GOAL`
  pass-through fold, winner `(True,)`, exactly one row), and
  `tests/test_canonical_adapter_ready.py::test_a_bound_adapter_refuses_a_final_read_the_durable_record_marks_consumed`
  plants it via `Ledger.record_event`. Both stay green only if the row remains a
  `_T_GOAL` pass-through event row.
- No engine writer exists for that stream. `Brain._g9_birth_records` READS
  `GoalStore(knowledge_path()).events()` behind its own `require_isolated_home()` gate
  -- the model for the absent-check's read SHAPE, under the same isolated-home scope
  -- but nothing in engine/ writes `_T_GOAL` rows; the only sanctioned entry for
  another owner's rows is `Ledger.record_event` ("one writer per lake (P2), no private
  call and no second GoalStore"), and its constructor is exactly the live-home-guarded
  one. Writing `GoalStore(knowledge_path()).append_event(...)` directly from the meter
  branch would mint the second goal-stream writer that P2 and the entry's own
  docstring forbid.

DISPOSITION: no src change, no red test landed. A test that reds on 25de1934 under a
declared-live home cannot go green until the owner routes a sanctioned writer, and
landing a permanently red test would break the battery. What the not-landed test does
NOT show: it declares a TEMP home live through the guard's own input
(`home._default_live_home` monkeypatched to the throwaway home, and the
pytest/`SNDL_LIVE_HOME_GUARD` tripwire disarmed for the metered call so `home()` behaves
as the unarmed daemon does); it NEVER touches or runs on the real `~/.snn_data_lake`, and
the in-test precondition -- `assert_not_live_home(<the temp home>)` raising
`LiveHomeRefused` -- keeps it from passing vacuously; and it does NOT show the metered
read is reachable on the daemon today -- `_g9_apply_source` refuses the live home before
the meter branch's own Ledger can. The routing itself is an owner decision between (a) a
sanctioned live-home entry for `_T_GOAL` owner rows (the GoalStore single-writer
precondition then held by the owner behind the lock), or (b) the episode-kind retrofit
(learner_events.py + interaction_learning.py + a home.py classification this lane could
not edit), with the two green pins amended to match. No choice was made here; until one
is, E2 stands offered under the isolated-home scope above. (SUPERSEDED IN PART by 6.11 below:
the owner's D-558 row landed on the G9LIVE branch; the isolated-home scope above is the
history of this section, not the state after that row.)

### 6.11 DATED SECTION G9LIVE (2026-11-20): G9 is open to the daemon's live home, narrowly (owner D-558, D-578, D-581, D-572)

The design of the row is `DESIGN-G9-LIVE-HOME.md` (round 7, two reviewers); the build
landed as plan steps 0 to 8 on this branch. What changed, and what it does NOT do:

DECIDED (owner): the narrow owner-lent, path-free handle (Q1, D-571, rule D-574, result
D-578), with no "problem" and no "unit" door (D-581). Q2 disclose AND commission the
arbitration row; Q3 disclose only; Q4 the existing boot refusal surface governs; Q5 accept
the once-per-process first fold (D-572).

WHAT LANDED: `GoalStore(path, owner=True)` (a cursor-folded owner store; `catch_up()`);
`Brain._g9_store`, built in `_r2_boot` before the scan and the staged replay; the three Brain
guards deleted (`_g9_birth_records`, `_g9_reconcile`, `_g9_apply_source`: the first two read the
owner store through `Ledger._over_owner_store`); `GoalHandle` (`growth/goal_handle.py`, two
doors, six kinds `HANDLE_KINDS`, three public names) lent by `Brain.lend_goal_handle`; the meter
branch of `CanonicalGrowthAdapter.read_retention` asks the owner for the handle. The two E2b pins
(6.5 and 6.10 above) pass UNEDITED. `Ledger(path)` keeps refusing a live path always
(`_refuse_path`); no bypass flag or environment switch was added.

FACTS THE READER MUST HAVE (each verified in the code at the step that landed it):

- The handle's ONLY caller is the meter branch (`getattr(owner, "lend_goal_handle", None)`),
  reached only by a metered final read, not by the default tick. `record_sleep_save` on the
  handle has NO caller: P3 EXEMPT (owner: the G9LIVE row; dated 2026-11-20), pending the G6
  sleep-save carrier reroute onto the handle (`GrowthLoop._attempt`, `sleep_mask_apply.py`).
  The no-handle branch (an owner without the attribute, or with it None) is read-only and
  refuses the append with `LedgerError("G9_NO_GOAL_HANDLE ...")`.
- A foreign writer's in-flight frame makes the owner store refuse an append with
  `RuntimeError("G9_OWNER_STORE_TORN ...")`, not a `LedgerError`. The meter branch lets it
  propagate: for THIS task the write-ahead was refused, so nothing was appended and no read ran.
  That is NOT a promise that a caller can retry. DISCLOSED COST: the one metered caller,
  `SolvedMaskProblem.judge` (instruments/joint_mask_search.py), sets `_judged = True` BEFORE its
  old-task loop, so a torn refusal inside the loop SPENDS THE JUDGMENT: a retry raises
  `SelectionLeak` ("judge read twice"), and with two old tasks an earlier task's
  `retention_final` row is already consumed. Fail-closed (never two reads), no retry loop was
  added, and the CROSS-PROCESS ARBITRATION ROW is the fix. A permanently torn tail blocks the
  owner's goal appends until a restart (the boot construction repairs it): fail-closed, disclosed.
- The cached handle does NOT re-check a closed R2 fault; the meter branch re-checks through
  `_require_engine`, and any later caller must do the same. Every multi-step Ledger operation
  must stay under the Brain's `_r2_lock`.
- The kind locks now SNAPSHOT a copy first and judge the row AS THE FOLD WILL SEE IT (one
  encode and decode, `fold_view` in learning_progress.py), in `Ledger.record_event`,
  `Ledger.record_sleep_save`, `GoalStore.append_event` and the handle's `record_event`, for EVERY
  caller, not just the handle: a payload that is a list of pairs, a mapping whose keys change
  under the check, a dict subclass whose `get()` lies, a str-subclass key that never equals
  "kind" (a duplicate "kind" key on the wire), or a kind VALUE whose text is a goal kind can no
  longer carry a "kind" past a refusal. What is refused, exactly: a row whose TOP-LEVEL keys
  collide when encoded is refused BY NAME (`ValueError`, "collide"); a non-str top-level key
  (int, None, bool) raises a `TypeError` from the encoder's key sort before anything is written
  (refused, nothing written, but NOT the named error). `Ledger.record_sleep_save` also refuses a
  payload with a "kind" key.
- BEHAVIOUR CHANGE for every caller: a default-mode `GoalStore` now folds the DECODED row, so its
  in-memory `events()` show lists for tuples and `str` for int nested keys, matching the disk, and
  nested str-subclass or int keys are rewritten on decode (what is checked is what is written;
  this is not a kind bypass).
- ARMED (pytest, `SNDL_LIVE_HOME_GUARD`), a bind on a live home does not refuse before the
  append: the first refusal is `home()` inside `save_episode`, after `_r2_seq += 1`; the
  handler latches R2 at phase `g9_append`, restores the actors, and re-raises. A later pose
  then refuses at `_need` ("common all-learning latch is closed") with `_r2_seq` unchanged.
- EVERY persist Brain folds the goal stream at boot (`G9_OWNER_STORE_BOOT` names a failed
  first fold). The cost is three passes over the file (the torn-tail repair scan, a count pass,
  the `catch_up` walk) and, since the dedup=False no-materialise change, no list of the lake in
  memory. The count pass could also go (a follow-up, not taken).
- BORN-ORIGIN populations WITH units stay unreachable on the live home until GAP4's T2 (the
  default-growth ledger step) writes their birth rows; only an empty born population binds
  today. `_g9_birth_records` and `_g9_reconcile` read an empty population there: opened ahead
  of their writer. Who holds the full writer set (a widened handle or a Brain-built grower on
  the private `Ledger` view) is DEFERRED to the T2 design, with the criterion "a default-growth
  batch the reconciler accepts", after the arbitration row.
- `owner=True` is a PUBLIC keyword on `GoalStore`; it stops accidental misuse of
  `Ledger._over_owner_store`, not a hostile caller, and it does not prove which home the store
  points at.

TWO WRITERS (disclosures, not closed): two unarmed processes on one lake can each append a
`retention_final` row for one key, spending the one-shot final read twice, silently: a
DUPLICATE `retention_final` ACROSS TWO PROCESSES IS STILL UNCLOSED and is the arbitration row's
job. `catch_up()` before every door narrows the window, it does not close it. Seq, batch-id and
unit-id collisions are unreachable through this handle (no "problem" or "unit" door); they
belong to T2. A second process constructing a `BinLog` can truncate another process's in-flight
frame (a hazard that already exists for the episode, fact and state streams); the owner store's
`catch_up` and re-fold add no constructor. Two Brain instances in one process each build their
own owner store: `_r2_lock` is per instance and `GoalStore`'s single-writer precondition is
unenforced there.

FILE LOCATIONS: DESIGN-E2.md, DESIGN-E2b.md and LANE-REPORT-E2.md now live in
specs/022-unified-brain-arc/evidence/, and the old root LANE-REPORT.md is there as
LANE-REPORT-E2b.md; the docstrings of tests/test_canonical_adapter_ready.py and
tests/test_fcc_e2b_pieces.py still say "(worktree root)" and were left unedited on purpose (those
two E2b pin files stay byte-identical).

BEFORE LANDING (OWED, not done): (1) steps 6 and 8 land TOGETHER (P3: the handle's only caller
arrives with step 8; run the dormancy and method-dormancy gates on the composed head); (2)
RUNTIME EVIDENCE on the real home is NOT YET MEASURED: restart the daemon on this head once, with
the owner's consent (D-558), and record the boot time and RSS of the three-pass fold on the real
3.46 GB lake, and confirm R2 opens with `_g9_store` built; every red here ran on a temp home
declared live, never the real one; (3) the cross-process arbitration row was commissioned and is now BUILT
on a branch, NOT landed (see BUILT below), and GAP4's T2 must NOT start before it lands.

COMMISSIONED (D-572): the CROSS-PROCESS OWNER-LOCK ARBITRATION ROW (an O_EXCL owner lock under
`home()`, PID-recorded) is a NEW mechanism with its own red and crash/leak analysis. It is
commissioned here, to land before the default-growth step (T2). It is not designed here.

BUILT 2026-11-23 (the row commissioned above), on branch claude/arb-owner-lock-1123: commits
66a32f9d (reds), 38be2cd9 (verbatim move), 248c13a2 (mechanism), 9cde5498 (review fold: unlock the
locked byte; truthful refusal reasons; failing release printed on stderr, guarded; latched Brain does
not acquire). NOT landed on int3 (it waits for the owner's word); T2 still must not start before it
lands. Exact-head logs of 9cde5498: arb-9cde5498-inproc.log, arb-9cde5498-children.log,
gate-9cde5498-arb.log; red-first: arb-c5b-red-on-534c56c1.log. The dead-stderr test's red (the tree
without the try) was established by reading, not run.
- What exists: `substrate/binlog.py` `lock_one` (moved verbatim from `learn_daemon`),
  `acquire_owner` and `release_owner`; `Brain.lend_goal_handle` takes the lock on
  `<lake>.owner.lock`; `Brain.close` releases it in a `finally` under `_r2_lock`; the
  `GoalHandle` write doors refuse with "G9_OWNER_LOCK_HELD: <reason>"; a loser keeps `events()`.
- DISCLOSED DEPARTURE from the commissioned wording: an OS byte lock (`msvcrt.locking` /
  `fcntl.flock`) that the kernel frees on exit or crash, NOT an O_EXCL file, and NO PID record
  (so no stale-file reaping and no holder attribution; a forked child fails open). The owner's
  confirmation of this departure is asked at landing.
- Tests, in `tests/test_g9live_owner_lock.py`: two real processes race the final read (exactly
  one `retention_final` row, the loser refused by name); the ablation control with the OS lock
  neutered shows 2 rows; release on close and on kill; the same loser Brain acquires after the
  holder closes; a per-Brain flag (a sibling Brain's acquisition does not un-refuse a loser);
  close waits for an in-flight door (its named mutant was run and goes red).
- RESIDUAL: closed against a second handle writer's APPEND; NOT closed against a second process's
  BinLog construction or stale-cache rebuild, which can truncate the holder's frame. Also not
  closed: goal writers that never lend, a non-empty lock file (the writer slot is lost until it
  is emptied), and network shares.
- E2 RESIDUAL GUARD (branch claude/arb-e2-residual-1123): the residual above is CLOSED against a
  foreign BinLog construction's truncation while a Brain holds the slot: BinLog._repair_torn_tail
  decides to truncate only on a scan taken under the sidecar lock, otherwise it defers (reads serve
  the valid prefix; the next write re-checks and raises BinLogRepairDeferred while the tail is torn
  and the slot held, OR while the sidecar cannot be opened at all: that refusal is permanent until
  the sidecar is fixed, in every process, and the holder cannot acquire either). Scope: while ANY Brain holds the slot, EVERY append to that lake is protected
  from a foreign construction, the holder process's episode, fact and state appends included (the
  guard keys on the lock, not on the record kind); when no Brain holds it nothing is protected, as
  before. NOT closed: writers that never take the slot (the daemon, KnowledgeLog callers,
  lake_migrate) racing a construction when no Brain holds it; a rewrite by a non-holder; the
  exists-check race at the first acquisition on a lake; two BinLog instances for one path inside
  ONE process (N4: home._log caches per (path, dedup) and GoalStore uses dedup=False, so the holder
  process routinely holds two instances of the live lake and a stale-rebuild construction on a
  request thread can still cut the tick thread's append there, as today; HYPOTHESIS on frequency);
  a constructor reaching the lake FILE through a different spelling of its file name (N5: an 8.3
  short name or a hardlink sees no sidecar and truncates unguarded; a junction or subst of the
  parent directory resolves to the same sidecar and is covered; HYPOTHESIS: no such caller found,
  not searched). Rewrite: a deferred instance's rewrite heals first, which NARROWS only; a lost
  update by any rewrite stays out of scope (item 3 above). Widened orphan window (HYPOTHESIS on
  frequency): a non-slot writer (the daemon) that crashes mid-append while a Brain elsewhere holds
  the slot now leaves the restarted daemon DEFERRED instead of repairing at once; the holder's
  GoalStore keeps its one BinLog and its next goal appends land BEHIND the torn frame (orphaned
  until that process rebuilds an instance through home._log). COST of the repair bound, stated:
  waiting is capped by a 1 s wall-clock budget under home._LOG_LOCK (every _log() caller in the
  constructing process stalls), but each construction also pays the step-1 scan, at most one
  verify scan and one under-lock scan, each proportional to the lake size (HYPOTHESIS: a few
  seconds on the multi-GB operator lake; not measured). Follow-up row, NOT folded here (N6): the
  Brain tick's episode write swallows any exception (except Exception: pass) without counting, so
  this row makes a silent, uncounted episode refusal reachable (P3 shape 6); a row must count it
  (_episode_writes_skipped or a sibling).
  Owner option, not built: the daemon takes the slot at boot to cover its own appends. This is NOT
  closed for handle writers in general.
- A Brain that acquires the writer lock and THEN latches (R2 fault) keeps the writer slot until
  close; read_retention's engine check refuses it first, so no live write follows. A latched Brain
  never ACQUIRES (commit 9cde5498).

## 7. The readiness amendment and the test amendments (file by file)

Landing order: capabilities first (pieces 2, 1, 3, 4 with their reds), the readiness
flip LAST, in one commit, so no intermediate state lies.

1. `src/snn_data_lake/growth/growth_loop.py` -- add `grown_source` (3.4) and
   `retention_feasible` (4.4); extend `read_retention`'s meter branch (6.4); the bound
   branch of `readiness()` (937-942) returns `()` -- the four names now false -- with
   the beta rule (930, 943-944) and the `_require_engine` drift/latch refusals
   (797-809) unchanged; `require_ready` (947-949) raises only when something is
   missing. The unbound `_MISSING` list (636-641) and its pins are untouched.
2. `src/snn_data_lake/instruments/joint_mask_search.py` -- add `SolvedMaskProblem`
   (5.4) beside the frozen contract it implements.
3. `tests/test_g9_growth_adapter.py` -- amend `:158-165` and the restart child
   `:122-124` to `readiness() == ()` and `require_ready() is None`; amend `:432-452`
   and `:455-497` per 6.5; amend the retention-consumer test's metered tail
   (`:233-243`) per 6.5 as well -- the old pin expected the piece-4
   `G9_RETENTION_FINAL_UNRECORDED` unconditional unreadiness, which the durable
   consumption path replaces by design (consume once, then refuse by the record).
   Every other pin in the file (durable birth, drift, latch, reconciler, width, home
   isolation) is unchanged and must stay green.
4. `tests/test_canonical_adapter_ready.py` and `tests/test_fcc_e2_require_ready.py`
   (phase 1) -- the gate reds turn green; the final-read control
   (`test_canonical_adapter_ready.py:144-152`) is replaced by the new red 4.
5. `tests/test_fcc_e2b_pieces.py` -- the four reds turn green, each only when its
   capability truly exists.

## 8. What this design does NOT show

- Nothing here has run: this lane cannot execute tests; every "fails on base" claim
  is a reading of the code, and the build commit re-verifies.
- The carrier's evaluate/judge do real teaching per call; the campaign's runtime and
  budget are G6's P4 concern, not specified here.
- G5 (T113) is OPEN: the carrier masks the return port that exists; G5's readout
  variants are not owed and not claimed.
- T117a (the reservoir join, tasks.md line 258) and T111a (the one-grower merge, line
  251) touch the same seam and are NOT discharged by this design.
- The gap-analysis document referenced by the lane title was not located in the tree
  (see LANE-REPORT-E2b.md); the four names' authoritative contract is `readiness()` itself
  and the two breaking tests, which is what this design builds against.
