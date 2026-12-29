# Setting a lost problem aside: what the build found, 2026-12-29

Design: DESIGN-1229-r3.md (sha 659191467059, signed by A and B). Built on PR 293's head f2419af36 and PR 291's 1fcb921c4 (+ one line).
**No test has run** (Luan, 2026-12-29 01:41Z: "Skip tests for now until 9PM" = 03:00Z). Off: no caller, refused on the live home.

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

Owed: the tests (tests/test_set_aside.py and the relearn, port, set-grant, night, pairs, corrections and shared-home files); A's and B's yes to the
count of live-home sites, 28 to 29 (tests/test_g9live_apply.py).
Before live use: an unsolved problem that fails every try still blocks its home.
