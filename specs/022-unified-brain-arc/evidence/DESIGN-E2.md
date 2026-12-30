# DESIGN-E2 -- `require_ready` is a gate, not a wall (gap-analysis 2.3 item 2)

> **Gate 10 label (2026-12-06, A+B ruling):** certificate on the chat learner (not the taught learner); gate 10. Corrected the same day (A's condition, checked from code): `CanonicalGrowthAdapter.attempt` (growth/growth_loop.py:1201-1238) never teaches `self.learner`; it goes through `_require_engine` (:880-890, which requires `owner.brain._ixn is self.learner`) and teaches the actor's Part D learner via `learn_part_d_episode` (:1219), while `diagnose` (:1071-1077) reads `self.learner`. The cited `diagnose() == "CAPACITY"` on ii.xor is a certificate on an untaught `tp.canonical_incumbent(9900)`, the chat learner's class, not on any learner `attempt` teaches. (The first label said "certificate on the fixture's own taught learner, not for_brain; gate 10 does not apply": wrong.) Finding: `specs/022-unified-brain-arc/evidence/gate10-certificate-chat-learner-POINTER-1206.md`.

Phase 1 only: this document plus `tests/test_fcc_e2_require_ready.py` (and the rewritten
`tests/test_canonical_adapter_ready.py`). Nothing under `src/` or `tools/` is touched this
round; the `src` change proposed here is the phase-2 change (it exists as
`e2-round1-src.patch` in the worktree root, saved from round 1 and reverted).

All `file:line` references are to the worktree at origin/main f93f94f9 unless a patch hunk
is quoted. Line numbers inside `growth_loop.py` are stable across this round because no
`src/` file changes.

---

## 1. The defect, with evidence

`CanonicalGrowthAdapter.require_ready`
(`src/snn_data_lake/growth/growth_loop.py:947-949`) computes `missing` through
`readiness()` and then raises unconditionally:

```python
def require_ready(self, *, ledger=None, sequence=False):
    missing = CanonicalGrowthAdapter.readiness(self, ledger=ledger, sequence=sequence)
    raise LedgerError("G9_A_UNREADY: " + ", ".join(missing))
```

Worse, `readiness()` (`growth_loop.py:921-945`) never reports a bound adapter as ready:
for an adapter WITHOUT the engine binding it returns the class constant `_MISSING`
(`growth_loop.py:636-641`), and for an adapter WITH the binding it returns a SECOND,
hardcoded four-name list (`growth_loop.py:937-942`) -- the audit's "missing pieces":

```python
missing = (
    "retention_select",
    "actual grown-source/admission binding",
    "G6 deciding mask/progress carrier",
    "retention final read (G9_RETENTION_FINAL_UNRECORDED) until durable consumption exists",
)
```

So no adapter state can ever pass the gate.

### Callers (the blast radius of the wall)

Verified by reading `growth_loop.py` end to end across the `Ledger`, `GrowthLoop` and
`CanonicalGrowthAdapter` classes (growth_loop.py:40-1045; the module tail is `main()`'s
scripted self-check, which constructs no canonical adapter):

1. `GrowthLoop.__init__` (`growth_loop.py:465-466`) -- the grow-attempt loop's constructor
   gate: an `isinstance(learner, CanonicalGrowthAdapter)` check followed by the
   class-qualified `CanonicalGrowthAdapter.require_ready(learner)` call (the class
   qualification is load-bearing: `test_canonical_adapter_loop_refuses_before_effects`
   in `tests/test_growth_loop.py:1128-1163` pins that a subclass override cannot license
   the loop). This is why `grow -> stop -> attempt -> solved-or-UNSOLVED` (`GrowthLoop.run`,
   `growth_loop.py:580-622`) has never run end to end with the canonical adapter: the loop
   object can never be constructed.
2. `CanonicalGrowthAdapter._require_engine` (`growth_loop.py:797-799`) -- the front door of
   every posed operation (`segment` 951, `admit` 960, `attempt` 1010, `read_retention` 841,
   `_retention_read` 817): an unbound adapter delegates its refusal to `require_ready`.
   With the patch below this path still raises for an unbound adapter (`missing` is
   non-empty), so no posed operation gains a new route around the binding.

`engine/brain.py`'s module-scope imports (`brain.py:45-86`) do not import
`growth_loop`; the adapter's own factory `CanonicalGrowthAdapter.for_brain`
(`growth_loop.py:690-695`) immediately calls `bind_engine`, so any caller that constructs
the adapter through the factory receives a bound adapter whose gate then revalidates the
binding via `_require_engine` on every posed operation. Caveat, stated honestly: this
round had no Grep/Glob tool, so the caller inventory was verified inside `growth_loop.py`
and `brain.py`'s import block only, not by a full-tree scan (see REPORT.md).

---

## 2. The four "missing" pieces, one by one

The audit read the missing pieces from the hardcoded bound-branch list
(`growth_loop.py:937-942`). For each: the existing code that provides it, or why none does.

### 2.1 `retention_select` -- EXISTS, bound by `bind_engine`, read by `read_retention`

- `RetentionSets` (`src/snn_data_lake/instruments/joint_mask_search.py:85-137`) is A14's
  frozen pair of schedules; `for_problem` freezes the validation/future episodes BEFORE any
  search (`joint_mask_search.py:98-103`); `read_select` (`joint_mask_search.py:128-129`)
  performs the select read under a caller-supplied snapshot/restore/read-off triple.
- `bind_engine` freezes each OLD task's `RetentionSets` into the binding at bind time
  (`growth_loop.py:776-781`).
- `CanonicalGrowthAdapter.read_retention` (`growth_loop.py:839-879`) is the consumer: with
  no `meter` it re-enters the owner's `_r2_lock`, revalidates the binding, and runs
  `sets.read_select(...)` (`growth_loop.py:874-879`) with the actor's real snapshot/rollback
  and the adapter's learning-OFF read (`_retention_read`, `growth_loop.py:811-837`, which
  routes turns through the actor's actual `_effect` with full masks).

Verdict: the piece the hardcoded list names "retention_select" is built and is live the
moment the engine binding exists. Reporting it missing on a BOUND adapter is a stale
snapshot, not a fact about the adapter.

### 2.2 `actual grown-source/admission binding` -- EXISTS: `admit` (durable births, ticket, installation)

- `CanonicalGrowthAdapter.admit` (`growth_loop.py:956-1004`): requires every unit of the
  complete segment to have a durable birth row (`G9_DURABLE_BIRTH_REQUIRED`,
  `growth_loop.py:973-977`), requires the source-owned projection column per new unit
  (`G9_PROJECTION_REQUIRED`, `growth_loop.py:986-987`), and installs through the owner's
  `_g9_apply_source` with the ticket (`growth_loop.py:994-1004`).
- The loop side already drives it: `GrowthLoop._grow` (`growth_loop.py:496-558`) creates the
  labels and ticket through `make_admission`'s closure (`growth_loop.py:425-441`,
  G7's `place_labeled` + `require_admissible`), writes the birth rows write-ahead
  (`growth_loop.py:529`), and calls `learner.admit(units, labels, ticket)`
  (`growth_loop.py:539`), then verifies the ticket was consumed (`growth_loop.py:542-547`)
  and the segment is the incumbent plus exactly the admitted units
  (`growth_loop.py:548-557`).
- `segment` is a property over the bound actor (`growth_loop.py:951-954`), and `attempt`
  (`growth_loop.py:1006-1044`) resumes the durable teaching cursor and judges through the
  real validation read and `tp.solved` (`taught_problems.py:186-194`).

Verdict: built. The "grown-source" itself is a `GrowthLoop` constructor parameter
(`growth_loop.py:470`), supplied per loop by the caller, so it is present by construction
whenever the loop exists; the adapter-side binding the list names is `admit`, which exists.

### 2.3 `G6 deciding mask/progress carrier` -- DOES NOT EXIST, and is not a piece of the loop this gate guards

- No G6 deciding consumer of a grown population exists in the tree.
  `joint_mask_search.py`'s own contract says so: "This module builds NO brain and touches
  no lake; the deciding run supplies a problem built from G3's solved `ProblemRecord`
  (waits: 2.10)" (`joint_mask_search.py:16-18`). The deciding slice consumes a SOLVED
  record -- i.e. it runs AFTER the grow-attempt loop this gate guards has produced one.
- The loop's only G6 touchpoint is `solved_sink` (`growth_loop.py:478-480`, "called once
  per OPEN -> SOLVED transition (G6's scheduler gate)"), an optional caller-supplied
  callback that defaults to `None`. `GrowthLoop.run` (`growth_loop.py:580-622`) performs
  no mask search, no retention final read, and no progress-carrier write.
- Therefore no call site in the guarded loop can reach a G6 consumer: the debt is guarded
  by absence. Keeping it in the LOOP-readiness list blocks a loop that does not consume it.

Verdict: genuinely unbuilt (honest), but it is deciding-slice engine build debt ("waits:
2.10"), not grow-attempt-loop readiness debt. The phase-2 change keeps it refused by
absence and does not claim it exists; the class docstring keeps the disclosure (patch hunk
1 of `e2-round1-src.patch`).

### 2.4 `retention final read` -- deliberately refused AT ITS OWN SITE, not loop-readiness debt

- `read_retention` refuses the one-shot final read on the Brain-bound adapter:
  a `meter` that is not a frozen `Meter` raises `SelectionLeak`
  (`growth_loop.py:843-846`; `Meter`/`freeze` at `joint_mask_search.py:140-175`), and a
  correctly frozen `Meter` STILL raises `G9_RETENTION_FINAL_UNRECORDED`
  (`growth_loop.py:847-854`) because no durable consumption record (keyed to the frozen
  experiment/winner and old task) exists in the carrier/journal yet.
- `RetentionSets.read_final` (`joint_mask_search.py:131-137`) additionally refuses a second
  read. The grow-attempt loop never performs a retention final read.

Verdict: this piece is a judging-slice debt that is already enforced exactly where it can
be reached. Moving its enforcement into the loop's constructor gate would add nothing
(no loop code path reads a final) and would keep the whole loop dead.

### 2.5 The source-owned beta (unchanged, and it stays a piece)

`readiness` already treats the beta as its own additive piece
(`growth_loop.py:930-931, 943-944`): `SEQUENCE`, or an actual positive-spend baseline in
the ledger, requires the source-owned beta, and `BETA` is `None` until the dated pre-data
amendment (`taught_problems.py:52`). The phase-2 change touches nothing here; the control
tests pin that this piece still refuses and is still NAMED.

---

## 3. The smallest change (phase-2 proposal = `e2-round1-src.patch`)

Three hunks in `src/snn_data_lake/growth/growth_loop.py`, nothing else:

1. **`readiness`** (`growth_loop.py:921-945`): report what THIS adapter lacks. Unbound ->
   `_MISSING` (all four bindings, as today). Bound -> `()` AFTER `_require_engine()`
   revalidates the binding (owner identity + open latch `growth_loop.py:802-803`, config
   sha256 `growth_loop.py:804-805`, actor factory equality `growth_loop.py:806-808`), so a
   drifted or latched binding is refused BEFORE readiness can report ready. The beta piece
   stays additive in both branches.
2. **`require_ready`** (`growth_loop.py:947-949`): raise `G9_A_UNREADY` naming the missing
   pieces ONLY when `missing` is non-empty; return `None` otherwise. The name and the
   caller at `growth_loop.py:466` make it a gate; the patch makes it one.
3. **`evidence`** (`growth_loop.py:918`): report `list(self.readiness())` instead of the
   class-wide `_MISSING`, so a terminal row records the ACTUAL adapter's readiness, not a
   class constant. (Requires `diagnose()` first, as the loop already does at
   `growth_loop.py:617-618`.)

Why this is the SMALLEST change that satisfies "passes ONLY when every piece is truly
bound":

- The engine binding is atomic and one-shot (`bind_engine`, `growth_loop.py:712` "engine
  adapter binds once"), so piece-level granularity exists exactly where the engine puts
  it: (i) the whole binding (unbound -> all four names in the raise), (ii) the binding's
  INTEGRITY (drift/latch -> refused by `_require_engine` inside `readiness`, so the gate
  cannot pass on a broken binding), (iii) the beta baseline (its own additive piece,
  named in the raise). There is no state in which "one piece" of the binding is absent
  while the rest is present, so no finer check is possible without inventing one.
- The two deciding-slice pieces (2.3, 2.4) are not effects of the guarded loop; they stay
  refused at their own sites, and the control tests pin those refusals so the phase-2
  change cannot silently drop them.

Why not the alternatives:

- **Build the G6 carrier and the durable consumption record first, so the hardcoded list
  could truthfully empty.** Rejected for the smallest change: that is new deciding-slice
  engine build (explicitly "waits: 2.10", `joint_mask_search.py:17-18`), it is not needed
  by any line of `GrowthLoop.run`, and it would couple the loop's START to a slice that
  runs only after a solve. It remains open engine debt (section 2.3/2.4) and is named as
  such in the class docstring.
- **Keep the unconditional raise, fix only the list.** Rejected: a gate that always raises
  is a wall, and the audit's finding is precisely that the loop never ran. The loop's own
  invariants (write-ahead births, ticket consumption, segment verification,
  `growth_loop.py:496-557`) are untestable end to end while the wall stands.

Policy fit: P2 (`docs/POLICIES.md:211-234`) and P0's guard ("a self-written module that
duplicates a mechanism is bloat (P2), not capability", `docs/POLICIES.md:121`) -- the
patch builds NO new mechanism; it stops the gate from misreporting built mechanisms
(`read_retention`, `admit`) as missing. Reuse before building is exactly what sections
2.1-2.2 establish.

---

## 4. What the tests pin (and what they do NOT show)

`tests/test_fcc_e2_require_ready.py` (the brief's (a) and (b)) and the rewritten
`tests/test_canonical_adapter_ready.py` (the fuller contract) install the engine binding BY
HAND, mirroring `bind_engine`'s own shape (`growth_loop.py:757-795`): the real canonical
learner (`taught_problems.canonical_incumbent`, `taught_problems.py:386-398`), the problem's
REAL registered construction epoch (`problem.teach_epochs(seed, 1)`, the same stream the
adapter froze at `__init__`, `growth_loop.py:672-676`), the same canonical-JSON config and
sha256, and the owner/actor carrier `_require_engine` revalidates
(`growth_loop.py:800-808`). A hand-installed binding cannot smuggle a drifted or latched
state past the gate: `readiness` calls `_require_engine` first, and two controls prove the
drift and latch refusals fire.

What the RED (fails on base) shows: a fully bound adapter passes `require_ready` and
`readiness() == ()`; on base it fails because the raise is unconditional and the list is
hardcoded -- the audited defect, not a fixture artifact.

What the CONTROLS (pass on base, must keep passing) show: the gate still refuses an
unbound adapter naming `retention_select` and the admission binding; exactly one piece
unbound (the source-owned beta, `sequence=True`) still raises naming that piece; a drifted
actor factory and a closed latch are refused BEFORE readiness is reported; the one-shot
retention final read stays refused at its own call site; and `GrowthLoop` still refuses an
unready adapter at construction.

What this does NOT show (honest limits):

- `bind_engine` itself producing this binding on a real `Brain` (it needs a live owner,
  minutes of construction; that is the engine integration slice, and the fixture's shape
  is derived from `bind_engine`'s own code, not asserted equal to its output).
- The loop then running end to end on a live Brain (grow -> stop -> attempt -> SOLVED or
  UNSOLVED with real teaching); passing the gate proves the gate, not the campaign.
- That the G6 deciding carrier or the durable retention-consumption record exist. They do
  not; passing the gate makes no claim about them, and their own refusals stay pinned.
