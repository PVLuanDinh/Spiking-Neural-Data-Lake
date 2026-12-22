# How the adopted engine design reaches the plan files (2026-12-11)

Status: a list for review. It folds nothing into any plan file. Docs only. UNCERTIFIED. No reviewer has read it.

Why it exists. Luan adopted the engine design on 2026-12-11 (`engine-design-2026-12-10.md`, section 9, draft d2.8).
The coordinator then asked this thread (note N27 in `pack/RELAYS-coordinator-1211.md`): "List which plan rows change,
which threads own each change, and the order. Get reviewer review on each change before it's folded."

What "plan files" means here: `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`, `spec.md` and `tasks.md` in the
same folder, `README.md` and `docs/POLICIES.md`.

## How the list was built

From diffs, not from the design's register. For this branch, fifteen pull request heads and two named branches, this
thread ran a three-dot diff against `origin/main` (6380fd807) over those five files. Ten heads were fetched at 03:24
CST on 2026-12-11 and seven more at 03:31. The seven are the two branches in the design's section 0 table and the five
pull requests its census line names.

| Branch | Head | Changes in the five files |
|---|---|---|
| This thread (pull request 65) | the commit that carries this file | plan +62 lines, spec +1, tasks +2 and 1 changed |
| Pull request 66, battery-owed thread | 4e11567cd | plan +6, policies 1 changed |
| Pull request 46, reader thread | 33ca19cd0 | tasks +1, policies +7 |
| Pull request 55, R2 thread | 815445e0e | tasks 1 changed, policies +7 |
| Pull requests 31, 23, 48, 24 | 5f5383989, f9492207b, ae2306a69, 83392dc3a | policies +7 |
| Pull requests 26, 36, 44 | 5bc770d5e, 1c1a0ef5c, 46094d503 | policies +7 |
| G3 landing branch `claude/land-g3-main-1210` | d61846e5a (the design's table printed it at 93379d561) | policies +7 |
| Pull requests 25, 19, 28, 14 | 59fdf84de, 5fa64d47e, 6d590aabf, ccd114128 | none |
| G9 re-cut branch `claude/g9-recut-1205`, also pull request 29 | 20a6612ae | none |

`README.md` is unchanged on every head. The seven policy lines are the same seven on all ten heads that carry them
(compared by hash). They are an owner exception for one row, D14, dated 2026-11-07. They are not part of this design.

## Group 1. Written on this branch, not on `main`

Five commits, each one change. Luan's words are from the message of 2026-12-10 18:40Z in this thread.

| # | Commit | Where | What it adds | Luan's words | Who owns the row |
|---|---|---|---|---|---|
| 1 | 5ecbf7079 | Plan, row G3, reuse contract | Two reuse controls | "Add the two reuse controls to row G3's reuse contract." | G3 thread (pull request 23), reviewers A and B |
| 2 | 8b00e24a2 | Plan, row G9; tasks, T117 | The retention read | "Add a retention endpoint to row G9 (decision 3)." | G9 campaign. Its re-cut is "owed (coordinator holds it)" (note N10). Reviewers C and D |
| 3 | 759babc38 | Plan, new row G10; tasks, new T141 | A pointer to the G10 thread's record | "Add row G10 (decision 4)." | G10 thread (pull request 28), reviewers A and B |
| 4 | c32ae077b | Plan, new row G11; tasks, new T142 | The cost instrument | "Add one cost row (gap 4)." | No thread. Parked by the coordinator on 2026-12-11 (design row P16) |
| 5 | 980444916 | Spec | One line recording Luan's approvals of 2026-12-10 | The same message | This thread |

Review so far, as this folder records it. Debate round 3 read design lines that quote these notes
(`debate/d2-round3-fold.md`). No record in this folder shows a row's own reviewers reading its note. Row G10's note
says of its own proposal that it is "not yet read by G10's reviewers". Two things a reviewer of item 3 should see
first: the G10 drafts name their task T128, which `main` gave to another row, so the plan note uses T141; and the G10
draft has moved since the note was written (pull request 28 went from 66cecbabd to 6d590aabf, note N26).

## Group 2. On other branches, in the same files

These are not this design's changes. They are listed so the order and the overlaps are visible.

| Branch | Change | Overlap with group 1 |
|---|---|---|
| Pull request 66 | A dated note in the plan that records the owner's answer on growth past 256 units (decision 5), and the matching line in the policies file's table | Same part of the plan as item 1, six lines below it. A trial merge of the two heads reports no conflict |
| Pull request 46 | A new task line, T131, for the reader row | A trial merge reports a conflict in `tasks.md`, where items 2 to 4 also add or change task lines |
| Pull request 55 | Ticks task T103 | None in the plan files |
| Ten heads | The D14 exception in the policies file | None. It lands once, with whichever head goes first |

The trial merges are `git merge-tree` runs against the first ten heads. They write nothing to any branch. Trial merges
with the code branches also report conflicts in code files. This branch differs from `main` in documents only (67
files, all `.md`), so those are between each code branch and `main`, and they are outside this list.

## Group 3. Ruled by Luan, and in no plan file yet

| # | Ruling | Where it would go | Who owns it | State |
|---|---|---|---|---|
| a | Luan, 2026-12-11 03:20 CST: "Proceed with the revised SNDL Engine plan, save that plan as the ultimate goal" | One dated line in the plan's head that quotes the sentence and points at the design | This thread drafts it. The coordinator names the reviewers | Not written |
| b | Luan, 2026-12-11 02:15 CST: "Readout that forgets by design is not acceptable" | A dated note in plan row G5 | G5 thread (pull request 25). Its own answer on the arm that prompted the ruling is note N22 | Not written. In the design since draft d2.7 |
| c | Luan, 2026-12-10: "Add a correction rule to row G5 once decision 6 is answered." | Plan row G5 | This thread writes it. Reviewers C and D wrote the options | Waits for Luan's answer to decision 6 |

## Group 4. Recorded, with nothing to land in the plan files

- The offline search loop. Luan approved this thread's recommendation on 2026-12-11 at 03:19 CST, and the
  recommendation adds nothing to the plan (`research-round8-search-loop.md`, last sections).
- The reservoir's own settings are outside the values the brain may write. That is in the G10 thread's draft on pull
  request 28, an evidence file, and lands with that thread's work.
- The sign rule past 1,024 units is closed for now with no rule adopted. That is in the join thread's closing record
  on pull request 31 and lands with that thread's work.
- The 23 rows of the design that are OPEN, OWED or Luan's. They close when their owners run the named reads (design,
  section 6). No edit to a plan file closes one.

