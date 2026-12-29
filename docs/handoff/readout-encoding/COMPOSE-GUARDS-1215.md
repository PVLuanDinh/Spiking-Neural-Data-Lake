# G2 2.19 posed-path compose guards (Dec 15)

Plan: G2 amendment 2.19 (docs PR 92 bb85cc952, g2-taught-problems.md 2.19.7 item 3, 2.19.8 items 1 and 7). Built on
claude/posed-event-reader-1215 (PR 93). Reds: tests/test_posed_compose_guards.py (7).

## What is built
- `posed_problem.is_compose(pid)`: the registered problem's `kind == "compose"`.
- `compose_bind_check(factory)`, run in `PosedActor.__init__` (so on every construction path: live bind, port join,
  replay, restore, copy slice, trial-on-copy, admit/retire copies) before the factory copy, the reader or any join:
  - COMPOSE_COMPOSITE_ONLY: a compose id binds only as a composite whose parts equal `problem.parts`, in order.
  - COMPOSE_NOT_A_PART: a compose id is never a composite's part.
- COMPOSE_PAIRING_REFUSED at the top of `Brain._g9_composite_probe` and `Brain.held_output_record`, the only two
  index-modulo part pairings (2.19.8 item 7). Other pairings (`composite_held_digest`, `_g9_composite_fill`,
  `compose_held_read`) pair one to one (`zip(strict=True)`) and need no guard.

## Scope, disclosed (lenses C and D, CONFIRM WITH CHANGES, folded)
- The reds sit at the chokepoints. Every shared-admit, R-PART-CHANGE, held-digest, solve-mark and consolidate path
  reaches one of the two guarded functions, so the refusal is wider than item 7's three paths: while a compose Q is
  bound, its solve mark, any install, shared admit or part retire in its slice, and consolidate_posed refuse. This is
  intended fail-closed until the compose-aware pairing lands; the solve mark is pinned by a red. G5 D2 cannot record
  a `cq.and` solve on the posed path until then.
- OWED by this owner: the compose-aware pairing itself (2.19.8 item 7), using G2's `items_in_order` / `part_episode`.
- Not this owner's: the 2.19.8 item 1 preflight (a run-level gate over several owners' guards, beside the CQ_CUE
  preflight) belongs to G2 or the consumer. Names it should check: the 7 reds in tests/test_posed_compose_guards.py.
- The kind is not registered yet, so the reds PLANT kind and `parts` on registered ids. At G2's registration of
  cq.and / cq.null, re-check: the attribute is `parts`, the kind string is exactly "compose", parts order is
  ("ii.xor", "ii.twin") as the composite's; `test_is_compose_reads_the_registered_kind` goes red by design and must be
  moved; re-run every red on the real ids without planting.
- Compose kinds go to new ids only: re-kinding an already bound id would refuse its carrier (kept) and fault a replay
  of its solo bind row.
- Not built (nice): hoisting the bind check to the door before a port join's checks (lens D N2); a restore/copy
  red for a compose carrier (N3; none can exist while the kind is unregistered).
- Dated 2026-12-21 (T131, branch claude/t131-compose-followups-1221 on PR 134 7596b383b): both built. The bind check
  also runs at `_g9_door` on a bind source, before the teach-key and ledger checks and before a port join stages the
  population (`PosedActor.__init__` keeps its call: replay, restore, copies). Reds in
  tests/test_posed_composite_retire.py: a bad compose bind on a port brain refuses with no join entered (red on
  7596b383b); a cq.and carrier restores and its copy-slice copy reads the same held_out digest; a carrier whose parts
  are reversed is refused alone, by name (COMPOSE_COMPOSITE_ONLY), and kept, while the parts restore (both pin
  behaviour that already held).
