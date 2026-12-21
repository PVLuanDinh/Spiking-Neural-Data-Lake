# G2 2.19.8 item 7: compose-aware engine pairing (Dec 15)

Plan text: g2-taught-problems.md section 2.19 at bb85cc952 (origin/claude/project-thread-47j6si, docs PR 92).

Owner: posed path (T131). Branch claude/compose-pairing-1215, off G2's registration head 1de934838 (which merges
PR 93 944165948 and G3's PR 23 60bb8ea15).

- `Brain._g9_part_episodes(problem_id, registry, n)`: per episode i of a composite's first teach epoch, each part's
  episode in the composite's parts order.
  - Compose Q: `items_in_order(seed, "teach", epochs=1)[i]` -> `part_items` -> `part_episode`. Refuses
    (COMPOSE_PAIRING) if the item list is not the epoch's length or part_items' order is not the composite's.
  - Any other composite: part p's own first teach epoch at its seed, index i modulo its length (unchanged).
- `_g9_composite_probe` and `held_output_record` read through it; the COMPOSE_PAIRING_REFUSED guards of 944165948
  are retired, so a compose Q's solve mark, installs and shared admits read its paired probe. Still refused, as for
  any composite (c1d too): a retire or consolidate that reads Q itself without parts (`read_held` "composite held
  read needs the parts' answers"), e.g. a shared retire with a solved composite or consolidate of Q.
- Dated 2026-12-21 (T131, branch claude/t131-compose-followups-1221 on PR 134 7596b383b): the retire cases no longer
  raise. A retire's held read reads a SOLVED composite with its parts, in the shared admit's form: its probe on the
  live registry and on the staged one, any changed answer counted as lost (shared retire: each solved composite; a
  solved composite owner's own retire: the live owner vs the staged owner, with the live parts). Plain actors keep
  the correctness rule. Consolidate of a composite stays refused by design (CONSOLIDATE_COMPOSITE, before any read).
  Reds in tests/test_posed_composite_retire.py: five are red on 7596b383b (they raised), one plain-owner red pins the
  unchanged rule.
- Reds (tests/test_posed_compose_guards_real.py, real ids, nothing planted): the probe and the held record read
  exactly the item-paired part episodes; the modulo pairing would read other episodes on cq.and (so a regression is
  caught); an out-of-step item list refuses; c1d keeps the modulo pairing read for read; a compose solve mark records
  its 8-answer probe. The planted refusal reds in tests/test_posed_compose_guards.py are retired with a note.
- Not changed: `composite_held_digest`, `_g9_composite_fill`, `compose_held_read` (one-to-one already).

## Lens reads (C: CONFIRM WITH CHANGES, folded here; D: CONFIRM)
- The teach epoch is the right probe set: every compose split is the same 8 pairs, so it covers G5's counted read's
  items once each (C2). Alignment rests on G2's red test_taught_problems_compose.py:256 (D2).
- Non-compose pairing is byte-identical (same registry, seeds, episodes, read order) (D1).
- Told G5: g5_part_d2.py teach_q / _part_answers still pair by modulo (2.19.7 item 10); with Q_TEACHES 40 (5 epochs)
  pair by items_in_order(seed, "teach", epochs=5); the engine does not check delivered part_turns at teach.
- Told G2: 2.19.8 item 7's interim refusal is superseded by this commit (their dated line).
- N (not built): the parts-order `_need` cannot fail today (compose_bind_check already forces it), kept as a backstop.
