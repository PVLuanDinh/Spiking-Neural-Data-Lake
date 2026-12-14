# G9 re-cut: lifting amendment, dated 2026-12-14 (DRAFT, pre-data; UNCERTIFIED)

**Status.** Pre-data. No seed is claimed, read or spent. Nothing is frozen. Nothing was run to write this file. It is
UNCERTIFIED: reviewers C and D have not read it. It is an amendment to `g9-campaign-prereg-DRAFT.md` (this folder),
re-cut R1 (R1.1 to R1.22). Earlier sections of that file are not edited. Where this file and an earlier line differ,
this file says so, and the earlier line stands until C and D confirm this one.

**Why it exists.** Engine design d2.8, row P18: "Reviewers C and D confirmed both lines on 2026-12-11, as relayed
(N10): \"The lifting amendment must address both.\"" The two lines are R1.21 and R1.22. Section 6 of d2.8 adds the
T117a line. The plan on `main` adds the retention read and decision 2. The plan on branch
`claude/project-thread-6o3uf8` (3c9d4b17d, not on `main`) adds the 2026-12-14 owner decisions.

**Base.** The re-cut's own 18 commits (PR 29, `claude/g9-recut-1205`, 1ddb96e40 to 20a6612ae) were re-applied onto
`origin/main` at 697c0961b. They applied without conflict. The only text difference from PR 29's head is main's
wording fix 727d2e6d0 in section 4.3 ("never deleted after a null result"). Line numbers below are this branch's.

**Sources quoted.**
- RC = `g9-campaign-prereg-DRAFT.md`, this branch.
- D2.8 = engine design d2.8, `engine-design-2026-12-10.md` (rows P18, P8b, P14d, P20c; sections 6 and 7).
- PLAN = `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md` on `main` (row G9's retention note, 8b00e24a2; the
  decision 2 rule, 7e714fdbb).
- OD14 = PLAN at 3c9d4b17d, block "Owner decisions settled as recommended (2026-12-14)". Not on `main`.
- J31 = RC as copied on the join branch, `claude/project-thread-a4e6s9` at 5f5383989 (PR 31), commit 38e8574c6.

Each section below says: what holds today, what lifts it, and what stays held after it lifts.

---

## 1. R1.21: the readout row

