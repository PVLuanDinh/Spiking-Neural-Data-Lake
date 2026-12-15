# G2 2.19.8 item 7: compose-aware engine pairing (Dec 15)

Owner: posed path (T131). Branch claude/compose-pairing-1215, off G2's registration head 1de934838 (which merges
PR 93 944165948 and G3's PR 23 60bb8ea15).

- `Brain._g9_part_episodes(problem_id, registry, n)`: per episode i of a composite's first teach epoch, each part's
  episode in the composite's parts order.
  - Compose Q: `items_in_order(seed, "teach", epochs=1)[i]` -> `part_items` -> `part_episode`. Refuses
    (COMPOSE_PAIRING) if the item list is not the epoch's length or part_items' order is not the composite's.
  - Any other composite: part p's own first teach epoch at its seed, index i modulo its length (unchanged).
- `_g9_composite_probe` and `held_output_record` read through it; the COMPOSE_PAIRING_REFUSED guards of 944165948
  are retired, so a compose Q's solve mark, installs, shared admits, part retires and consolidate work again.
- Reds (tests/test_posed_compose_guards_real.py, real ids, nothing planted): the probe and the held record read
  exactly the item-paired part episodes; the modulo pairing would read other episodes on cq.and (so a regression is
  caught); an out-of-step item list refuses; c1d keeps the modulo pairing read for read; a compose solve mark records
  its 8-answer probe. The planted refusal reds in tests/test_posed_compose_guards.py are retired with a note.
- Not changed: `composite_held_digest`, `_g9_composite_fill`, `compose_held_read` (one-to-one already).
