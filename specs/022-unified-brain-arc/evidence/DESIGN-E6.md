# DESIGN-E6 — save-on-solve and sleep-on-solve (gap-analysis 2.3 item 6; lane fcc-e6, PHASE 1)

> **Gate 10 label (2026-12-06, A+B ruling):** pointer only; no certificate reading is recorded here. Finding: `specs/022-unified-brain-arc/evidence/gate10-certificate-chat-learner-POINTER-1206.md`.

Base: `origin/main` `f93f94f9`. Phase 1 is this design plus a red test and its control; **no file
under `src/` is edited this round.** Every claim below carries file:line evidence from this tree.
Method note, stated honestly: Grep/Glob were not available in this session (Read/Edit only), so
"solved / UNSOLVED / posed / save_on_solve" coverage comes from directly reading the growth path,
the store beneath it, and their tests — the files read are named in REPORT.md.

## 0. The gap, in one line

`Ledger.record_sleep_save` exists (`src/snn_data_lake/growth/growth_loop.py:354-356`, docstring:
"G6's API: one 'sleep_save' row on this class (the fold passes it through untouched)") but
**nothing in production ever calls it**: the only caller in the tree is the direct-API test
`tests/test_growth_loop.py:763-769`. The loop that marks a problem SOLVED
(`GrowthLoop._attempt` -> `Ledger.record_attempt`, `growth_loop.py:572-578`) writes the attempt row,
notifies an optional `solved_sink` (default `None`, `growth_loop.py:460`, assigned with the comment
"called once per OPEN -> SOLVED transition (G6's scheduler gate)" at `:478-480`) — and stops. P4d
says the opposite: "After a solve, sleep prunes and saves the new neurons and the problem's data;
the solve requests sleep from the daemon's one scheduler (P2)" (`docs/POLICIES.md` P4d, lines
580-582). Both halves are unwired: the durable save row, and the sleep request. This design wires
the first and fixes the order for the second.

## 1. Every place a problem is marked solved (or UNSOLVED)

- `GrowthLoop._attempt` (`growth_loop.py:572-578`) — the ONLY production writer of a solve:
  `self.ledger.record_attempt(self.problem_id, solved, self.epochs)` at `:575`.
- `Ledger.record_attempt` (`growth_loop.py:242-243`) — appends the `"attempt"` row.
- The fold (`growth_loop.py:187-190`) — `op == "attempt"` with `row["solved"]` sets
  `rec.state, rec.open = "SOLVED", False`. This is the single place SOLVED is derived.
- `GrowthStop.observe_problem(solved=...)` (`growth_loop.py:486-494`) — READS the solved state to
  gate growth (`_may_grow`); it never marks anything.
- `CanonicalGrowthAdapter.attempt` (`growth_loop.py:1032-1044`) — returns `tp.solved(...)`, the
  P4d solved predicate on held-out data; its return value is the `solved` that flows into
  `_attempt`. It marks nothing itself.
- UNSOLVED: `GrowthLoop._paused` (`growth_loop.py:624-626`) writes a `"state"` row `UNSOLVED`; the
  fold's `"state"` arm (`growth_loop.py:191-193`) changes `rec.state` only, so `rec.open` stays
  `True` (`ProblemRecord.open` defaults `True`, `growth_loop.py:87`). Pinned by the module
  self-check (`growth_loop.py:1087`) and `tests/test_growth_loop.py:173-181`.
- No symbol `save_on_solve` exists anywhere I read; that is the gap-analysis item's name for the
  debt, not for code.