**The gate (RC R1.21, line 817 on).** "**G9 does not freeze and spends no confirmatory seed** until the new
readout-encoding row (\"Redesign how posed problems read the reservoir\") decides. Its decision reaches G9 only
through a dated amendment of these pins (R1.1-R1.20, especially R1.4's width rule, R1.17-R1.19's recurrence legs and
R1.18's widening law)."

**Which row.** The coordinator's routing names that row as T131, the reader thread, PR 46. D2.8 says of T131:
"There is no plan row for it: \"T131\" is a task id used on branches only". Its dated end is in D2.8 section 6:
"Part B is frozen and held for a candidate. If no fix is pinned by 2026-12-31, it runs on E.S1 as built (row P9b)."
OD14 adds how a reader is adopted: "stage 1, the reader (E.S1 against `label_margin_v1`), judged on T131 part B's
per-seed bar with task B learned". And: "Adoption waits for T131 part B and P5b."

**What lifts it.** All three, in order:
1. A dated line from the reader row adopting one reader by name and commit (OD14's stage 1). A part B that runs on
   E.S1 as built counts as a decision only if that line says E.S1 as built is adopted. A part B result alone is not
   an adoption.
2. A dated G9 amendment that re-pins R1.1 to R1.20 against that reader. It must restate R1.4's width rule, R1.17 to
   R1.19's recurrence legs and R1.18's widening law, or say in words that each is unchanged.
3. The c1d eligibility screen rerun under the adopted reader (RC R1.22: "The c1d eligibility screen is rerun under
   whichever reader R1.21's readout row adopts").

**What stays held after it lifts.** Freeze still waits on every other item of RC section 6 and R1.7. R1.22 (section 2
below) is not lifted by this. If the adopted reader differs from the one at 9ae29fd4, R1.22's labels reopen (RC R1.22
fold 3: "Any change to the reader, the read length or the carry reopens them").

**What runs meanwhile.** RC R1.21: "The c1d population dev check (seeds 9960, 9961) still runs". Its record carries:
"a problem may be unsolved because of the read window, so units grown to fix it may be fixing the reader." That is a
dev read, not a confirmatory seed.

## 2. R1.22: a multi-turn problem labelled REACHES ANSWERS

**The gate (RC R1.22).** "**A reservoir-crediting arm counts only on a problem labelled REACHES ANSWERS.** So G9 needs
at least one multi-turn problem with that label before any reservoir-crediting arm can be read." And: "Any leg that
needs recurrence or a join to change a one-turn posed answer is NOT YET REACHABLE".

**What the label needs today.** RC R1.22: "On the three-turn problems (i.*, U, U_S) recurrence reaches the read lines;
whether it changes their answers is NOT YET MEASURED, since no learner solved them."

**What lifts it.** All of these, for at least one multi-turn problem:
1. A learner solves that problem under the reader adopted in section 1.
2. A dated census record, signed by C and D, labels that problem REACHES ANSWERS under that reader.
3. R-RECURRENT-VISIBLE has passed on that family (RC R1.19: "Three-turn families are VOID until the red passes
   there").
4. A dated G9 pre-data line names that problem as the one the reservoir-crediting arms read.

RC R1.22 fold 2 names the same exits: "It re-opens when the read-length row lands or when the three-turn answers are
re-read with a solved learner."

**What stays held after it lifts.**
- Growth legs on that problem. RC R1.20: "Until a unit source that reads history exists (or a two-turn c1d variant is
  adopted; in debate), A6, A7 and A8's in-pool wiring leg are NOT READ". The label does not lift R1.20.
- Join and leave legs. Joins are off (section 4). A join leg has nothing to read until a contrast adopts joins.
- Carried-state legs. RC R1.8: "no G9 sentence credits carried reservoir state." A REACHES label does not change RESET.

**What does not wait on it.** RC R1.22 fold 1: an arm that removes or swaps the whole pool (A1, A2, A3c) "stays
readable on one-turn problems, but its claim sentence credits the projection, not the recurrence." A5 (presized) is not
a reservoir-crediting arm (RC R1.20: "This line does not change A1, A2, A3c/A3a, A4 or A5"). These legs still wait on
section 1, like the whole campaign.

## 3. T117a: the withdrawn pilot gate

**The three places that still gate on T117a.** D2.8 section 7, item 7, as relayed (N10): "main line 370 and the re-cut
lines near 514 and 559 still gate on T117a." On this branch they are:
- RC line 370, section 6 item 1: "T117a ticked (the reservoir join bound into the live grower; it GATES the first
  pilot, launcher D-92)".
- RC line 514, R1.1: "G3's feed (`growth/feed_readout.py::join_fed_unit`, gated by T117a, section 6 item 1) grows THIS
  pool".
- RC line 559, R1.6: "RIW's state at freeze (N 256 vs 2048, N_IN 64 vs 700): named as a freeze dependency beside
  T117a".

**The dated line, carried here for all three places (from J31, written by the join-caller thread):**

> Dated 2026-12-11 (C+D joint ruling, register item ii; written by the join-caller thread, PR 31): T117a NOT bound:
> G9 pilots run with joins off (born 256 pool); if a contrast later adopts joins, G9 re-gates on
> G9_POOL_WIDTH_CHANGED first. Item 1's "T117a ticked ... GATES the first pilot, launcher D-92" is withdrawn: D-92
> need not wait on T117a. Each G9 pilot row records the pool's join count, which must be 0; a non-zero count refuses
> the row via G9_POOL_WIDTH_CHANGED. Reasons: the join stays unwired on the live path until a contrast exists
> (2026-12-05 11:33Z), and the join coin's retention cost is signed HARM
> (docs/handoff/join-dose/confirm/RESULT-1211.md).

It applies to lines 370, 514 and 559 alike. At line 514, "gated by T117a" now reads: not bound; join count 0. At line
559, RIW stays a freeze dependency; T117a is no longer beside it.

**What lifts it.** This line lifts T117a as a pilot gate once C and D confirm it. D2.8: "C+D confirm it against PR 31,
and PR 31's copy is then marked superseded."

**What stays held.**
- C and D's confirmation. Until then the older item 1 stands.
- Marking J31's copy superseded. That is PR 31's thread's edit, not this file's.
- The join-count-0 refusal is not built on `main`. `G9_POOL_WIDTH_CHANGED` appears on `main` only in design and
  review text, not in code (read 2026-12-14 with `git grep`). A red for it is owed before the pilot: a pilot row with
  one join must refuse by that name.
- Any join in G9. If a contrast later adopts joins, G9 re-gates on `G9_POOL_WIDTH_CHANGED` first, and the join-only
  items come back: R1.9 C1's grown-pool restore (section 6 item 22), R1.9 C6's zero-row rule, R1.10's widening
  refusals.

**Proposed for C and D (not ruled here).** With join count 0, section 6 item 22 (grown-pool restore) does not gate the
pilot. Restore of an ungrown pool is on `main`. A10 is then read as sleep only, not "sleep-plus-joins" (RC R1.12).

## 4. Joins-off pilots

**The line owed into the re-cut.** D2.8 section 6: "A dated line on the join branch's copy of the campaign draft says
\"G9 pilots run with joins off (born 256 pool)\" (pull request 31; Z9)." Section 3 above carries it.

**What it binds.** Every pilot row (P0), every dev block that sets budget B (RC R1.11), and the c1d dev check run on a
pool with join count 0, at N = 256. Each row records the count. A non-zero count refuses the row.

**What lifts joins-off.** A contrast that adopts joins. Under OD14 a join has its own first-live-use preconditions:
"a join needs the NOCOIN contrast read, at most 1,024 units, a loud refusal (with a red) where
`Brain._restore_reservoir` today boots a fresh pool on a refused record, and the join-wait starvation count". G9 runs
in scratch brains, so those are not G9's preconditions. But no G9 arm turns joins on before that contrast exists.

**What stays held.** N. RC R1.11: "G9 freezes at the N that the reservoir input-widening result (RIW) lands. Freezing
at N = 256 WITHOUT RIW's result stays the one owner value R1 adds". Joins-off fixes the pilot's pool at 256 units. It
does not settle the freeze N.

## 5. Retention endpoint

**The plan's note (PLAN, row G9, dated 2026-12-10, on `main` at 8b00e24a2).**
- "**Procedure.** The registered problems are taught to one scratch brain in a registered order, each solved or
  paused at its budget and followed by its sleep and save. After the last one a fresh process answers the FIRST
  problem again, with learning OFF, no regrowth and no new teaching."
- "**Reading.** That held-out score is reported for every arm, the presized growth-OFF arm included, beside (v)'s
  count. The engine-against-presized difference on it is a REPORTED contrast whose readings are written before data
  in the campaign pre-registration. It is not a G-R9 clause and it gates nothing".
- "No seed is read under this note before the campaign pre-registration carries it."

**Folded into the endpoints.** Added to RC section 3.1 as a reported endpoint, E-RET:
- **E-RET procedure.** As the plan's note says. The order of problems is registered with the problems (RC section 6
  item 4). The read happens once per arm per seed, at the end of the sequence. "S is unchanged."
- **E-RET scores.** The plan's folded lines (C and D, 2026-12-11, note N30): "The first problem is the headline, and
  every other problem's score is reported per arm." "Taught-item recall and held-out are reported separately ... with
  held-out as the headline." "held-out" only "where real held-out items exist (c1d, ac1d)"; otherwise "recall".
- **E-RET bound.** "The bound is the one (v) names, fixed in G9's pre-registration." G-R9 (v) stays a count red (RC
  section 3.1). E-RET adds a score. It adds no clause.
- **E-RET validity.** Two reds, both from the plan's note. (a) Pool: "The fresh process's pool must match the saved
  pool's size and params fingerprint, or that seed's read is VOID and named." (b) Learning OFF: "the reader's
  `state_mark` weights digest is not byte-equal before and after the read, in any arm." "The read uses a path that
  provably does not teach, because `Brain.respond` teaches."
- **E-RET readings, written before data.** Per arm: the first problem's held-out score and its paired difference
  from A0. A0 minus A5 is reported with its interval. It spends no alpha. It is not in the fixed sequence. It sets no
  MET and no NOT MET.

**What this does not lift.** The plan's note: "**Untouched.** R1.21's hold is untouched." E-RET waits on sections 1
and 2 like every other endpoint. Under RESET and joins off, the fresh process tests grown units, readout weights and
lake records. It does not test carried reservoir state (RC R1.8, R1.10 D2).

**What stays held.** "The row still owes its own pre-registration before any seed or run." This section is that text
in draft. It counts only once C and D confirm it.

## 6. The tie rule, the presized twin leg and the cost leg

**The rule (OD14, not on `main`).** "a tie means growth is not credited at that size. Its implementation stays as a
dev arm (P4d: a measured null never deletes an owner-drawn part), the presized twin is the incumbent at that size, and
one 10x retest on the unit axis is owed. A cost leg (G11) is required before any tie is read. Retiring growth outright
stays the owner's."

**Which G9 leg carries the presized twin.** Arm A5, "growth OFF at the engine's final size (presized)" (RC section
2.1), with its control "SC-012b's equal-count silencing". Its contrast is leg L2, "L2 A0 > A5, the named PRIMARY
contrast" (RC section 4.1b), which is G-R9 (i). A5's unit axis is "grown units" (RC section 4.3). The 4B run of A5 on
pilot seeds stays descriptive (RC R1.11).

**What "tie" means in G9 (proposed, pre-data).** At a powered stop, L2 does not cross, and A0 minus A5 is shown
equivalent to 0 by TOST at delta = 0.05 (one-sided alpha .05 each side). This copies the transport keep rule's form
(RC section 2.1). A non-crossing that is not shown equivalent is INCONCLUSIVE, not a tie.

**What a tie does in G9.** Growth is not credited at the measured N. A0's growth stays a dev arm. A5 is the incumbent
at that N. The 10x retest is A0 against A5 at ten times the grown units. Per RC section 4.1b, legs after L2 are NOT
TESTED. Nothing is deleted. Retiring growth is Luan's.

**Which G9 leg carries the cost leg.** None exists yet. This amendment names one: **leg C-COST, A0 against A5 at the
same final N, on the same seeds.** It reports cost per unit and per answer with plan row G11's instrument (T142). It
spends no alpha and is not in the fixed sequence. RC section 4.2 is a disclosure of run count. It is not this leg.

**What stays held.**
- G11 is not pre-registered. D2.8 row P16: "PARKED by the coordinator". So C-COST cannot be built or read yet.
- Under OD14, no tie can be read until C-COST reads. If L2 ends in a tie before then, its reading is HELD: recorded,
  not read, not credited either way.
- L2's MET reading (A0 beats A5) does not need C-COST under OD14's words. Whether C and D want C-COST before any L2
  reading is an open question (end of file).
- The retention contrast (A0 minus A5 on E-RET) stays reported. OD14 speaks of a tie "on learning". The plan's note
  says the retention contrast "gates nothing". This file does not apply the tie rule to E-RET. That is an open
  question.

**Other OD14 lines that bind G9.**
- First live uses: "Nothing here is built, run, pre-registered or switched on, and no live use follows from it." G9
  runs "in scratch brains (throwaway homes, never the live lake)" (PLAN, row G9). No G9 result is a live use. A MET G9
  switches nothing on. Each first live use after it proceeds "one at a time on both reviewers' recommendation and is
  reported to the owner after", under OD14's preconditions.
- Wiring: "The first slice has a dated waiver of decision C: plain random wiring, recorded as \"waived\", never
  \"met\"." And: "G-R4 (T2, T4) still decides decision C's parts". G9's L7 (G-R9 (vii), T4's task-score half) is one
  of those deciders. If the engine under test carries the waiver, L7's claim sentence says "waived".
