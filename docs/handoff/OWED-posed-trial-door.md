# Owed: posed trial fork, door half (PR 50, claude/posed-trial-door-1206)

Build: aab21f7b, folds f4ebbe75, 25c0b1b4, 73eac2e5 (all confirmed by reviewers A, B, C, D on 2026-12-06).
Door reds: tests/test_g9_trial_door.py, 21 passed on Luan's Windows machine.
Nothing here is owed before the fork merge. Every row is owed BEFORE FIRST LIVE USE of the trial fork.

1. (A, 2026-12-06) Surfacing. A daemon whose boot could not take the home write lock refuses posed ops
   (G9_BRACKET_UNABANDONED) until a lock-holding boot writes the abandoned rows, in practice a restart.
   Show it at boot and on the daemon's status: "posed ops refused: unabandoned bracket, restart with the home lock".
2. (A, 2026-12-06) Dynamic red for the three other journaled writers: one `_r2_sleep_learning` and one
   `_r2_run_bout` (and `_record_percept`) with a trial open on the fixture; the slice digest is unchanged,
   or the move reads "concurrent", never VOID. Today only a static one-level red pins them.
3. (C, agreed by A 2026-12-06) Expected-digest precision in population mode. With a shared population most
   chat turns set `slice_touched`, so VOID rarely fires. After each counted sync store `trial["expected"]` =
   the slice digest; the fault check returns "concurrent" only if the current digest equals `expected`, else
   "committed" VOID (nothing counted: `expected` = the open digest). A's conditions:
   a. every legitimate journaled writer of the slice or population either updates `expected` or is pinned as
      not touching it; the red includes a real feed path if one exists;
   b. `expected` is taken inside the same `_r2_lock` hold as the sync's effect;
   c. red covers both outcomes on the 2di fixture: a counted sync alone -> "concurrent" (or nothing);
      a counted sync then a direct write -> "committed".
4. (B, C, 2026-12-06) `_g9_pool_structure` deep-copies the pool at each trial open and fault check (O(pool)).
   A direct read of the live pool's structure fields may replace it only with an equality red (on the fixture
   and after a sleep: the direct digest == `reservoir_fork(...).fingerprint()`). Joins the 2,048 timing line.
5. (A, 2026-12-06) Scale line beside the 2,048 timing line: the slice digest (open, every fault check and,
   with row 3, every counted sync) is O(slice); with a shared population the slice is every shared actor.
