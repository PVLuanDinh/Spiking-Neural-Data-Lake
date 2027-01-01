# Learning on after a combined skill

**SIGNED by A (12:50Z) and B (12:51Z), Dec 28 2026: L1 to L4 with the limits named in L4 and section 6. Off, practice family only.** They signed the draft 836ecb4240e9. This file is that draft with
the small edits both asked for, for which no new answer is needed: one word about the lake's bytes (5b), "Before any live use" (6). Their answers: reviews/A-ANSWERS-1228.md, reviews/B-ANSWERS-1228.md.

2026-12-28, architecture thread. A next step after marked-group-trials-DESIGN-1228-r2.md (1d80f3e359b1, signed by A and B). Off, scratch homes only. Practice family only: no live brain holds a `gs.` problem.

## 1. What is missing
In the practice family nothing can be learned after a combined problem. `taught_problems._gs_home` refuses: "the new one last" (from G3's base). The full-size try of Dec 28 passed because its script opened that door for one name. Until this text is signed and built, every result says "in a script that opened one door".

## 2. Is the door needed for the texts? No
- The deal (`gs_deal`) takes the new problem's 56 tested and 32 taught word groups away first. The earlier slots' taught blocks come from the 72 groups that are left over.
- So an earlier slot's lessons never hold a text of the new problem, taught or tested, for any seed and in any order. Its exam texts and the spare ones of exam.v2 never hold one either.
- Counted for 91 seeds with all ten slots (910 slots): no meeting. A test now holds 20 seeds, the spare exam texts included; with the deal's rule taken out it fails for all 20.
- The door guards the ORDER of G3's measurement: its new problem is meant to be the last. G3's own program poses the problems in that order anyway.

## 3. The rule
**L1.** After the problem in the last slot (`gs.q...`) an earlier slot that is still free may be posed, if that last one is a combined problem which carries its mark and is SOLVED on the ledger. In every other case (combined but unmarked, or learned alone as in G3's measurement) today's refusal stays, word for word.
**L2.** Everything else in `_gs_home` stays: gs ids only, each slot once.
**L3.** The trial's check of the marked groups (points 1 to 3 of the signed text) is what protects them. This text adds no other protection.
**L4.** (B, 08:10Z) Before any live use the look at the marked groups also comes once when a trial opens. A group that is already broken then stops growth BEFORE a try. Without this look each later problem spends one whole try first and is refused at its end.
**Limit (E, 12:35Z):** the look belongs to a trial. A new GROUP is born without one, so beside a marked group that has already lost an answer a second group is still born. The nightly check names the broken group; the birth doesn't.

`_gs_home` gets the history of ids only. `Grower.pose_taught` reads the mark (from the actor and from the ledger) and hands it in as one more argument; without it the answer is today's. The binder of G10 has no brain at that point and stays as it is, so do the calls of G3 and of the picker.

A problem refused for this reason ends for good ("brain lost"), as today. So the group is marked first and the next problem is posed after that.

## 4. Small tests (built, branch `claude/learn-after-group`, not on GitHub; each was red before the change)
1. The rule alone: marked, a free slot is let in; unmarked or another problem's mark, today's words; a used slot and another family, refused.
2. In a brain: a group in the last slot, unmarked: the next problem is refused by the grower. Marked: it is learned, and the group and its parts answer exactly as before.
3. The deal's guarantee of section 2 for 20 seeds.
4. (Added after E's read, commit 29c076d36, so not red before the change.) Only the ledger calls the group solved, no mark: refused. A single problem in the last slot, learned and marked (G3's case): refused. Each fails when its condition is deleted from `pose_taught`.
5. L4: a group with an answer lost before the trial. The next problem ends "refused", with SOLVED_GROUP_MOVED and the group's name, no try spent and no unit born.

## 5. Two tries at full size (asked for by A and B)
Code: the same change to src as 458208edf, put on 0c1c04a97cf7 (60a910895), because a saved home opens only with the reader's file it was saved with. Clean tree; no rule lifted by the script. Records: results/learn-after-group-1228/. Both start from a copy of the home that the full-size try left (practice brain 9000, part 2: 369 neurons, two marked groups, the later problem learned).
- **a. A later combined problem on one of the group's own recipes** (B): recipe `gs.t0.p3.3` with the newly learned `gs.t2.q3.0`. That is where a trial touches a part. Bar: passed if both older groups, all three recipes and the new group are right on all 224 texts, before and after a restart.
  **PASSED 11:21Z.** 64 lessons. All six (three groups, three recipes) 0 of 224 wrong, every older answer and record the same, also after a restart, no fault.
  Growing and teaching the group took 788 s of one core, the whole try 40 minutes. Two starts before it stopped in my script (another code version; fields that a marked
  group's reader carries): nothing had been taught in them.
- **b. A trial that is really dropped at full size** (A): all 8 kept trials passed the check, and only the small test had seen it refuse. Here one recipe (`gs.t0.p3.3`) answers the opposite in the trial's copy at the moment a trial of `gs.t3.p4.5` would be kept. Bar: the trial ends as SOLVED_GROUP_MOVED, the lake's bytes and every answer are unchanged, and growth goes on.
  **PASSED 12:48Z.** The trial ended as SOLVED_GROUP_MOVED with the group's name, no birth was written. The lake's file was the same from the moment of the check to after the drop (it wasn't compared from the opening of the trial), and all answers of the three groups and three recipes were the same. The next problem `gs.t4.q3.4` then had its first trial kept. My script stopped the brain right after that; opened again, every older answer was the same and nothing was broken.
  Limits: the opposite answer was planted by the script in the trial's copy, no real lesson did that. `gs.t4.q3.4` wasn't taught to its end. 83 minutes of one core.
- One brain, one look each, exploratory.

## 6. What it does not claim
Nothing about how well a brain learns when many combined skills are marked. The check's price grows with their number (97 s for each kept trial with two groups of 36 lessons). L4 adds one more such look for every trial that opens, kept or not. Measured in try b with three marked groups: 164 s for the first look after the brain is opened, 42 s for a later one; the trial itself took 16 minutes of one core.

A brain whose list of lessons was changed under a marked web group (section 8.1 of web-group-ready r3) opens without a fault and still answers. The next problem then ends before a try or a birth, but as "brain lost", not as "refused", because the held read at the pose refuses first, and it stays ended after the list is put right (E, 12:35Z).

**Before any live use** (A and B, when they signed; none of it holds up this build):
1. The birth of a new group looks at the old marked groups first, as a trial does (E's limit).
2. The look's price stops growing with the number of groups. L4 doubles a price that already grows with it. The place to look: PR 258's way of checking only what a change can reach.
3. A problem that ended because of somebody else's damage can be posed again. Today a broken group ends every later problem for good, also after the group is mended.

C and D read the code before it lands (B). Not for batch 15.
