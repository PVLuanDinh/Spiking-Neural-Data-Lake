# The repaired vrls against today's vrls and ticks4: fresh test, pre-registration (T131, r0, 2026-12-26)

**SIGNED by A (11:27Z) and B (11:27Z), 2026-12-26, at a44a93307**; both moved their signature to 65286c8e7 (11:35Z), and C and D confirmed the code and scripts there
(D 11:35Z, C 11:36Z). It follows `VRLS160-DESIGN-1226.md` and A's and B's rulings of 2026-12-26 (10:44Z, 10:46Z). A signature freezes the
arms, problems, bars, words and sample size below, and `vrls160-1226/judge3.py.txt`, `driver3.py.txt` and `run3.sh.txt`, once C and D have read them.

## 1. The question
Today's vrls starts its solve at P = I and learns c1d's taught texts by heart. Started at P = I/160 (`event.v3/vrls160`), it got more new texts right on spent seeds. Does that
hold on fresh seeds, and does it keep everything else? **160 was taken after its scores on the spent seeds were seen, so those scores count for nothing here.**

## 2. The readers and the problems

| Arm | How it is measured |
|---|---|
| `event.v3/vrls160` | real code on every job |
| `event.v2/ticks4` | real code on every job, bound as in the signed benchmark |
| `event.v3/vrls`, today's | refitted from the vrls160 job's own recorded percepts with start 1 (ruling 4). On the 96 spent seeds this refit gave today's real answers on all eight problems |

- The signed benchmark's eight problems, the same lessons in the same order, 1,600 a problem.
- c1d is asked its 20 new texts: the 12 of the "future" split and the 8 of "validation". The driver checks that none of the 20 is taught.
- "Solved" = at least 0.95 of the held probes right, as signed.

## 3. One job
`driver3.py.txt`: the signed benchmark's bind and lessons in a throwaway home. The held read comes after 200, 400 and 1,600 lessons; **only the read at 1,600 is judged**, the
other two are printed (ruling 3). A vrls160 job also refits itself at start 160. **If one refitted answer differs from the real one, nothing is read** (VOID): then today's
vrls, measured by the same refit, is in doubt too, and A and B see the rows. The judge stops there before it prints a judged score. **If that is the block's only fault**, A and B
may order today's vrls run as real code on the same seeds, with no score opened, and the block is then read once (A). So a rounding tie can't burn 96 seeds. B measured how near one is:
  on the spent percepts, all eight problems at every read, the closest call between the two best labels is 4.5e-5 of the score's size, against the reader's tie rule of 1e-9.
- **After a VOID or a stop the 96 seeds are spent.** Nothing is run again, on them or on new ones, before A and B have ruled (B).
- **Seeds:** the runner and the judge both refuse every seed from 261000 to 261295: the read block that gave 160, and the used seeds of G5, G2(ii) and the practice (A).
- **Shuffled labels**, as signed: vrls160 and ticks4 on i.S1C0 and c1d, the first 8 seeds. More than 2 of 16 solved, or a c1d mean above 0.75, is VOID.
- 1,568 jobs: 96 seeds x 8 problems x 2 real arms, and 32 shuffled. One block, one read, no early look.

## 4. The decision rule (as coded in `judge3.py.txt`)
The bars are the signed benchmark's, taken from `judge2.py.txt` by import, at its level of 0.05/12:
- **No worse than** another reader: at most 12 of 96 seeds lost (it solves the seed, vrls160 does not) on each of seven problems; and on c1d the lower bound of the paired mean lies
  above -0.05.
