# Posed readers: the P2 benchmark, pre-registration (T131, 2026-12-25)

**Read Amendment 1 at the end first: after the practice it changes the seed count, the rule for c1d and the judge file. SIGNED by A and B at
21b0bb90ef42486c92c59f14473843d9652a9717; the pin line is at the end.**

Status: SIGNED by A and B, 2026-12-25 (02:35Z and 02:37Z), at 9d338a7232a18c5bbb488b13db7176782eb5aa9d. Since that commit only this line and the
dated section "After the signature" at the end were added; the rest of this paragraph is as signed. DRAFT r3, with the five changes A and B asked for on 2026-12-25 and their edits to r2, 2cf8b3e34 (their joint yes to the design is on r1,
17de316c8; review text `reviews-b/REVIEW-B-PR196-reader-benchmark-1225.md` in the project folder). No seed is claimed or
drawn and nothing has run. It pays the line "Owed by 2026-12-31" in `ONLINE-RIDGE-READ-R1-DESIGN-1221.md` ("E.S1's P2 fate
on the posed path").
What a signature freezes: the readers, problems, budget rule, controls, decision rule and sample size below, and
`posed-reader-benchmark-1225/judge.py.txt` (sha256
ec9cc9edcb7b458b8b249fa0dcafc3c0633dbcb3a314bad3e8576b90d63c6b3c), which holds the rules as code.
What comes later, in one dated pin line before any fresh seed is drawn: the sha256 of PIN.json, which holds the seed list, each
problem's budget as the practice rule set it, the source tree, the Python, and the hashes of the driver, runner and judge.
The pin line may change no rule. The driver is NOT written yet (section 6).

## 1. The question
P2 lets one reader survive on the posed path. Four kinds are in the tree. Which one stays, and may the others go?
The job they share: answer a posed problem from the brain's own reservoir after a fixed number of labelled teaches.

## 2. The readers, and exactly which form of each is compared

| Name here | Class, and what it reads | How it is taught in this benchmark |
|---|---|---|
| R, rule form (`R.rule`) | the incumbent rank reader; no `reader_code` | `label_margin_v1` + `ratchet_v1` band + registered teach cap, arm RSTDP_D |
| R, reward form (`R.reward`) | the same reader | no `reader_teach`, no band: the scalar reward of arm RSTDP_BRAIN |
| `event.v1/raw` | EventCodeLearner: which of 256 units fired in one tick | as `R.rule` |
| `event.v2/ticks4` | Tick4CodeLearner: the same over four ticks, 1,024 lines | as `R.rule` |
| `event.v3/vrls` | VrlsLearner: the 256 membrane values, online ridge | its own rule on every labelled teach, arm RSTDP_D (it refuses the others, `VRLS_BIND`) |

- **No live home can bind any of them today** (checked at main ff35cfead). A new live bind must carry
  `label_margin_v1` and the band (`READER_RULE_LIVE`, `READER_BAND_LIVE`), and the same door refuses
  `label_margin_v1` while it is dormant (`READER_RULE_DORMANT`) and every `reader_code` (`READER_CODE_LIVE`). The
  tests that pin this pass: `tests/test_g9live_apply.py`, `tests/test_posed_reader_rule.py`.
- So `R.rule` is the form the door is built to take first, and it is R's judged form. `R.reward` could not be bound
  on a live home even after the rule wakes. It runs because G5 never tested it (PR 195, "For whoever chooses the live
  reader"), and R's code serves both forms: **R is credited with a seed if either form solves it, and wins only on its
  rule form.** So R goes only if the winner covers both.
- RSTDP_D or RSTDP_BRAIN makes no difference under `label_margin_v1`: G5's two R arms gave the same score on all 16
  seeds of its block, on both cells.
- `event.v2/ticks2` is not an arm. It was NOT RELEASED on 2026-12-15 (seeds 50452-50459), P2 cannot keep an unreleased form, and
  ticks4 reads the same two ticks and two more. It leaves with the landing this benchmark licenses. It is the one exception to
  "every loser must have been shown covered" (section 7): its reason is its own failed release check, not this benchmark.
  If no landing has come by 2027-02-28, it is decided then on its own.
- The pool is the brain's own, 256 units, slow-leak mask off, no joined and no grown units. A result says nothing
  about a masked, joined or wider pool.

## 3. The problems
Seven of the eleven problems the old skeleton names, plus the delayed cue i.S1C0.f16. p and q are features of the last turn, c is a
cue in an earlier turn.

| Problem | Needs | Held texts | Already known (practice or spent seeds) |
|---|---|---|---|
| i.S0C0 | p | 8, all taught | `R.rule` solves 6 of 8 seeds at this budget |
| i.S0C1 | p xor q | 8, all taught | `R.rule` 1 of 8 |
| c1d | first word xor second word, past two distractors | 12, none taught (new distractor pairs) | no posed row |
| i.S1C0 | c | 8, all taught | `R.rule` 4 of 8 |
| i.S1C1 | c xor p | 8, all taught | `R.rule` 0 of 8 |
| i.S1C0.f16 | c, 16 filler turns earlier | 32, none taught | at 240 teaches: vrls 16 of 16, all others 0 of 16 |
| ii.twin | word order, separable | 4, all taught | ticks4 45 of 45, event.v1/raw 40 of 45, `R.rule` 2 of 16 |
| ii.xor | word order, xor | 4, all taught | ticks4 45 of 45, event.v1/raw 20 of 29 (one tick can tell the texts apart in 69% of reservoirs) |

Left out, with the reason: U and U_S have no rule to solve; ac1d is c1d's easier form (first word only); aii repeats
ii.twin with other words; i.S1C0.f64 is out of reach of every reader while the mask is off (vrls 0.613); compose problems
bind only as composites, which every coded reader refuses.

**Bar 5 of the old skeleton (one reader over three label sets) is dropped.** On the posed path each problem has its own
learner, so no two problems share lines, and G2(ii) measured that holding by separation. Every event-code arm failed
that bar on block 50070. It comes back the day a posed reader is shared.

## 4. One job
One seed, one arm, one problem: a throwaway home, `make_brain(seed)`, the arm bound through `bind_part_d_reader`, then
the problem's budget of teaches in registered stream order through `learn_part_d_episode`, then one held read of the "future" split.
- **Budget: 1,600 teaches or the problem's registered cap, by the practice rule, fixed now.** 1,600 is the smallest cap (ii); the
  caps are 12,800 for c1d and 3,200 for each i. problem. The practice (section 6) reads every job at both. A problem on which any arm
  solves at least 2 more of the 8 practice seeds at its cap is judged at its cap, for every arm. The rest stay at 1,600.
- Within a problem every arm gets the same teaches, so a reader that learns slower scores lower. That is part of the comparison.
- In the block: no early stop, no choice of epoch, no second read.
- **Solved** = at least 0.95 of the held probes right. Reads are deterministic, so this means every distinct text right,
  or at most one of 32 at f16. It keeps the skeleton's 0.05 margin as the distance from perfect.
- **A percept in which no unit fired** is refused by the event readers. That is the reader's own failure, so the driver writes a
  row with 0 correct and the reason. It counts as not solved and is printed.
- **A job the machine killed before it printed a row** (no exit code, or SIGKILL or SIGTERM) is run again from the start and listed in
  RERUN.txt, which the judge prints. The runner enforces this, because the judge can't see the signal. A crash signal (a segmentation
  fault, an abort) is the job's own error, and a job that ends by itself with an error is VOID, never re-run. A job killed twice stops the
  run and comes to A and B, because it may be running out of memory.
- The driver asserts the number of held probes: 32 for the i. problems, 48 for c1d, 16 for the ii. problems.
- The held scores themselves are reported per arm and problem, and decide nothing.

**Control for every arm: shuffled labels.** On i.S1C0 and c1d, for the block's first 8 seeds, the labels are re-dealt over
the teaches. A sound arm solves almost none. More than 2 of 16 solved means the job leaks the answer: VOID.

## 5. The decision rule (as coded)
For two readers X and Y on one problem, count the seeds where Y solves it and X does not. Let b be the chance of that.
- **X is no worse than Y** on the problem: the count is low enough to show b < 0.25 (at most 4 of 48).
  How loose that is: a reader that really loses 10% of seeds passes one problem 47% of the time, 15% passes 13%, 20% passes 2.5%.
  4 of 48 has a plain 95% upper bound of 18%; the 25% is after the correction for 12 pairs. **Dated departure (2026-12-25):** this is
  looser than the skeleton's 0.05 margin on the held score. So every pair's count is printed with its 95% upper bound.
- **X is worse than Y** on the problem: the count is high enough to show b > 0.25 (at least 23 of 48).
- **X retires Y**: X is no worse than Y on all eight problems, and Y is worse than X on at least one, or X stands
  earlier in the tie order. The tie order, named now: R, event.v1/raw, ticks4, vrls (the incumbent, then the smaller state).

Checked in this order; the first that holds is the verdict:

| Verdict | When | What follows |
|---|---|---|
| VOID | a row missing, doubled, unregistered, out of range or at another budget; a job's exit code missing or not 0; an unclean tree; another source tree, Python, numpy, pool host, driver, runner or judge than pinned; a canary file that moved, before or after; the shuffled control fires | nothing is read; A and B rule on a re-run |
| NOT INFORMATIVE | in one of the three groups (answer in the last turn, needs an earlier turn, word order) no reader solves any problem on half the seeds | nothing is deleted |
| ADOPT X | X retires every other reader, and each is worse than X somewhere | section 7; X can be any of the four, and vrls can be a loser |
| TIE X | X retires every other reader, at least one only by the tie order | as ADOPT |
| MERGE X + Z | neither retires the other, each is worse somewhere, and together they are no worse than every reader | build ONE reader of both inputs, with its own pre-registration against both parents; nothing is deleted before that passes |
| INCONCLUSIVE | anything else | the counts and the smallest visible b are reported (P8 item 4); no deletion; A and B choose a larger block or a re-date |

MERGE is a live outcome: until now vrls is the only reader that carried a cue over 16 turns, and nobody has read word order
with it. If it cannot, the pair is ticks4 + vrls: one ridge over the four tick masks and z(v), 1,280 lines. Its state would
be about 25 times that of vrls today, so that text must open with the cost.

**A problem nobody solves counts as covered**, so a verdict could rest on few problems. The judge therefore prints every arm's
solved count per problem, and nothing is claimed about a problem the winner solves on fewer than half the seeds.

**The rule can go red.** `judge.py.txt --selftest` plants eight made-up blocks and reaches ADOPT for vrls, ticks4 and R, a
TIE, MERGE, INCONCLUSIVE and NOT INFORMATIVE; in the eighth only R's reward form solves a problem, and R is not retired.
Ten planted faults read VOID: a practice seed in the block, the wrong tree, a changed driver, a non-zero and a missing exit code, a moved canary, a lost row, a
doubled row, a wrong budget and a leaking shuffled control. A planted practice moves c1d alone to its cap.

## Sample size (P1)
- **Endpoint and SD.** The endpoint is solved or not per seed, so its SD follows from the rate. Measured: ticks4 missed 0
  of 45 seeds on each ii problem and vrls 0 of 24 on f16, so SD 0 in those rows. That is a ceiling, not a resolution, so it is not used.
  Used instead: a miss rate of 4%, about the 95% upper bound for 0 of 69 (4.2%), which is SD 0.20 per seed.
- **Effect.** b = 0.25: a reader that loses one seed in four is not a replacement. This is a chosen number; A and B
  accept or change it by signing. The "no worse" margin is that number:

margin: 0.25 (share of seeds that Y solves and X does not)

- **Multiplicity.** 0.05 over the 12 ordered pairs of readers = 0.0042 a pair. "No worse" needs all eight problems at that
  level, which needs no further correction; "worse" on any one problem is tested at 0.0042 / 8.
- **Target: 48 seeds**, exact binomial, by simulation (`--sim`, 20,000 made-up blocks a line, `sim-stdout.txt`):

| If the truth is | 40 seeds | **48 seeds** | 56 seeds |
|---|---|---|---|
| vrls misses 4% on all eight, the others as measured or guessed: ADOPT | 0.37 | **0.87** | 0.93 |
| the same at 3% / 5% | 0.60 / 0.19 | **0.96 / 0.72** | 0.98 / 0.82 |
| vrls and ticks4 both miss 3% on all eight: TIE | 0.39 | **0.90** | 0.96 |
| vrls cannot do ii.xor, the rest at 3%: MERGE | 0.97 | **1.00** | 1.00 |
| vrls does ii.xor on half the seeds: MERGE (else INCONCLUSIVE) | 0.37 | **0.62** | 0.69 |
| vrls really loses 25% of ii.xor: ticks4 wrongly retired | 0.001 | **0.003** | 0.002 |

- **One-shot, because no arm can stop early while every pair still needs all eight problems.** So there is no interim
  look, no spending function and no futility stop. 48 is also the cap: no seed is added after the read.
- Weak spots: a reader that misses 10% of seeds mostly reads INCONCLUSIVE (0.94). The simulation draws seeds and
  problems independently, and most of its rates are guesses: vrls has a posed result on one of the eight problems. The false-retire
  bound does not lean on them; the power does. So the power is computed again from the practice, before any seed is claimed:
  `--practice` puts each arm's practice rates in. The problems an arm solves on 7 or 8 of the 8 seeds share one pooled rate, so that one
  chance miss does not read as 0.875; the others keep their own; every rate is kept between 0.03 and 0.97, because 8 seeds can't
  show 1.00 or 0. **If no single verdict among ADOPT, TIE and MERGE reaches 0.80 at 48 seeds, the plan goes back to A and B and no
  fresh seed is claimed.**
- **How far to trust that check** (three separate simulations, A's, B's and the author's, 150 to 300 practices a case, with the guessed rates for
  the other arms). If vrls truly solves 97% on all eight problems the check says "claim" 71 to 72% of the time (the block's real power is
  0.96); at 96%, 55 to 58% (0.87). So a "no" is weak evidence: A and B then look at the rows and do not drop the plan by default. It
  says "claim" 4 to 8% of the time if vrls is at 90% on all, and 2 to 8% if it is at 50% on c1d. Its weak spot is one single weaker problem: at
  85% on ii.xor only, it says "claim" 34 to 41% of the time and the real power is 0.15. The cost there is a spent block that reads INCONCLUSIVE,
  never a wrong deletion, because the block's own rule does not change.

## 6. Before a seed is drawn
1. A and B sign this text. If they cannot by 2026-12-31, they re-date the owed line; the signature is not rushed.
2. The driver and runner are written: G5's `llp.py.txt` (PR 195) cut down to its unmasked arm without the restart, with the five arms and
   both budgets. C and D read them. One job per arm on fixture seed 3 shows that every arm binds, and times it.
3. **Practice: all five arms on all eight problems, on the exposed seeds 261003-261010** (320 jobs, read at 1,600 teaches and at the cap).
   It sets each problem's budget and the power, both by the rules above. It changes no bar, arm or problem, and is never evidence.
   A and B get the rows with the rerun simulation.
4. **Canary:** G5's own runner, unedited, repeats its committed rows for seed 261003 on t4.xor, R_D.twin, ev1.f16 and vrls.f16,
   before and after the practice and the block. A file that is not byte-identical means the tree or the machine changed: VOID.
5. The coordinator gets the seed count and the measured cost, then claims the block on the board. The pin line goes in.

**Cost.** The block needs 48 fresh seeds and 2,000 jobs (5 arms x 8 problems x 48, plus 80 shuffled). G5's practice bounds R at about 85 s for
1,600 teaches (from its commit times, taking four jobs at a time), so about 12 hours at four at a time if all arms ran like R, and
about twice that if c1d moves to its cap. The practice needs no fresh seed; by the same bound it takes about 5 hours. The coded readers are
unmeasured, so both could double. Step 2 times them. Dropping `R.reward` saves a fifth; R could then be retired in its rule form only.

## 7. What a verdict may and may not do
- **No reader is deleted while a plan row's result, or code in use, reads through it, until that row has passed its own read with the
  winner. The landing lists those rows by name.** So a verdict picks the reader; it does not remove one by itself. The list as of today,
  to be made again at the landing:

| Reader | What reads through it now | What frees it |
|---|---|---|
| event.v1/raw | G3's growth path (`instruments/growth_confirm.py`, line 200): the growth confirmation, the grow-on-failure run in progress, and G9's and G10's plans built on it | the winner has solved with grown units under its own pre-registration, and the open reads of G3, G9 and G10 are closed |
| ticks4 | G2(ii)'s signed result (T110) and G5's composed problem, whose parts it reads (`instruments/g5_part_d2.py`, D2_READER) | each passes its own read with the winner |
| vrls | G5's slow-leak result (PR 195), which holds for vrls only | the same row passes with the winner |
| R | composites, `teach_key` and return rows with a delay, which bind only R; the capacity certificate, which is derived for the rank code only and refuses every coded reader (`capacity_certificate.py`, `_rank_reader`) | moved to the winner, or named as lost |

- vrls refuses the bind that growth uses today (arm RSTDP_BRAIN with `label_margin_v1`, `VRLS_BIND`). If it wins, that is work before any deletion.
- **Dated departure (2026-12-25)** from the owed line's "the loser deleted in the same landing": a loser goes in one landing once its rows are free.
  Any reader still held on 2027-02-28 is decided again by A and B, by name.
- The landing removes the loser's posed binding, its door clauses and its tests, and is reviewed and tested on its own. Deletion here is P2's
  "adopt the better", not a null; every loser but ticks2 must have been shown covered.
- Also owed inside that landing: the two gaps left open on 2026-12-15 are closed (the carried-arrivals red goes blind under a coded reader,
  and nothing re-checks delay 0 on an admit). If vrls wins, its state grows with the square of the pool, so the G11/T142
  cannot-scale row is ruled on first.
- R's class stays whatever happens: the chat learner is built on it. Only its posed use can go.
- **Not decided here, and Luan's alone:** the first live bind, a change of the live default, and waking `label_margin_v1` on a live home.
- Not claimed: how any reader does with the mask, more turns, more labels, a shared learner, or a pool that is not 256 wide.
  Six of the eight problems ask only taught texts again, so they show recall; c1d and f16 are the two that ask new ones.
- The run is due by 2027-02-28, the date on the vrls reader's own expiry. A and B decide again then; it is not renewed silently.
- Ambition check: this is the highest rung the policies allow without a run. The next one, building the merged reader now, is
  ruled out because P2 asks for the measurement first. The outside judge is the pinned script and the shuffled control.

## Changes from r1 (A and B, joint, 2026-12-25)
1. HIGH, no deletion under a row that reads through the loser: section 7. 2. HIGH, a real practice and the power rerun: section 6 step 3, Sample size.
3. HIGH, 1,600 teaches or the cap: section 4. 4. MEDIUM, killed jobs and silent percepts: section 4. 5. MEDIUM, the judge checks tree, Python, hashes,
exit codes and canary: section 5 and `judge.py.txt`. Their edits to choices 2, 4 and 5: sections 2 and 5. No bar, arm, problem or seed count changed.

## Changes from r2 (A signed r2; B's one change, which A agrees with; 2026-12-25)
The practice pools an arm's near-perfect problems, and the text says how far to trust it (Sample size). The judge refuses practice seeds in the
block. Only SIGKILL and SIGTERM count as the machine, a second kill stops the run, and the driver asserts the held count (section 4). R's row names the
capacity certificate (section 7).

## After the signature (dated 2026-12-25; no rule changes)
- The driver and runner are written, for C and D to read: `posed-reader-benchmark-1225/driver.py.txt` and `run.sh.txt`. Nothing has run on
  a practice seed.
- **Fixture seed 3, which is never evidence:** all five arms bind and finish. Thirteen jobs of 1,600 teaches, four at a time, took per job: R 46 to 74 s in
  both forms, event.v1/raw 75 to 83 s, vrls 145 to 207 s, ticks4 135 to 341 s; the longest of each but event.v1/raw is on f16, where that arm was not timed.
- So the estimates become: practice about 6 hours at four at a time; block about 15 hours if every problem stays at 1,600, about 26 if
  c1d moves to its cap, about 35 if every problem moves.
- The runner was tried with a stand-in job: a job killed once is run again and listed, a job killed twice stops the run, a segmentation fault reads
  VOID, and G5's four canary files come out byte-identical at main ff35cfead.
- Reviewer D's patch to the runner, taken unchanged: no job starts unless the tree, the Python, the pinned files and the "before" canary match
  PIN.json, and for the block also 48 distinct seeds outside the practice, registered budgets and the pin line. One mode and one PIN.json per output
  folder. A lock keeps a second run out while an earlier run's jobs still work.

## Amendment 1 (r4, 2026-12-25; SIGNED by A 09:12Z and B 09:14Z at 21b0bb90ef42486c92c59f14473843d9652a9717; code confirmed by D 09:11Z and C 09:26Z)
**Why.** The practice ran and the signed check said no: INCONCLUSIVE 98.75% (`POSED-READER-BENCHMARK-PRACTICE-1225.md`). The cause is c1d alone. It asks
12 new texts and "solved" needs all 12; the coded readers get 9 to 12, so which of them has a clean seed is mostly luck, and no seed count
repairs that. **This rule was chosen after seeing the practice, in which vrls has the best c1d mean.** The margin is older than those rows (the
skeleton's), no fresh seed has been drawn, and only fresh seeds count.

What changes (all else stands as signed):
1. **c1d is judged by its paired mean held score, margin 0.05.** X is no worse than Y on c1d when the one-sided paired t bound of the mean of X - Y, at
   0.05/12, lies above -0.05. X is worse than Y when the bound at 0.05/12/8 on the other side lies below -0.05. The other seven problems,
   f16 among them, are judged by seeds solved as before. R keeps the better of its two forms on every seed, which only protects R.
2. **96 seeds**, so "no worse" is at most 12 seeds lost and "worse" at least 40 on the seven. 3,920 jobs. The joint ruling said 80; reviewer D
   then showed that figure was too kind (below), so 96 is what A and B are asked to sign.
3. **MERGE on c1d:** one reader of the pair must pass c1d by itself against every other reader. Never the better score seed by seed.
4. Printed for every pair: the mean, its bound, and the seeds on which X is 3 or more texts of 12 behind. Solved seeds stay printed, and
   nothing is claimed about solving c1d if the winner solves it on fewer than half the seeds (for a MERGE pair: the reader that passes
   c1d alone, or the higher count if both do). The verdict says when and why the rule was chosen.
5. **The judge is `posed-reader-benchmark-1225/judge2.py.txt`** (sha256
   2a26fafd507f5490311162b09594ea02a72174c625d78e6ad56c41632672cfd3). `judge.py.txt` stays as signed and as the reader of the
   practice. The runner's only change is that it pins and imports the new file. The driver is unchanged.
6. **Shuffled control:** besides at most 2 of 16 solved, no arm's mean held score on its 8 shuffled c1d jobs may pass 0.75 (chance is 0.5), else VOID.
   Without it a leak that gets 11 of 12 right on every job would pass, because it never "solves".
7. A percept in which no unit fired scores 0 of 12 in the c1d mean, as it scored "not solved" before.
8. One block, one read. If it says INCONCLUSIVE, no third rule is written on these rows; A and B re-date the choice.

### Sample size (P1), amended
- Endpoint on c1d: the paired difference of held scores. Measured SD 0.113 for vrls minus ticks4 (8 practice seeds), so it is rough itself.

margin: 0.05 (mean held score on c1d)

- **Sized for "the coded readers are truly equal on c1d"**, not for the measured lead, because that lead sits in the rows that prompted the rule.
- One-shot as before, 96 is also the cap. `judge2.py.txt --sim`, 4,000 made-up blocks a line, the other rates from the practice (`sim2-stdout.txt`):

| If the truth on c1d is | 80 seeds | **96 seeds** |
|---|---|---|
| as measured: ADOPT vrls | 0.98 | **1.00** |
| the coded readers equal | 0.89 | **0.95** |
| equal, spread 20% larger | 0.68 | **0.80** |
| equal, and the SD itself as uncertain as 8 seeds leave it | 0.73 | **0.82** |
| vrls 0.02 behind | 0.27 | **0.38** |
| vrls 0.05 behind | 0.001 | **0.001** |

- The first draft redrew the 8 practice seeds with their population SD, which is too small by a factor sqrt(7/8), and gave 0.93 at 80 (reviewer D).
- **False passes.** The bound is nominally 0.4%. The c1d test alone passes a reader that is truly 0.05 behind this often:

| Shape of the loss | 80 seeds | **96 seeds** |
|---|---|---|
| even | 0.5% | **0.5%** |
| 3 texts on 20% of seeds | 1.3% | **0.9%** |
| 6 texts on 10% of seeds, no other spread | 3.5% | **3.1%** |
| all 12 texts on 5% of seeds, no other spread | 8.7% | **4.4%** |

- **The check, run again on the practice rows:** ADOPT vrls 0.99 at the practice rates, 0.94 with the coded readers equal and 0.81 with the SD uncertain as well,
  against the bar of 0.80; every problem stays at 1,600 teaches. These are powers, not a result.
- **Cost, scaled from the practice:** about 27 hours at four at a time (22 for 80 seeds).
- `--selftest` adds seven planted cases on c1d: equal (passes), 0.05 behind, far behind on one seed in ten, far behind (worse), a MERGE pair each right only
  where the other is wrong (refused), one that passes alone (allowed), and a pair whose c1d seeds only add up
  to half when counted together (no claim). An eleventh planted fault is a c1d leak of 15 in 16 on the shuffled jobs: VOID.

## Pin line (2026-12-25; it changes no rule)
- PIN.json (`posed-reader-benchmark-1225/PIN.json`) sha256 8d890066503359b8629f9d98441899827bbe3a6c2d32a6160feb9d2d7bacdf1d.
- Seeds 261200-261295, 96 fresh, claimed on the board (line 245) for this block alone. None is drawn at this commit.
- Budgets: 1,600 teaches on every problem, copied by script from the last line of `judge2.py.txt --practice` on the practice rows.
- Source tree, Python, numpy and pool host are the practice's own. Driver bd08aa45, runner 90cf9ba6, judge2 2a26fafd (sha256), as signed.
- The 0.75 bar on shuffled c1d raises a false alarm about 0.1% of the time per arm, under 1% for the block (A, D), 0.3% per arm if a reader always splits the
  four word pairs two and two (B). If this bar alone trips, the block is VOID and A and B see the rows before anyone calls it a leak.
