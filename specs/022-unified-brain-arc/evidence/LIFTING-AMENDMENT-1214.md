# G9 re-cut: lifting amendment, dated 2026-12-14 (DRAFT, pre-data; UNCERTIFIED)

**Status.** Pre-data. No seed is claimed, read or spent. Nothing is frozen. Nothing was run to write this file. It is
UNCERTIFIED: reviewers C (records) and D (code) read it on 2026-12-14 and returned CONFIRM WITH FOLDS; their folds are applied below and await their confirmation. It is an amendment to `g9-campaign-prereg-DRAFT.md` (this folder),
re-cut R1 (R1.1 to R1.22). Earlier sections of that file are not edited. Where this file and an earlier line differ,
this file says so, and the earlier line stands until C and D confirm this one.

**Why it exists.** Engine design d2.8, row P18: "Reviewers C and D confirmed both lines on 2026-12-11, as relayed
(N10): \"The lifting amendment must address both.\"" The two lines are R1.21 and R1.22. Section 6 of d2.8 adds the
T117a line. The plan on `main` adds the retention read and decision 2. The plan on branch
`claude/project-thread-6o3uf8` (3c9d4b17d, not on `main`) adds the 2026-12-14 owner decisions.

**Base.** The re-cut's own 18 commits (PR 29, `claude/g9-recut-1205`, 1ddb96e40 to 20a6612ae) were re-applied onto
`origin/main` at 697c0961b. They applied without conflict. The only text difference from PR 29's head is main's
wording fix 727d2e6d0 in section 4.3 ("never deleted after a null result"). One later commit on this branch,
07e6139cc, re-words a confirmed fold (R1.22 fold 2: "deletion after a null result", so `null_scale_gate`'s
R-UNRECORDED stops reading a negated statement as a deletion). It is wording only; C and D are asked to acknowledge
it. Line numbers below are this branch's.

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

**Reader input and adoption line.** T131 (part B) is the reader input, not the lift. R1.21 lifts on the P9e
stage-1 adoption line (E.S1 against `label_margin_v1`; see `specs/022-unified-brain-arc/evidence/p9e-one-reader-one-growth/`
on branch `p9e-local`), not on a part B run alone.

