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
- Dated 2026-12-21 (T131, draft PR 141 = claude/t131-compose-followups-1221 on PR 134): the retire cases no longer
  raise. A retire reads a SOLVED composite with its parts and judges it by ruling F, as R-PART-CHANGE does
  (`Brain._g9_composite_retire_check`): its probe on the staged registry against the union of its solve baseline and
  its live probe. No baseline, a part not in the registry (refused at restore), a changed answer or a retention loss
  found refuses, with a row. Where: in a shared population, every solved composite, on the staged registry the commit
  installs (R-PART-CHANGE then runs for private actors only, since the shared read already covers it); a solved
  composite owner's own retire, the staged owner with the live parts. Plain actors keep the correctness rule.
  Consolidate of a composite stays refused by design (CONSOLIDATE_COMPOSITE, before any read). Still dormant: no live
  caller issues a retire (P3 disposition in the retire docstring, expires 2026-12-31). Shared half: A+B 2d-ii
  (21:56Z) with ruling F (21:46Z), nothing new ruled; owner half: rule Q (C+D). For A+B before the first live retire
  (P3): in a shared population one solved composite with no baseline or a retention loss found refuses every retire.
  - First form (d0fc2e477) was the shared admit's form (live vs staged, any change). Lens reads C and D: CONFIRM WITH
    CHANGES. Folded: ruling F in every composite branch (C1, D4), the shared R-PART-CHANGE no longer reads live Q
    with staged parts (C2), a red whose planted Q reads its delivered parts (C3, D1), the missing-part guard (D2),
    the unused plain-read setup moved into its branch (D5), the fixture's birth rows filtered to Q (D6), and this
    wording: on d0fc2e477 only the real-read reds raised on the old code; the planted ones failed on the old plain
    rule's outcome (C5, D3). Not changed: the fixture opens Q with `open_problem`, not `open_composite` (D6; the
    retire judge reads no budget).
  - Reds, tests/test_posed_composite_retire.py: 12. On 7596b383b's brain.py 9 fail (two real-read reds raise; the
    spy red and the parts-aware red fail on the missing judge and the missing parts; the other planted reds get the
    old plain rule's outcome; the door red sees a join) and 3 pass (behaviour that already held).
    Each of three mutations is caught: the staged Q read with the live parts; the shared composite judge skipped; the
    baseline dropped (the admit form).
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
