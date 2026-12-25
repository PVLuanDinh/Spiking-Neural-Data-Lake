# Posed readers: the P2 benchmark, pre-registration (T131, 2026-12-25)

Status: DRAFT r1, for reviewers A and B. No seed is claimed or drawn and nothing has run. It pays the line "Owed by
2026-12-31" in `ONLINE-RIDGE-READ-R1-DESIGN-1221.md` ("E.S1's P2 fate on the posed path").
What a signature freezes: the readers, problems, teaching budget, controls, decision rule and sample size below, and
`posed-reader-benchmark-1225/judge.py.txt` (sha256
14cd12d7f2710c9efc671cffa09628b86dc117549a29c8d50532ac67c865ca25), which holds the rule as code.
What is still missing, and comes in one dated pin line before any seed is drawn: the driver's hash, the seed list and its
hash, the source tree and the Python. The pin line may change no rule. The driver is NOT written yet (section 6).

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
- `event.v2/ticks2` is not an arm. It was NOT RELEASED on 2026-12-15 (seeds 50452-50459) and P2 cannot keep an unreleased form. It
  leaves with the landing this benchmark licenses. A and B: please rule on that sentence.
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
**1,600 teaches** in registered stream order through `learn_part_d_episode`, then one held read of the "future" split.
- 1,600 is the smallest registered cap among the eight (400 epochs of ii). It is 200 epochs of i.* and f16, 50 of c1d.
  Every arm gets the same teaches, so a reader that learns slower scores lower. That is part of the comparison.
- No early stop, no choice of epoch, no second read.
- **Solved** = at least 0.95 of the held probes right. Reads are deterministic, so this means every distinct text right,
  or at most one of 32 at f16. It keeps the skeleton's 0.05 margin as the distance from perfect.
- The held scores themselves are reported per arm and problem, and decide nothing.

**Control for every arm: shuffled labels.** On i.S1C0 and c1d, for the block's first 8 seeds, the labels are re-dealt over
the teaches. A sound arm solves almost none. More than 2 of 16 solved means the job leaks the answer: VOID.

## 5. The decision rule (as coded)
For two readers X and Y on one problem, count the seeds where Y solves it and X does not. Let b be the chance of that.
- **X is no worse than Y** on the problem: the count is low enough to show b < 0.25 (at most 4 of 48).
- **X is worse than Y** on the problem: the count is high enough to show b > 0.25 (at least 23 of 48).
- **X retires Y**: X is no worse than Y on all eight problems, and Y is worse than X on at least one, or X stands
  earlier in the tie order. The tie order, named now: R, event.v1/raw, ticks4, vrls (the incumbent, then the smaller state).

Checked in this order; the first that holds is the verdict:

| Verdict | When | What follows |
|---|---|---|
| VOID | a row missing, doubled, unregistered or out of range; the shuffled control fires; the canary moves | nothing is read; A and B rule on a re-run |
| NOT INFORMATIVE | in one of the three groups (answer in the last turn, needs an earlier turn, word order) no reader solves any problem on half the seeds | nothing is deleted |
| ADOPT X | X retires every other reader, and each is worse than X somewhere | section 7; X can be any of the four, and vrls can be the one deleted |
| TIE X | X retires every other reader, at least one only by the tie order | as ADOPT |
| MERGE X + Z | neither retires the other, each is worse somewhere, and together they are no worse than every reader | build ONE reader of both inputs, with its own pre-registration against both parents; nothing is deleted before that passes |
| INCONCLUSIVE | anything else | the counts and the smallest visible b are reported (P8 item 4); no deletion; A and B choose a larger block or a re-date |

MERGE is a live outcome: until now vrls is the only reader that carried a cue over 16 turns, and nobody has read word order
with it. If it cannot, the pair is ticks4 + vrls: one ridge over the four tick masks and z(v), 1,280 lines. Its state would
be about 25 times that of vrls today, so that text must open with the cost.