**What lifts it.** All four, in order:
1. A dated line from the reader row adopting one reader by name and commit (OD14's stage 1). A part B that runs on
   E.S1 as built counts as a decision only if that line says E.S1 as built is adopted. A part B result alone is not
   an adoption.
2. A dated G9 amendment that re-pins R1.1 to R1.20 against that reader. It must restate R1.4's width rule, R1.17 to
   R1.19's recurrence legs and R1.18's widening law, or say in words that each is unchanged.
3. The c1d eligibility screen rerun under the adopted reader (RC R1.22: "The c1d eligibility screen is rerun under
   whichever reader R1.21's readout row adopts").
4. R1.21's diagnostic (drive share of the top lines; zeroing outside the last 32 ranks) is re-run under the adopted
   reader at G9's read length and recorded before the re-pin (item 2). Adoption also waits for P5b (OD14).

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
2. A dated census record, signed by C and D, labels that problem REACHES ANSWERS under that reader. The label's test
   (R1.19's form): a planted wiring-only change moves at least one answer of the solved learner at the probe turn,
   while the one-turn c1d null moves none.
3. R-RECURRENT-VISIBLE has passed on that family (RC R1.19: "Three-turn families are VOID until the red passes
   there").
4. A dated G9 pre-data line names that problem as the one the reservoir-crediting arms read.

**First candidate (recommended by this review round, for C and D to confirm).** i.S0C1 under the stage-1 adopted
reader, on the non-growth leg only (R1.20), after R-RECURRENT-VISIBLE passes on i.*. U is the fallback.

RC R1.22 fold 2 gives two alternative exits: "It re-opens when the read-length row lands or when the three-turn answers are
re-read with a solved learner." This amendment uses one of them, the stricter (three-turn answers re-read with a
solved learner, plus items 2 to 4). A read-length row landing alone does not lift it here.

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
  review text, not in code (read 2026-12-14 with `git grep`). PR 31 has a separate, reader-level refusal
  (`posed_problem.py:292,487,940`; `feed_readout.py:521,546`) that refuses an OPEN posed learner on another width. It
  does not cover a pool whose posed learners are all solved. Owed before the pilot: a pilot-row check
  `pool.n == pool.n0 == 256` (`n0` is recorded at birth, `recurrent_pool.py:737` on `main`) that raises
  `G9_POOL_WIDTH_CHANGED`, with a red that plants one join on a pool whose posed learners are all solved and must
  refuse by that name. PR 31's refusal does not stand in for it.
- Any join in G9. If a contrast later adopts joins, G9 re-gates on `G9_POOL_WIDTH_CHANGED` first, and the join-only
  items come back: R1.9 C1's grown-pool restore (section 6 item 22), R1.9 C6's zero-row rule, R1.10's widening
  refusals.

**Proposed for C and D (not ruled here).** With join count 0, section 6 item 22 (grown-pool restore) and R1.9 C6 drop
out of the pilot gate, and only once the `G9_POOL_WIDTH_CHANGED` red above exists. Restore of an ungrown pool is on
`main`. A10 reads sleep without joins, not "sleep-plus-joins" (RC R1.12). RC:134-136's growth limit stands: growth is
sleep-gated on the incumbent, so A10 also stops that growth, and a sleep-only claim is read against A5 as well.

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
  pool's size and params fingerprint, or that seed's read is VOID and named." At born 256 this passes vacuously,
because `Brain._restore_reservoir` (`brain.py:5698-5719`) rebuilds from seed on a refused record. So (a) also
requires that `Brain._reservoir_restore_note` (`brain.py:849`) is None (R1.9 C2). (b) Learning OFF: "the reader's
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

**What "tie" means in G9 (recommended by this review round, for C and D to confirm; pre-data).** At a powered stop
with G-a and L1 crossed, L2 does not cross and A0−A5 is shown equivalent to 0 by TOST at L2's registered delta
(section 6 item 4), one-sided .05 each side. This copies the transport keep rule's form (RC section 2.1). A
non-crossing that is not shown equivalent is INCONCLUSIVE, not a tie. If L2 is NOT TESTED there is no tie.

**The tie covers retention and cost.** The source question reads "ties the growing engine on learning, retention and
cost" (engine-design review 2026-12-10, line 294). So "a tie" = L2 shown equivalent AND E-RET's A0−A5 interval does not
favour A0 AND C-COST does not favour A0. E-RET and C-COST stay reported readings: no alpha, no MET. C-COST is collected
on every seed and read before any tie is read. It is not needed for an L2 MET.

**What a tie does in G9.** Growth is not credited at the measured N. A0's growth stays a dev arm. A5 is the incumbent
at that N. The 10x retest is A0 against A5 at ten times the grown units. Per RC section 4.1b, legs after L2 are NOT
TESTED. Nothing is deleted. Retiring growth is Luan's.

**Which G9 leg carries the cost leg.** None exists yet. This amendment names one: **leg C-COST, A0 against A5 at the
same final N, on the same seeds.** It reports cost per unit and per answer with plan row G11's instrument (T142). It
is collected on every seed. It spends no alpha and is not in the fixed sequence. RC section 4.2 is a disclosure of run count. It is not this leg.

**What stays held.**
- G11 is not pre-registered. D2.8 row P16: "PARKED by the coordinator". So C-COST cannot be built or read yet.
- Under OD14, no tie can be read until C-COST reads. If L2 ends in a tie before then, its reading is HELD: recorded,
  not read, not credited either way.
- L2's MET reading (A0 beats A5) does not need C-COST.
- The retention contrast (A0 minus A5 on E-RET) stays a reported reading. It enters only the tie's definition above;
  it gates no MET (the plan's note: it "gates nothing").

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
- Every arm runs the same guard state (recommended by this review round, for C and D to confirm): (a) the
  trial-on-copy guard is built and on in every arm. The only alternative is (b): a dated C+D waiver whose claim
  sentence says MET does not cover decision 2.
- Under (a), refusals are counted per arm and per sleep, with their cost. This is decision 2's owed measurement:
  "how often trials refuse and what each costs."
- "Saved answer" follows decision 2's owed held read: "`read_held`, with recall and held-out named honestly". E-RET's
  recall/held-out split (section 5) uses the same words.
- Option (b) of the review stays unlicensed: "nothing barred and answers repaired after each sleep, is not licensed."
  No arm repairs answers after a sleep.

**What lifts this.** The guard and `read_held` are built, and the pre-registration states (a). Or a dated C+D waiver
under (b), with its claim sentence.

## 8. Pre-freeze code dependencies, by branch

None of these is on `main` as a finished, gated piece. Each is re-read at freeze.
- `state_mark` and `read_held` (E-RET's learning-OFF red and decision 2's held read): PR 31 and the g10/estop branches.
- `join_in_transaction`: PR 31.
- `JOIN_GROWTH_LIMIT` and its pinning test: PR 31.
- `label_margin_v1` (stage-1 reader comparison): PR 23 / `land-g3`.
- `G9_POOL_WIDTH_CHANGED` pilot-row check and red: no code anywhere (section 3). Dated 2026-12-14: built on
  `claude/project-thread-edlo8b` (section "Built" below); `state_mark` is still owed.
- R-RECURRENT-VISIBLE: no code anywhere.

**What stays held.** OD14 lists "the decision-2 trial-on-copy guard wired, not dormant" as a precondition of every
first live use. G9 cannot satisfy that for live use. Its scratch read is evidence only.

---

## Open questions for reviewers C and D

Every answer below is recommended by this review round, for C and D to confirm. None is ruled here.

1. Is T131 the readout row R1.21 names? Recommended: T131 is the reader input; R1.21 lifts on the P9e stage-1 adoption
   line, never on a part B run alone, plus section 1 item 4's diagnostic re-run and P5b.
2. Section 3: confirm the dated line for lines 370, 514 and 559. Confirm that item 22 and R1.9 C6 drop out of the
   pilot gate while the join count is 0 (recommended: yes, only with the `G9_POOL_WIDTH_CHANGED` red), and that A10
   reads sleep without joins (recommended: yes; RC:134-136's growth limit stands).
3. Section 6: recommended: TOST at L2's registered delta after G-a and L1 cross; C-COST read before any tie, not before
   an L2 MET; the tie covers E-RET and C-COST as reported readings.
4. Section 7: recommended (a); (b) only by a dated C+D waiver whose claim sentence says MET does not cover decision 2.
5. Recommended: i.S0C1 under the stage-1 adopted reader, non-growth leg only, after R-RECURRENT-VISIBLE passes on i.*;
   U the fallback.

## Review response (2026-12-14)

Lenses C (records) and D (code) returned CONFIRM WITH FOLDS. Every fold was checked against its source before folding
(RC:134-136; RC R1.22 fold 2 at line 850; the review question at `engine-design-review-2026-12-10.md:294`;
`brain.py:849` and `:5698-5719` and `recurrent_pool.py:737` on `main`). All were folded; none was declined.

## Built, 2026-12-14 (branch `claude/project-thread-edlo8b`; UNCERTIFIED, pre-data, no seed read)

`src/snn_data_lake/instruments/g9_recut_run.py`, tests `tests/test_g9_recut_run.py`. It builds the section 3 red and
section 5's two validity reds, plus the E-RET procedure as a driver. It builds no arm and reads no seed.

- **`G9_POOL_WIDTH_CHANGED` (section 3, owed).** `pool_width_row(pool)` records `{n, n0, joins}` and refuses unless
  `n == n0 == 256`. The red plants one real join on the brain's own pool after its one posed learner is marked SOLVED
  and must refuse by that name. The driver writes the width row at birth and after every sleep, and in the fresh process.
- **E-RET (a), pool.** `eret_pool_void(saved, brain)`: VOID and named unless `Brain._reservoir_restore_note` is None
  and the fresh pool's size and params fingerprint equal the saved ones. A first boot (pool built from the seed) is VOID.
- **E-RET (b), learning OFF.** The read runs between two learning digests: the reservoir's size and params
  fingerprint, every posed learner's `state_dict`, its return-port weights and the chat learner's weights. A move refuses `E_RET_TAUGHT`. Two reds swap the read for one
  that teaches through `learn_part_d_episode`, and for one that moves a return-port weight; both must refuse. Each
  read journals a durable `posed_problem` read event in the scratch home; it moves no weight.
- **Booted state (R1.8: a candidate adopted after the restart is regrowth).** Before its read the fresh process
  compares the learning digest and every posed actor's own pool (`n`, `n0`, params fingerprint) with the values the
  parent saved after its last save; a difference is VOID as `E_RET_VOID_STATE`. A latched R2 fault at boot is VOID as
  `E_RET_VOID_R2`. `state_mark` (PR 31) is not on this branch; this digest stands in for it until
  `state_mark` lands, and is re-read at freeze (section 8).
- **Procedure.** `run_row(order, arm, seed=0)`: one scratch brain; for each problem in the registered order,
  `arm.teach`, `arm.sleep`, then the brain's save (close's flush sequence without the close; the chat checkpoint and
  the reservoir record must write, posed actors come back from the journal at boot), then the width row of the
  reservoir and of every posed actor's pool. After the last, a child process boots the same scratch home and reads
  every problem once in the registered order, learning OFF; the FIRST is the headline. A read on another seed than
  the actor was taught on refuses `G9_SEED_MISMATCH`.
- **Split.** c1d and ac1d read `future`; the rest read `validation` over the taught items ("recall"). `future` is
  shared with A14's retention sets (`growth_loop.py` binds them for every older task), so under an arm that runs
  A14's select it is NOT held-out; until a dedicated E-RET split is registered, those reads are labelled recall.
- **Seeds.** Only make_brain's nondeciding fixture seed 0; anything else refuses `G9_SEED_UNREGISTERED`. The freeze adds
  seed blocks by a dated line. The tests' constructed arm admits its units with the existing fixture's admission seed
  9000 (`tests/test_g9_posed_actor.py`), inside 9000-9999: the integrator's G9 carve (R1.9 C4) leaves 9000 out.

Not built: the arms (`arm.teach`/`arm.sleep`, prereg section 6 item 1), decision 2's trial-on-copy guard (section 7),
R-RECURRENT-VISIBLE, C-COST, a dedicated E-RET split for the combos, the rewirer's state in the digest.

Review, 2026-12-14: lenses C (records) and D (code as built) returned CONFIRM WITH FOLDS on 8594800. Folded: booted
state check (C1, D1), split wording (C2), every problem read in order (C3), close's flush sequence (C4), exact digest
form (C5), reservoir in the digest (C6), section 8 dated line (C7), seed 9000 disclosure and a planted seed outside
9000-9999 (C8), seed mismatch refusal (D2), a fresh-process VOID test (D3), fixed child module name (D4), named
timeout (D5), R2 fault VOID (D6), save docstring (D7), a planted return-port move (D8). Declined: none. Owed: a
registered E-RET split; `state_mark` in place of this digest at freeze.

## Owed items closed, 2026-12-14 (branch `claude/g9-eret-owed-1214` off 15ee3f67; UNCERTIFIED, pre-data)

These lines supersede the "Built" section's `state_mark` and "Split" lines, and section 8's "`state_mark` is still owed".

- **`state_mark`.** `OwnedPartDReader.state_mark` is ported from PR 31 (`claude/project-thread-a4e6s9`) into
  `readout/posed_problem.py`, with the line that binds `reader.return_port` to the actor's port. Its content is
  `[learner._snapshot(), solved stamp, return-port weights]`; this slice has no solved stamp, so that slot is None
  until PR 31 lands (that landing will conflict on these lines; keep PR 31's version). E-RET's learning digest is now
  each posed reader's `state_mark`, the chat learner's weights and the reservoir's size and params. Editing
  `posed_problem.py` changes its own source receipt, so posed checkpoints saved by an earlier build are refused at
  boot, as for any edit to that file.
- **Held-out set for c1d and ac1d.** No separate set can be carved: G2 partitions the 16 combos 8/2/3/3 into
  teach/validation/future/future_d (`delayed_cue.SPLIT_SIZES`, "counts only go up"), and `future_d` is G6(d)'s
  learner-free set. The "Built" section's claim that `future` is not held-out under A14 is withdrawn after reading
  `joint_mask_search.RetentionSets.for_problem`: A14 SELECTS on `validation`; `future` is its one-shot FINAL judge
  (refused on the Brain-bound adapter as `G9_RETENTION_FINAL_UNRECORDED`). Teaching never draws `future`, and E-RET's
  read moves no weight (`learning_off`). So E-RET reads `future` on the combos, labelled held-out, and the driver
  re-checks per seed that `future` is disjoint from teach and validation (`G9_ERET_NOT_HELD_OUT`, red planted).
  A14's final judge and E-RET each read `future` once; neither teaches, so neither spends the other's held-out status.

Review, 2026-12-14: lenses C and D returned CONFIRM WITH FOLDS on 24c65bd61 (C agrees its earlier A14 fold was wrong).
Folded: the disjointness red is a guard against an edited partition, true by construction today (C2, D4); when A14's
durable final-consumption record is built it is keyed to A14's judgment only, and E-RET's learning-OFF read neither
counts as that consumption nor is blocked by it (C3); H and E were chosen on DEV_SEEDS 8000-8003's `future`
(`taught_campaign.dev_measurement`), never on a G9 seed, so held-out status is per seed (C4); a clean c1d read runs
through `learning_off` as held-out, and a clean read leaves `state_mark` unchanged (D1, D2); docstrings (C1, D3).
Declined: D5 (`self.return_port = None` in the reader's constructor): it widens the conflict with PR 31, whose version
is kept at that landing. Noted (D): a scratch home must not cross branches, since every edit to `posed_problem.py`
changes its source receipt.

## Arms built, 2026-12-16 (branch `claude/project-thread-c0iryu`, stacked on PR 89's head bf01e2b4; UNCERTIFIED, pre-data)

Stacked on the held batch because the real posed loop (`Grower.pose_taught`, `Grower.run`, the bound
`CanonicalGrowthAdapter` passing `require_ready`) exists only there; on `main` the adapter still refuses
`G9_A_UNREADY`. No seed is read; nothing here is a counted run.

`src/snn_data_lake/instruments/g9_arms.py`, tests `tests/test_g9_arms.py`. `G9Arm(arm_id, pose=, sleep_ticks=)`
supplies `run_row`'s `arm.teach` and `arm.sleep`:
- **teach**: `brain.grower.pose_taught(...)` then `brain.grower.run(pid)` (solved, or paused at its budget).
  Growth and attempts are the loop's own; a counted pose passes diagnosis=False (gate 10). The pose values
  (factory, schedule, projections, unit arm, k, admission, loop options, `held=`) are the pre-registration's
  (section 6 item 4), per arm, and come in as `pose(brain, problem, arm_id)`; none is picked in code. Each
  taught row records the posed unit arm, k, batch, budget values and whether `held=` was passed.
- **sleep**: `sleep_ticks` real `Brain.tick` calls at phase 0.75 then one at 0.25 (`engine.brain._force`), after
  one settling wake tick if the brain is asleep, so every sleep is entered. Every arm's sleep is forced by the
  clock phase: no arm sleeps on its own circadian schedule, and "A0 as built" means as built under a forced
  sleep. `sleep_ticks` (S) is the pre-registration's. A sleep-path fault the brain swallows (`_sleep_faults`)
  refuses `G9_SLEEP_FAULTED`; `NORD_SELFMOD=1` refuses `G9_SELFMOD_ON`.
- **RC:134-136 answered for the built G3.** Posed growth runs in `Grower.run`, never at sleep; the posed actors
  are not touched by a sleep tick (`consolidate_posed` is dormant). So A10 stops only the percept grower's
  growth in `_sleep_tick`, not posed growth. Under A10 the forced-night ticks run as wake ticks.
- **Built**: A0 (the engine as built; it is neither A0c nor A0a, since no transport-form switch exists on the
  posed path, and it is not the registered reference until item 14a is ruled), A7 (A0 posed with
  `unit_arm="SINGLE"`; built, NOT READ under R1.20), A10 (`gate_from(brain, False)`, reused) and A10T (A10's
  transparency twin: the same harness passing the clock's own gate through; A0 and A10T differ only by the
  harness).
- **Reds**: A10 sleeping refuses `G9_A10_SLEPT`; A0/A10T entering no sleep refuses `G9_SLEEP_DID_NOT_RUN`
  (positive control). The count is of tick-mode edges, which equal `_enter_sleep` calls (`Brain.tick`); "over
  the run" is the sum of the `slept` rows, valid because teaching never ticks the brain. A7 posed with a batch
  other than 1 refuses `G9_A7_NOT_SINGLE`; a reference pose already single refuses `G9_A7_SAME_AS_A0`. Every
  other plan arm (A0c, A0a, A1, A2, A3c, A3a, A4, A5, A6, A8-imp, A8-rand, A9, A0-shuf, A11, A11's planted
  twin, the O3 shams) refuses `G9_ARM_UNBUILT` naming what it lacks.
- **Seed**: `run_row` now also accepts 9900, the first of `growth_campaign.RED_SEEDS` (9900-9999, "constructed
  reds and fixtures", never confirmatory), inside R1.9 C4's 9000-9999: the canonical adapter refuses seeds
  outside that block, so seed 0 cannot host a real arm.

Findings for the pre-registration (not ruled here):
1. **A7's pose differs from A0's.** At batch 1 the lifetime births are 3 x 1 x 52 = 156 units, against A0's
   3 x 9 x floor(52/9) = 135 at batch 9, so A0's projection table refuses under A7
   (`G9_PROJECTION_TABLE_SHORT`); and A7 makes up to 52 attempts per budget, each teaching one schedule epoch,
   so it needs a longer schedule. Plan 2.1 asks for A7 "at the same unit budget": an equal-unit cap is owed
   with B (section 2), still unregistered; until B is registered no arm idles to B.
2. **A second problem in one order.** Once the first problem has solved with positive spend, the next one's
   budget is scaled by beta and refuses on G3's unset BETA. The adapter accepts ii.xor, ii.twin and c1d
   (`CANONICAL_PROBLEMS`); ii.xor is C16-REFUSED, unread in G3. So E-RET over an order of two or more problems
   waits on G3's beta amendment.
3. **Guard state.** Decision 2's trial-on-copy guard (section 7 (a)) is on only when the pose passes `held=`
   for the earlier problems. The arms pass it through and record it; a row whose arms differ in it is not
   comparable.

**What still blocks the first counted G9 run** (none is lifted by this build):
- This amendment is unconfirmed by C and D as a whole; the R1.21 (reader adoption) and R1.22 (REACHES ANSWERS)
  holds stand.
- Item 4's values are unregistered: B, S, the per-arm pose values, the problem order, the splits.
- Item 12's seed blocks are unclaimed on the board.
- Section 7's guard state, (a) or (b), is unregistered.
- A5 is unbuilt, so E-RET's A0 minus A5 reading and L2 cannot run; C-COST is unbuilt; most other arms are
  unbuilt (list above); item 14a (transport form) is unruled.
- G3's BETA is unset (finding 2), and ii.xor is C16-REFUSED.
- The held batch (PR 89, bf01e2b4) is not on `main`, and this branch is stacked on it.

Review, 2026-12-16: lens C (design) CONFIRM WITH FOLDS; lens D (code as built) CHALLENGE on one red
(`tests/test_g8_move_gate.py` pinned 388 REGIONS-only rows; g9_arms is the 389th). All folds applied:
C1 finding 2 corrected (beta fires on a positive solve; c1d accepted; ii.xor C16-REFUSED), C2 unit budget,
C3 gate 10, C4 forced sleep and edge count, RC:134-136, C5 A0 not the reference, A11-planted, O3 per path,
C6 RED_SEEDS cited, C7 blocker list, C8 `held` recorded; D1 move-gate pin, D2 the pose takes the arm id,
D3 `G9_SLEEP_FAULTED`, D4 records reset per brain, D5 two planted self-check cases, D6 `G9_SELFMOD_ON`,
D7 stale seed comment. Declined: none.

## C+D confirmation round, 2026-12-17 (pre-data; lenses run as Opus subagents at 18667807a)

**Verdict on the amendment as a whole: C CONFIRM WITH FOLDS; D CHALLENGE on stale code lines only.** Per question:
Q1 CONFIRM; Q2, Q3, Q4, Q5 CONFIRM WITH FOLDS; the 12-14 and 12-16 built sections CONFIRM. The folds below
supersede the earlier lines they name; earlier text is kept as written.

- **Stale since PR 89 landed (main 55c5cf4a).** OD14 is on `main` (PLAN:2268-2314, 52bb4a5f1): the "not on main"
  citations in the header, section 1 and section 6 now read "on main". "The held batch is not on main" and "on
  main the adapter refuses G9_A_UNREADY" (Arms built, 12-16) are withdrawn: PR 117 is now based on `main`.
- **`state_mark`'s solved slot** is no longer None: it carries `reader.solved` (`posed_problem.py:508-517`,
  `LINE_SET_OPS = ("solved",)`). Section 8's "PR 31" attributions for `state_mark`, `read_held`,
  `join_in_transaction` and `JOIN_GROWTH_LIMIT` read "on main".
- **Line numbers.** RC lines cited as 370/514/559/817 have moved (514 -> 516, 559 -> 561, 817 -> 819); cite R1.x
  anchors. RC now carries the T117a line; PLAN:2163's "still owed on the G9 owner's copy" is satisfied by it.
- **Q2, RC:134-136.** Posed growth runs in `Grower.run` and is not sleep-gated, so limit (1) binds the percept
  grower only.
- **Q3, tie rule.** E-RET's interval is two-sided 90% (matching TOST at .05 per side). C-COST needs a registered
  metric and direction before "does not favour A0" can be read. If L2 is shown equivalent but E-RET or C-COST
  favours A0, it is not a tie: L2 reads NOT MET if powered, and the owner is told. A5 cannot run yet (the loop
  pauses unattempted when growth is off).
- **Q4 / section 7, decision 2.** `trial_on_copy` is on main but wired for join and leave only (sleep plasticity,
  prune, consolidate and re-teach are unwired, `feed_readout.py:546-556`). The grower's `held=` trial is G3's
  grow-time guard, not decision 2's; the Arms-built finding 3 conflated them and is corrected here. Under joins
  off with `consolidate_posed` dormant, a sleep cannot move a posed answer: now a red, not an assertion
  (`G9_SLEEP_MOVED_POSED`, every `arm.sleep`). Guard state (a) for the sleeps' other effects (chat learner,
  rewirer, attractor prune) cannot be met today; they do not touch posed answers, which E-RET reads.
- **Q5.** The REACHES label lifts no leg today (joins off; RESET; the in-pool A8 leg NOT READ under R1.20; A1, A2,
  A3c credit the projection only) and i.S0C1 is not canonical (`CANONICAL_PROBLEMS`).
- **12-14 owed-closed section.** `future` is also read by E1 (TEST at the end of B): E1, A14's final judge and
  E-RET each read it once and none teaches.

Item 4 values for the built arms: `g9-item4-values-DRAFT-1217.md` (r1). Built with this round (12-17): the arm draws
up to k_max budgets by `new_teaching` before each re-run, records per-budget state, spend and attempts, refuses a
pose with no registered `epochs`, and refuses a sleep that moves a posed learner.

**A5 and C-COST built, 2026-12-17 (dated line; C+D CONFIRM WITH FOLDS, folded).** A5 = `GrowthLoop(presize=N)` +
arm `A5` in `g9_arms.py` (N = A0's kept units on the same seed and problem; values draft V4). C-COST is now
COLLECTED on every row (values draft V5), superseding section 6's "cannot be built"; it is still not READ until
its metric and direction (proposed in V5) are confirmed, so the HELD tie rule above stands. Unbuilt: A5's SC-012b
silencing control; no route for R1.11's descriptive 4B A5 run.

**A5's control built, 2026-12-21 (dated line; C ruled, D CONFIRM WITH FOLDS, folded).** SC-012b's equal-count
silencing is read cross-arm in the fresh process (A0's kept grown units vs A5's presized units, all N silenced,
`g9_recut_run.sc012b`), a REPORTED contrast that gates nothing; values draft V6 carries its pre-data reading.