- Tests that drive solves: `tests/test_growth_loop.py:164-170` (one sink call per solve),
  `:220-231` (solve without growth), `:279-288` (a retry's solve stands).

## 2. The one production call site

`GrowthLoop._attempt`, the solved branch (`growth_loop.py:575-577`), immediately AFTER
`record_attempt(..., solved=True)` has landed the SOLVED row and BEFORE the `solved_sink`
notification:

```python
def _attempt(self):
    solved = bool(self.learner.attempt(self.epochs))
    self._mark_run()
    self.ledger.record_attempt(self.problem_id, solved, self.epochs)
    if solved:
        self.ledger.record_sleep_save({...})          # THE new call (phase 2)
    if solved and self.solved_sink is not None:
        self.solved_sink(self.ledger.ledger(self.problem_id))
    return solved
```

Why there, and not inside the sink: the sink is an OPTIONAL hook, default `None`
(`growth_loop.py:460`), documented as G6's scheduler *gate* (`:479`) — a notification. P4d's save is
not optional, so it cannot ride a hook a caller may omit; and the row must be durable BEFORE the
scheduler is told, so a sleep that runs finds its save row in the lake whatever the sink does.
Why after `record_attempt`: lake order is the sequence a restart replays, so the sleep_save row
must reference an ALREADY-solved problem. Why this is *the one* site: `_attempt` is the only
production writer of a solve (section 1), and a closed problem can never reach it again — `run()`
returns early on `not rec.open` (`growth_loop.py:584-586`, with the fold at `:187-190`), so the
save fires exactly once per OPEN -> SOLVED transition, a retry's solve included
(`tests/test_growth_loop.py:279-288`).

## 3. What the call must receive

`record_sleep_save(payload)` merges the payload into `{"kind": "sleep_save", **payload}` and
appends (`growth_loop.py:354-356`) through `GoalStore.append_event`, which refuses non-dict rows
and NaN (`json.dumps(row, allow_nan=False)`, `learning_progress.py:269`). The production payload:

- `"problem_id"`: str — joins the row to the ledger fold and to the birth rows.
- `"unit_ids"`: list of int — EVERY unit born for this problem
  (`[r["unit_id"] for r in ledger.units() if r["problem_id"] == problem_id]`,
  `growth_loop.py:140-141`). **IDs only, never a second copy of the weights**: the IMMORTAL birth
  rows already carry them (`growth_loop.py:319-343`; the journal is "the one birth record",
  `:266-270`) — duplicating weights into the save row would be the second store P4b forbids
  (`docs/POLICIES.md` P4b, "What the brain learns goes IN the lake ... Not a sidecar file",
  lines 420-423).
- the solved record's accounting, read from the fold (`ledger.ledger(problem_id)`;
  `ProblemRecord` at `growth_loop.py:83-98`): `"spend_units"`, `"attempts"` (ints) — what sleep's
  prune/save decision and the budget baseline (`growth_loop.py:204-211`) read.

