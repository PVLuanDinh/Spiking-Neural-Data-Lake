# PR 40 smoke failure after merging PR 35 fb9a98e3 (Dec 5, 23:55Z)

Diagnostic scripts only, not tests. UNCERTIFIED. Run from the repo root with
`PYTHONPATH=$PWD/src python -X gil=0 <script>`. Each script puts `tests/` on `sys.path` with an
absolute cloud path; edit that line for another checkout.

- `smoke_snapshot_diff.py`: replays test_posed_door_smoke_save_and_fresh_process_restore_test_only
  and diffs the learner `_snapshot()` field by field (closed in-process vs fresh-process restore).
  Result at 4749f212: one field differs, `_g9_carriers["ii.xor"].reader.behaviour` (dict in-process,
  None after restore). It comes from da17959f, where the checkpoint writer stamps the live carrier map
  with bind=True.
- `taught_fresh_restore.py`: runs the T6b taught binding for two generations (ii.xor, then ii.twin,
  B=60) with the fresh-process read on. Result at 4749f212: closed==child and posed==child in both
  generations. No unit was admitted, so no grown segment was exercised.

The ruling (stamp a copy, or the digest excludes the stamp) is with reviewers C+D. Nothing has been
changed yet.