- Reader: "Nothing live may bind both reader lines." G9 binds one reader, the one section 1 adopts.

## 7. Decision 2 and the retention reads

**The rule (PLAN, on `main` at 7e714fdbb).** "Saved answers are protected as an outcome rule, enforced by a trial on a
copy, not by barring units." "Every change that could move a saved answer is tried on a copy at sleep first. That
covers feeding, sleep plasticity, prune, join, re-teach and a correction's rule step." "If any saved answer outside
the change's own declared scope reads wrong afterwards, the change is refused and journaled." "Nothing here is built,
run or pre-registered."

**How it applies to E-RET.**
- The read itself is not a change. It runs with learning OFF, checked by the digest red (section 5). The trial does
  not apply to the read.
- The sleeps between problems are changes. Each one can move an earlier saved answer. Decision 2 applies there.
- Every arm runs the same guard state. Pre-data, the pre-registration states one of two: (a) the trial-on-copy guard
  is built and on in every arm; or (b) it is not built, and E-RET measures the unguarded engine and says so in its
  claim sentence.
- Under (a), refusals are counted per arm and per sleep, with their cost. This is decision 2's owed measurement:
  "how often trials refuse and what each costs."
- "Saved answer" follows decision 2's owed held read: "`read_held`, with recall and held-out named honestly". E-RET's
  recall/held-out split (section 5) uses the same words.
- Option (b) of the review stays unlicensed: "nothing barred and answers repaired after each sleep, is not licensed."
  No arm repairs answers after a sleep.

**What lifts this.** The guard and `read_held` are built on `main`, and the pre-registration picks (a). Or C and D
accept (b) with its claim sentence.

**What stays held.** OD14 lists "the decision-2 trial-on-copy guard wired, not dormant" as a precondition of every
first live use. G9 cannot satisfy that for live use. Its scratch read is evidence only.

---

## Open questions for reviewers C and D

1. Is T131 the readout row R1.21 names? Does a part B run on E.S1 as built by 2026-12-31 count as "decides", given
   R1.21's finding is about the rank-coded learner's tied features?
2. Section 3: confirm the dated line for lines 370, 514 and 559. Confirm that item 22 and R1.9 C6 drop out of the
   pilot gate while the join count is 0, and that A10 reads "sleep" only.
3. Section 6: confirm the tie definition (TOST at delta on L2). Must C-COST read before any L2 reading, or only before
   a tie? Does the tie rule reach the E-RET contrast?
4. Section 7: (a) or (b) for the guard state at freeze.
5. Which multi-turn problem is the first candidate for REACHES ANSWERS, and under which reader?