Every value must be finite JSON (`append_event`'s guard, `learning_progress.py:263-271`). The
existing field name `unit_ids` (`tests/test_growth_loop.py:765`) is kept so the row shape the
direct-API test already pins is the one production writes.

## 4. What happens on UNSOLVED

**Nothing is saved.** `_paused` (`growth_loop.py:624-626`) writes the UNSOLVED state row and the
problem stays OPEN — the fold closes a problem only on a solved attempt
(`growth_loop.py:187-190`); the `"state"` arm (`:191-193`) never touches `rec.open`. That is P4d's
own rule: "at the limit the brain reports UNSOLVED, stops growing, and keeps the problem OPEN to
retry after sleep or new teaching" (`docs/POLICIES.md`, lines 577-579). An OPEN problem owes sleep
no save row: its neurons are still growth candidates under a fresh budget (`new_teaching`,
`growth_loop.py:249-258`), and the prune/save decision P4d attaches to sleep is a post-solve act.
The CONTROL test pins this: an UNSOLVED run through the same real path leaves no sleep_save row —
and that control PASSES on the base, because on the base nothing writes one anywhere (which is the
gap).

## 5. Restart safety (P4b: the durable lake is part of the brain)

- **Same lake, one writer.** The row goes `Ledger._append_raw` -> `GoalStore.append_event` into
  the SAME lake the problem/unit rows live in, under the IMMORTAL `_T_GOAL` class
  (`growth_loop.py:20-23`; `learning_progress.py:263-271`, "the IMMORTAL _T_GOAL class,
  synchronously (write-ahead)"). One writer per lake is the store's stated contract
  (`learning_progress.py:132-137`); the Ledger is that writer, and its `record_event` docstring
  states "one writer per lake (P2), no private call and no second GoalStore"
  (`growth_loop.py:345-352`).
- **The fold passes the row through untouched.** GoalStore's fold keeps every non-goal kind
  verbatim in lake order (`learning_progress.py:211-212`; the constructor comment names
  `"sleep_save"` explicitly at `:144-147`), and `Ledger.events()` returns exactly those rows
  (`growth_loop.py:136-138`). A restart's fold is therefore unaffected by the row, and the row is
  readable by a fresh Ledger — pinned today by `tests/test_growth_loop.py:763-769` and by this
  lane's red test.
- **"It persists" is proven across the process boundary shape.** P4b's honesty guard: "'it
  persists' is a claim about a NEW process ... Prove it by reading the lake back from disk after
  the writer is gone" (`docs/POLICIES.md`, lines 433-436). The red test drops `home._LOG_CACHE`
  before constructing the fresh Ledger (the `learning_progress.py:486-489` precedent: without the
  cache drop, a "fresh" view shares the writer's live BinLog and the read proves nothing).
- **The crash window, named.** The save is one append after the SOLVED attempt row, so a crash
  between them leaves a fold that replays SOLVED with a MISSING sleep_save row — detectable (its
  absence in `events()` is observable), not silently healable. The row's own append is synchronous
  write-ahead (`learning_progress.py:263-271`), so there is no torn half-row. A boot-time reconcile
  ("a SOLVED problem with no sleep_save row") is named as phase-2/G6 work; this design does not
  build it.
- **Reruns cannot double-save.** `run()` returns immediately for a closed problem
  (`growth_loop.py:584-586`), so a restart that re-runs the loop on a solved problem performs no
  attempt and writes no second row; the fold refuses nothing and the save count stays one.

## 6. The other half (sleep-on-solve), and what this design does NOT show

- The scheduler request is the `solved_sink`, still unwired in production (default `None`,
  `growth_loop.py:460`; "G6's scheduler gate", `:479`). P4d: "the solve requests sleep from the
  daemon's one scheduler (P2)" (`docs/POLICIES.md:581`). Phase 2 wires the sink to the daemon's
  one scheduler; this design fixes only the ORDER — save first (durable), then notify.
- **No sleep consumer exists yet.** G6's mask/progress carrier is named missing
  (`growth_loop.py:936-942`); the sleep_save row is a durable handoff whose reader is future work.
  Wiring the save does NOT show that sleep prunes or saves anything — only that the solve is
  durably recorded for it.
- The ledger's lake is an EXPLICIT, isolated path that REFUSES the live home (2.12a,
  `growth_loop.py:106-121`). Whether the growth ledger's lake is, or becomes, the one brain lake is
  a standing tension between 2.12a and P4b that this lane does not resolve (open question for the
  lead).
- The red test drives the loop with a scripted fixture learner (the shape of
  `tests/test_growth_loop.py`), not the canonical adapter: the canonical posed path's own solve
  (`CanonicalGrowthAdapter.attempt`, `growth_loop.py:1032-1044`) is refused until its missing
  ports land (`:936-942`). What the test proves is the LOOP's mechanics — the call site, the fold,
  the journal, the restart read — the same machinery the canonical path will drive.

## Phase 2 corrections

None. The implementation landed exactly as section 2 specifies: the solved branch of
`GrowthLoop._attempt` (now `src/snn_data_lake/growth/growth_loop.py:572-597`), between
`record_attempt` and the `solved_sink` notification, calls `Ledger.record_sleep_save` with the
section-3 payload (`problem_id`, `unit_ids` from the birth rows, the fold's `spend_units` and
`attempts`); the UNSOLVED path is untouched. One wording note, not a correction: the row's
`attempts` is the fold value AFTER the solving attempt row lands (it counts the solve itself) —
the accounting a sleep's prune/save decision reads. Line numbers cited elsewhere in this document
are the base's and shift by +19 below the edit.