- **Worse:** at least 40 lost on one of the seven, or c1d's upper bound below -0.05.
- **New, the gain (B's ruling):** c1d, vrls160 minus today's vrls, lower one-sided 95% bound above 0.

margin: 0.05 (mean held score on c1d)

Checked in this order after VOID:

| Word | When | What follows |
|---|---|---|
| NOT INFORMATIVE | in one of the signed benchmark's three groups (answer in the last turn, needs an earlier turn, word order) none of the three readers solves any problem on half the seeds | nothing is deleted; A and B see the rows. Without it "no worse" would be empty there (D) |
| WORSE | vrls160 is shown worse than today's vrls | the draft branch is closed, today's vrls stays |
| OPEN | not shown "no worse" than today's vrls, or the gain is not shown | nothing is deleted; the choice goes to A and B, due 2027-02-28 |
| PASS | no worse than today's vrls, with the gain; and no worse than ticks4, while ticks4 is shown worse than it somewhere | it replaces today's vrls; ticks4 goes once no plan row reads through it (the signed benchmark's section 7) |
| PASS ON VRLS | as PASS against today's vrls, but not against ticks4 | it replaces today's vrls; vrls160 or ticks4 goes to A and B |

- "Replaces" means the small diff of draft PR 207 lands, after its own review of G5's leak row, which was read with today's vrls and gets a dated line.
  **That landing also rebuilds the capacity table** (`capacity_family --write-table`, about 5 CPU hours, in a dated commit): the name in `interaction_learning.py` makes it stale, and
  until then every problem it serves is refused (C). The block below does not read that table. The landing also
  corrects the reader's docstring, which still says the cause of the c1d misses "is being looked for" (B); not before, so the tree stays as C and D read it.
- **What any text about a PASS must say:** the reader learns f16, and below 400 lessons ii.xor, more slowly (spent seeds: f16 solved at 200 lessons 50 of 96, today's 94).
- Not decided here: a live bind or a live default (Luan's), the slow-leak mask, a wider pool, more labels, or another start value. No other start is tried after this.
- R and `event.v1/raw` are not arms, and **this block says nothing about them**. In the signed block ticks4 retired them. So if ticks4 itself goes, A and B first rule whether vrls160
  covers `event.v1/raw` on c1d; it was not compared there (A).

## Sample size (P1)
- Measured SD on the 96 spent seeds, c1d: 0.066 for vrls160 minus today's vrls on 20 texts; 0.094 for vrls160 minus ticks4 on 12 texts (ticks4 was never asked the other 8).
  0.094 is used as it is, although 20 texts are steadier.
- Effect: a gain of 0.02, half of the 0.041 seen, because 160 was taken after seeing that figure.
- **Target and cap: 96 seeds**, one-shot, because nothing can stop early while all eight problems must hold: no interim looks, no spending function, no futility stop. Power of all bars together (`judge3.py.txt --sim`,
  20,000 made-up blocks, a true loss of 2% of seeds on the six other problems). In each cell: replaces today's vrls / and also retires ticks4.

| If the truth on c1d is | f16 loses 3% | f16 loses 6% | f16 loses 10% |
|---|---|---|---|
| equal to ticks4, gain 0.02 | .91 / .90 | .90 / .90 | .76 / .75 |
| 0.01 behind ticks4, gain 0.02 | .91 / .84 | .90 / .83 | .76 / .70 |
| 0.02 behind ticks4, gain 0.02 | .90 / .60 | .90 / .60 | .76 / .51 |
| as on the spent seeds (gain 0.041, 0.02 ahead) | 1.00 / 1.00 | 1.00 / 1.00 | .84 / .84 |
| no gain at all (a false PASS) | .05 / .05 | .05 / .05 | .04 / .04 |

- 80 seeds would give .86 / .84 in the first cell and 128 seeds .96 / .96. The weak spot is 0.02 behind ticks4: then the likely word is PASS ON VRLS.

## 5. Before a seed is drawn
1. C and D read the reader's code (PR 207), the driver, runner and judge. A and B sign this text.
2. **Done: the real code gives the refit's answers** on the spent seeds 261200-261207. At 1,600 lessons (`agree-1226/`) 0 of 640 held answers differ on c1d and f16. That alone
   shows little, because the start moved only 12 of them (3 texts of one c1d seed, each read four times) and none on f16. So f16 was also read earlier, with this test's own
   driver (`rehearsal-1226.jsonl`, 8 seeds, 256 answers a read): the start moved 12 answers after 200 lessons and 6 after 400, and 0 differ.
3. **Done: the rehearsal**, 15 jobs of the driver on spent seeds, both arms, never evidence. All ended with 0; vrls160 took 95 to 140 s a job, ticks4 98 to 232 s.
   The runner and judge were also run whole with a stand-in driver that makes answers up (all 1,568 jobs, real canaries, no fresh seed): a verdict comes out, and six planted
   faults read VOID (a lost row, a failed job, a refit that differs, a moved canary, learned shuffled labels, a missing early read).
4. Canary, before and after the block: G5's three files for ticks4, R and `event.v1/raw` on seed 261003, as signed; the vrls file can't bind on this tree, so one job of
   `agree.py.txt` (c1d, 261200) takes its place. A file that is not byte-identical is VOID.
5. The coordinator gets the count (96) and the measured cost, and claims the seeds on the board. The pin line goes in here: PIN.json's sha256, the tree and the hashes.
   **Pin line, 2026-12-26:** seeds 261300-261395, claimed on SEEDS.md line 256; no branch head on GitHub uses them (438 heads searched, 11:58Z). `vrls160-1226/PIN.json`,
   sha256 `5b5c594d16f55f3d109233637f980d5254dab22ed01818b7b2141069f5833731`, holds the seeds, the src tree `a08e52ee2`, Python 3.15.0b4 free-threading, numpy 2.5.5, the pool
   and the git blobs of driver3, judge3, agree, run3, the signed driver and judge2, and the two baselines. Scripts and src are byte-identical to 65286c8e7.

**Cost:** about 48 core-hours, 12 to 13 hours at four at a time, from those times. The runner goes on where it stopped if the machine restarts.