## The order

This is the order in which documents would land. The order of experiments is the README's deciding path. It is
FIXED (design row P18), and nothing here touches it.

1. Review. Each item of group 1 goes to its row's reviewers through the coordinator: item 1 to A and B, item 2 to C
   and D, item 3 to A and B with the G10 thread, and item 4 to whoever the coordinator names, since its row is
   parked. Nothing folds before its review.
2. Pull request 66's note and group 1 can land in either order. The trial merge is clean.
3. Group 1 lands as pull request 65 whole, after review. The reason is structural: each of the four plan notes cites
   this review folder by path, so the notes and the folder have to reach `main` together or the notes point at files
   `main` does not have.
4. Items a and b of group 3 are written after step 1, each as its own commit: item a on this branch, item b where
   the G5 thread says.
5. Item c waits for Luan's answer to decision 6.

Every step that reaches `main` waits for Luan. The coordinator's note N27: "Pushes and merges to main still need
Luan's separate yes, as do live restarts and the brainstem files." A diff that touches only documents may push on
the docs-only battery (`docs/POLICIES.md`, the amendment of 2026-10-02). Whoever lands it runs that.

## Where the goal is saved

- In the design: its status line and section 9 (draft d2.8).
- In this thread's project memory.
- In the plan: not yet. That is item a of group 3.
- In the project's own goal line and instructions in the app: those are set by Luan or the coordinator, not by this
  thread. This thread asks the coordinator in the message that reports this list.

## Not checked

- This thread did not read the six lines of pull request 66's note against the G3 pre-registration it cites.
- It did not check whether any head moved after 03:24 CST.
- It read no review record on any other thread's branch for the five commits of group 1.

## Added 2026-12-11, 03:38 CST: the reviewers' answers, and what was folded

After this list went out the coordinator relayed three notes (N28 to N30 in `pack/RELAYS-coordinator-1211.md`).
They are the coordinator's summaries of the reviewers' merged answers. This thread read no signed text of theirs.

| Item | Answer, as relayed | Fold on this branch |
|---|---|---|
| 1, G3 reuse controls | Reviewers A and B confirm, with conditions | 8cbf6bc54 |
| 2, G9 retention read and T117 | Reviewers C and D confirm, with conditions | 013a7b606 |
| 3, row G10 | Reviewers A and B confirm, with conditions | 214b8b551 |
| 4, row G11 and T142 | Reviewers C and D confirm, with conditions. The row's pre-registration goes to them | 6f5c52ede |
| a, the goal line in the plan's head | Reviewers A and B set its conditions | e47b937f9. They have not read the paragraph as written |
| b, the G5 note | None yet | Not written. This thread cannot message the G5 thread, so its draft went to the coordinator to forward |
| c, the G5 correction rule | None | Still waits for Luan's answer to decision 6 |

What the folds are. Each one writes the reviewers' conditions, as relayed, into the note on this branch. The reviewers
have not read the folded wording. Each note still enters its row's pre-registration only by that row's own dated
amendment, and rows G9 and G11 still owe their pre-registrations before any seed or run.

Four statements above are now out of date. Under the heading on where the goal is saved, the plan has the goal line on
this branch (not on `main`). In group 1, item 4 has reviewers: C and D. The first table's counts for this branch are
now plan +120 lines, spec +1, tasks +2 and 1 changed. The paragraph on review so far quotes row G10's note as unread
by its reviewers; the note on this branch no longer says that, since commit 214b8b551. The trial merge with pull
request 66 was run again at this branch's new head and is still clean.

Nothing is on `main`. The notes say "then items 1 and 3 can land" (N29) and "Make the folds and land them." (N30),
and N28 ends: "Once Luan's latest rule takes effect, the plan landing goes ahead as recommended without asking Luan."
This thread has not read that rule. It pushes to its own branch only. A push to `main` needs Luan's own words in
front of whoever makes it.

Added 2026-12-11, 03:42 CST. The coordinator answered three points (note N31). The goal line now quotes three owner
sentences, two of 2026-12-05 and one of 2026-12-11, and ranks none; that commit follows e47b937f9 on this branch. The
G9 red's direction is confirmed as relayed. The note says another thread will land pull request 65 under a rule of
Luan's, and that this thread has no step there.

Added 2026-12-11, 03:45 CST. Item c of group 3 is written: the correction rule is in plan row G5 on this branch, on
Luan's rule of 03:31 CST as the coordinator applied it (note N32). Reviewers C and D and the G5 thread have not read
its wording. Item b's draft is with the coordinator, who is forwarding it to the G5 thread.

Added 2026-12-11, 03:47 CST. Decision 2 is settled on reviewers C and D's joint recommendation, as relayed (note N33),
and is a dated note in the plan on this branch. The correction rule in row G5 carries their two changes, and their
options file is recorded as signed, as relayed. The coordinator's note asks for all of it to land with pull request
65. 