**The rule can go red.** `judge.py.txt --selftest` plants eight made-up blocks and reaches ADOPT for vrls, ticks4 and R, a
TIE, MERGE, INCONCLUSIVE and NOT INFORMATIVE; in the eighth only R's reward form solves a problem, and R is not retired.
Three planted faults (a missing row, a doubled row, a leaking shuffled control) read VOID.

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
| vrls misses 4% on all eight, the others as measured or guessed: ADOPT | 0.36 | **0.87** | 0.93 |
| the same at 3% / 5% | 0.60 / 0.19 | **0.96 / 0.72** | 0.98 / 0.82 |
| vrls and ticks4 both miss 3% on all eight: TIE | 0.39 | **0.90** | 0.96 |
| vrls cannot do ii.xor, the rest at 3%: MERGE | 0.97 | **1.00** | 1.00 |
| vrls does ii.xor on half the seeds: MERGE (else INCONCLUSIVE) | 0.38 | **0.62** | 0.70 |
| vrls really loses 25% of ii.xor: ticks4 wrongly retired | 0.001 | **0.003** | 0.002 |

- **One-shot, because no arm can stop early while every pair still needs all eight problems.** So there is no interim
  look, no spending function and no futility stop. 48 is also the cap: no seed is added after the read.
- Weak spots: a reader that misses 10% of seeds mostly reads INCONCLUSIVE (0.94). The simulation draws seeds and
  problems independently, and several of its rates are guesses (marked in the script). The false-retire bound does not lean
  on them; the ADOPT power does.

## 6. Before a seed is drawn
1. A and B sign this text. If they cannot by 2026-12-31, they re-date the owed line; the signature is not rushed.
2. The driver is written: G5's `llp.py.txt` (PR 195) cut down to its unmasked arm without the restart, with the five arms and
   the 1,600-teach budget. C and D read it.
3. Practice on fixture seed 3 only: every arm binds and finishes, and one job per arm is timed.
4. **Canary:** G5's own runner, unedited, repeats its committed rows for seed 261003 (exposed) on t4.xor, R_D.twin, ev1.f16 and
   vrls.f16. A moved score means the tree or the machine changed: VOID. It is repeated after the block.
5. The coordinator gets the seed count and the measured cost, then claims the block on the board. The pin line goes in.

**Cost to ask for: 48 fresh seeds, 2,000 jobs** (5 arms x 8 problems x 48, plus 80 shuffled). G5's practice bounds R at about 85 s for
1,600 teaches (from its commit times, taking four jobs at a time), so about 12 hours at four at a time if all arms ran like R. The coded readers are unmeasured, so say 12 to 24
hours until step 3 times them. Dropping `R.reward` saves a fifth; R could then be retired in its rule form only, and its code would stay.

## 7. What a verdict may and may not do
- It licenses one landing, reviewed and tested on its own: the loser's posed binding, its door clauses and its tests go, in that landing.
  Deletion here is P2's "adopt the better", not a null; every loser must have been shown covered.
- P2 also says a loser's unique abilities move first. Owed inside that landing, by whichever verdict:
  - If a coded reader wins: composites, `teach_key` and return rows with a delay bind only R today. They are moved or named as lost.
  - The two gaps left open on 2026-12-15 are closed: the carried-arrivals red goes blind under a coded reader, and nothing re-checks delay 0 on an admit.
  - If vrls wins: its state grows with the square of the pool, so the G11/T142 cannot-scale row is ruled on first.
- R's class stays whatever happens: the chat learner is built on it. Only its posed use can go.
- **Not decided here, and Luan's alone:** the first live bind, a change of the live default, and waking `label_margin_v1` on a live home.
- Not claimed: how any reader does with the mask, more turns, more labels, a shared learner, or a pool that is not 256 wide.
  Six of the eight problems ask only taught texts again, so they show recall; c1d and f16 are the two that ask new ones.
- The run is due by 2027-02-28, the date on the vrls reader's own expiry. A and B decide again then; it is not renewed silently.
- Ambition check: this is the highest rung the policies allow without a run. The next one, building the merged reader now, is
  ruled out because P2 asks for the measurement first. The outside judge is the pinned script and the shuffled control.
