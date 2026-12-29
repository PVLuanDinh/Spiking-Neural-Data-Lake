# Notes to DESIGN-1228-r6.md

- **2026-12-29, 3d and the last line of section 4 (A's item, owed before live use), built.** A try that fails its check, or is
  refused by name before any lesson, is no practice fault any more. `state()["night_practice"]["can_not_be_learned_again"]`
  says why, for the last such night. A failed try ends that night; the next night the same problem is refused at once
  (`RELEARN_SAME_AGAIN`), so the next one gets its turn. Every other refusal (`RELEARN_SWAP`, `RELEARN_OLD_RECORD`, a closed
  latch, an open trial) and any error still stops practice.
- **2026-12-29, 6.1:** the list of nights in which the brain disturbed a try is kept over a restart (`relearn_moved.json`, a
  record in the lake), so "after three in a row the others go first" counts nights and not processes.
- **Not changed, for A and B:** while a refused problem stands, the home still opens no NEW problem (engine rule: its
  answers can't be checked). So a home with a problem that can never be learned again tries and reports each night, and
  practises nothing else. Letting it go on would need a ruling on what a lost problem may be left out of.
