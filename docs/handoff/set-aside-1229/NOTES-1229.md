# Setting a lost problem aside: what the build found, 2026-12-29

Design: DESIGN-1229-r3.md (sha 659191467059, signed by A and B). Built on PR 293's head f2419af36 and PR 291's 1fcb921c4 (+ one line).
First run of its tests: 2026-12-29 03:03Z to 04:20Z, tests/test_set_aside.py all green after the repairs below. Off: no caller, refused on
the live home.

Not in the design text, for the reviewers to accept or change:
1. **A problem that was begun beside the lost one.** `pose_arm` refused a re-pose that holds fewer solved problems than before, and `teach`
   would have ended the problem for good. A problem that is set aside may now be missing there (`let_go`).
2. **A lost group and the problem after it.** `solo_home` lets a later problem join after a group only while the group is live with its mark.
   A group that a night built and that is set aside counts there too: none of its answers is left to check. A plain problem in the last slot
   still ends the home, as before.
3. **An open group that heard the lost problem.** Its answers can't be read any more, so a joining problem is not held against them (it was a
   KeyError). `night_practice` without `combine` no longer stops at it (`COMBINED_BEGUN`). While its part is away nothing checks this group's
   answers, so if the part comes back, the group goes on from a state that nobody held (B).
4. **A home whose only live problems were all lost.** `bind` made a population of its own when no actor was live; it now joins the shared one.
5. **`ASIDE_POPULATION` also covers a home with one problem** whose units were never shared: they are only inside its refused reader.
6. More names: `ASIDE_TWICE` (it is set aside already), `ASIDE_NOT_REFUSED` (it is not lost), `ASIDE_HOME` (`require_judged`).
7. `last` in the row is the reason in words: `RELEARN_FAILED: <event>`, the refusal by name, or `PART_LOST: ...`.
8. The checkpoint can't hold the words (its refusal ledger takes exactly its seven fields), so what is set aside is read from the journal at every
   start, before the readers are restored.

Added the same night, on batch 26: C3 of the design (a problem set aside counts as gone for a set offer), and the owner's line, by chat or by
the correction command: `set aside c1d` only answers what it costs, first of all that the more is learned meanwhile, the likelier the problem
stays lost; `set aside c1d: I know it may stay lost` does it. Never on the live home.

Found by the first run, and repaired:
- **`ASIDE_POPULATION_MOVED` stopped a sound home at a start from no save.** The row's digest told two orders of the same keys apart, and a replayed
  state has another order than a restored one. It is now a digest of sorted text (`_aside_units`).
- **`relearn_posed` lost a problem's last lesson on its return connections** (PR 293's part) when another problem was solved after it: that
  problem's freeze row names the older units too, and gave them today's old weights again. Only connections that a row freezes for the first time
  now take today's weights (`_relearn_lessons`).

Added 2026-12-29 at the wish of the architecture thread:
- **A combined skill that broke by itself** (both parts answer, the group fails its solved mark) may be set aside too, with `GROUP_BROKEN: ...`
  and the changed items as the reason in its row. Nothing else took it away: every later problem stopped at SHARED_GROUP_BROKEN. A group of web
  facts stays out, because its rule can be corrected; so does a group without a solve mark.
  A and B signed it with five additions, all built: architecture-1226/amendment/set-aside-GROUP-LINE-1229.md in the project's files.
  **The one try to learn it again has an owner, not a command:** the session on the PC calls `brain.relearn_posed("<group>")` once, right after the
  row and before Luan hears how it ended. No night does it (`relearn=True` leaves out what is set aside), and `corrections.py` takes no such line.
- **The limited check of saved answers** no longer holds a set-aside problem against the last full read's row. Without this the first problem
  after a restart raised SAVED_READS_MISSED. PR 300 changes the same line for corrected answers: keep both conditions.

A and B accepted points 1 to 8 and the count of live-home sites, 28 to 29.
Before live use: an unsolved problem that fails every try still blocks its home.

Added 2027-01-02, with the save guard (docs/handoff/save-guard-0102): a problem that lost answers while it was live is set aside only when the save kept after the last
clean night lost them too, or when its owner says that this save stays unused.
`lift_void` still asks `_g9_refused` itself, so a home with a problem set aside can never lift a void end. That is the strict side, on purpose (D).
