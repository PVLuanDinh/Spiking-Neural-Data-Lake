# G3: grown units with memory, test arms (design r5, SIGNED by A and B 09:30Z, 2026-12-28, with the changes they named, now in)

Part 11 of UNBUILT-PARTS-1228.md. For reviewers A and B. Nothing in `src/` is written yet.
r2 answers A's points of 06:58Z on r1 (8ea76e88aece): shuffled arm and its sentence (4.1, 5), the real cleared-state check
(4, P4), a longer gap (4.2, now the main problem), the October rule (3a), what a latch can't do (4.3), dates and splits.
r3 answers A's two points of 07:13Z on r2 (18548e1a789e): the fairest slow pool (4.2, P5, more seeds) and the digest in the row (3a).
r4 adds B's lines of 07:27Z: what the dendritic kind is told (3, 5), the plain rival (5), what comes before seeds (5).
r5 adds what A and B set at 08:03Z and 08:04Z for the counted run: the second attempt's lessons (3), one rule for solved, what a miss
of P5 may say, f64 out, reported arms on eight seeds, and two checks before seeds (5).
Basis: `g3-growth-loop.md` 2.4 ("state deficit: neuron_zoo memory kinds, selected the same way"), 2.7 (matched arms),
2.9 C5, amendment 2026-10-06 (state branch). Base code: a7c01ed0c (batch 19, PR 255).

## 1. What exists

- `GrowthLoop` licenses STATE growth (`GROWTH_KINDS`), but no source draws a memory unit. Every grown unit is a
  `GrownUnit`, which sees one turn's text and keeps nothing.
- The posed path names a memory deficit (`diagnose_posed`, `part_d_kind: "STATE"`) and refuses to grow on it. That file
  is pinned and stays as it is. These arms run with diagnosis off, as every G3 growth run does.
- Earlier tries were other things: ALIF in 30% of the POOL (falsified, Dec 21), D3's pool threshold (null), the zoo
  readout (retired Dec 5). No grown memory unit was ever tried.

## 2. The problem

`i.S1C0.f64`, registered: a cue word (jar or pen), 64 filler words one per turn, then a probe of two words. The answer is
the cue. The probe says nothing about it, so a unit that sees one turn cannot help. `i.S1C0.f16` (16 fillers) is the
no-harm problem: the pool alone holds the cue that long.

**The counted problem is the same one with 256 fillers, `i.S1C0.f256`.** At 64 fillers a slower pool nearly solves it, at 256
it can't (section 4). It goes in a closed list of its own beside GF_PROBLEMS, so the registry and its digest don't move.

G5's practice with `event.v3/vrls160` and 480 lessons: 0.672 at 64 fillers, 0.988 at 16.

## 3. The arms: nine units each, same feed law, lessons and reader

A unit steps once per turn. Its input is the number of its words in the turn. Its state starts fresh with each episode.
A spike delivers the equal pulse of `join_law_ordinal.v3`. All constants are the neuron_zoo classes' own defaults.

| arm | what keeps the past | its simpler partner (same size, same steps) |
|---|---|---|
| `alif` | the threshold, tau 200 turns | `lif`: the same cell with beta 0 |
| `autapse` | one self-synapse, delay 1, weight 1 | `autapse.cut`: weight 0 |
| `dendritic` | context turns go to a separate apical input, the probe turn to the basal one | `dendritic.cut`: apical input disconnected |

The dendritic kind is told more than the others: its input is routed by the turn's role, so it knows which turn is the
question. The other two have to find that out by their word sets.

Also run: today's one-turn units (`static`), and units with a feed of zeros (`none`).

**The source.** Candidates are every set of one to three words met in the first 64 taught episodes. A candidate's score is
the existing `contribution` of its spike at the probe turn against the centred labels. The nine best are kept, ties in a
seeded order, the last one inhibitory. Every arm uses the same candidates and score. The source reads taught episodes only.
The 32 judged episodes (split `future`) are never read by the source or by the attempt that decides growth, which reads
split `validation`.

**The run.** One attempt without units, nine units on failure, the reader starts over (`start_weights.v1`), one attempt
of the next 480 lessons. Every arm gets that second attempt with the same fresh reader: `none`, the slow pool, the partners and the
cleared arm too, so no arm wins by having had more lessons. A seed that passes the first attempt grows nothing.

## 3a. The step, as a dated amendment (unparks 2026-10-06 (f); goes into g3-growth-loop.md with the build)

- One step per turn, in turn order, through one hook in `PosedActor._turn_features`, the only writer of the state. The
  current is the sum of the unit's input weights over the words present in the turn (weight 1 each). The dendritic kind
  takes it on the apical input in a turn whose role is `context`, on the basal input otherwise.
- The state is the birth state at the start of every teach or read. It is never saved. Its stored threshold never moves:
  ALIF's extra threshold is part of the state, so the ruling of 2026-12-05 on grown thresholds holds.
- **The journal.** A posed teach or read is one row that holds every turn (text and role) and is written before the step.
  That row takes the place of October's one `ctxread` row per turn, whose hooks (`route_text`, `learn_turn`) the posed path
  doesn't use. `read_held` writes no row and its state is thrown away.
- **The rebuild test.** `grown_code.reconstruct_state(units, turns, digest)` steps fresh units through a row's turns and must
  equal the live state exactly. `digest` is a sha256 of the
  episode's turns, worked out before the step and written in that same row, only when a memory unit is live, so old rows keep
  their bytes. The test runs after a restart too. For the judged episodes, which write no row, the counted run's result keeps
  the digest of each. A dropped turn, two swapped turns and
  a changed turn must each be refused as `stale_state`, also where the state itself would come out the same.
- Deposits made while a memory unit is live stay excluded from redo eligibility, as October's interim rule says.

## 4. Practice (exploratory, spent seeds 261003-261010, never evidence)

`practice.py.txt` (`practice.py` in the shared folder) is the posed read's arithmetic without a Brain: units present from the first lesson, 32 held-out reads.
Its `none` and slow-pool numbers equal G5's practice to three places. "Solved" is 29 of 32, G5's line.

| arm | f64 mean | f64 solved | f256 mean | f256 solved | f16 mean |
|---|---|---|---|---|---|
| none | 0.672 | 2 of 8 | 0.621 | 1 of 8 | 0.988 |
| static | 0.680 | 1 of 8 | - | - | 0.992 |
| lif | 0.613 | 1 of 8 | - | - | 0.988 |
| **alif** | **1.000** | **8 of 8** | **1.000** | **8 of 8** | 1.000 |
| **autapse** | **1.000** | **8 of 8** | **1.000** | **8 of 8** | 1.000 |
| **dendritic** | **1.000** | **8 of 8** | **1.000** | **8 of 8** | 1.000 |
| dendritic.cut | 0.648 | 1 of 8 | - | - | 0.977 |
| the units grown WITH memory, then cleared every turn (alif / autapse / dendritic) | 0.633 / 0.668 / 0.672 | 1 / 1 / 2 of 8 | - | - | - |
| slow pool (a quarter of 256 units at 0.99) | 0.965 | 7 of 8 | **0.637** | **1 of 8** | - |
| labels shuffled for the source (alif / autapse / dendritic) | 0.746 / 1.000 / 0.777 | 2 / 8 / 3 of 8 | - | - | - |
| random word sets (autapse) | 0.793 | 4 of 8 | - | - | - |

Three things to know before signing:

1. **Shuffled labels do not remove the gain.** There are only two cue words among ten, so nine units chosen badly often
   hold one that latches on a cue. The autapse arm still solves 8 of 8. The memory does the work, not the choice of
   words. So a shuffled source is no null here. The sentence any
   result carries: **"grown units with memory solve it; nothing here shows that growth picked them."** Before a text says that
   growth chooses memory units, or anything is adopted, there must be a problem where the shuffled source solves at most
   half of the seeds.
2. **How slow the slow pool is matters.** At 64 fillers the 0.99 pool nearly does as well (7 of 8). At 256 fillers a quarter of
   the units at each decay gives:

   | decay | 0.99 | 0.995 | 0.998 | 0.999 |
   |---|---|---|---|---|
   | solved | 1 of 8 | 1 of 8 | 3 of 8 | **4 of 8** |
   | mean | 0.637 | 0.680 | 0.824 | **0.848** |

   0.999 is the best and also harmless at 16 fillers (1.000, 8 of 8). P5 uses it. It holds the cue half of the time, the
   units always did. All four were chosen on these eight seeds.
3. **What these units can't do.** The autapse is a latch. So is the dendritic unit: its plateau re-ignites itself under the
   class's defaults. Only the end of the episode clears them. They can't replace one word by a later one, and the living
   brain has no episode end. ALIF fades slowly (0.72 of its trace after 65 turns, 0.28 after 257). This stands beside any pass.

## 5. Pass mark (a later counted run, 28 fresh seeds, proposed below, not claimed)

**Solved**, in every arm: at least 29 of the 32 held-out questions (split `future`) right, asked after the last attempt that was taught.
Whether the first attempt passed is decided by the read of split `validation`, another set. Both are printed for each seed.

Each kind is judged alone at 0.05 / 3. A kind PASSES when all five hold:

- P1: at f256 it solves at least 23 of 28 seeds, and its mean is at least 0.90;
- P2: at f256 an exact one-sided sign test on solved seeds, kind against its partner, gives p <= 0.0167;
- P3: at f16 its mean is no more than 0.02 below `none`;
- P4: at f256 the very units the kind grew, taught and read with their state cleared every turn, solve at most the partner's
  count plus two;
- P5: at f256 the same sign test against the slow pool at decay 0.999 gives p <= 0.0167. If only P5 fails, the text says
  "not shown to beat a slower pool". It says that growth has no job here yet only when the pool solves at least as many seeds as the kind.

Reported, never a gate: the shuffled source for each kind, random word sets, static (these seven arms on the first eight
of the claimed seeds, named before the start: counts only, no sentence about growth choosing its units), steps and stored numbers per
unit. f64 is not run: practice has it.
No kind is called best. All three failing is reported as fully as a pass. A pass turns nothing on.
The first line of any result is the sentence of section 4 point 1. Beside it stand what the dendritic kind is told, what a latch
can't do, the slow pool, and the plain rival: a program that keeps one stored word solves this at any gap.

Before seeds are asked for: the four decays printed (4.2), the units really grown through the engine's own path on two or three
spent seeds (practice placed them from the first lesson), the rebuild test landed, and the measured cost.
Then the run's program goes to A and B with its sha, after one whole run on one spent seed with every arm, f16 included. On that seed a
kind started from the shared first 480 lessons and the same kind started from nothing must give the same units, weights and 32 answers,
bit for bit. If they differ, every arm starts from nothing.

**Seeds (the keeper's proposal of 09:31Z, not claimed):** 9681-9698, 9466-9472, 9516-9518, in this order; the reported arms use 9681-9688. The
program refuses them until a file `CLAIMED` with the board's line stands beside it.
- A run places its neurons with its own number alone. Placement adds the batch's number to the seed, each arm has one batch, and that is
  batch 0 (printed on seed 9900 for the three kinds; every arm takes the same path). The problem's words, the pool, the feed and the reader use the run's own number too.
- Other parts of any Brain (curiosity, sleep, replay, their learners) draw from the seed plus 1 to 13, as in every Brain of this project. So
  9472 meets G5's 9473-9485 there and 9698 the 9700s. Nothing of this reaches a result: with those streams moved by five million, all rows
  of a short f16 run on seed 9900 (32 lessons, growth in all three kinds) stay the same to the bit, and so do the f256 rows of the
  first attempt, alif and alif cleared at the full 480 + 480 lessons. The counted run never ticks, sleeps or replays, as the short one: it only
  teaches and reads (Brain's tick and sleep functions were watched: no call). The result names this overlap (the keeper's ask, 09:41Z).
- Every branch was searched (495 refs, 15,772 text files) for these numbers, for ranges over them and for sums such as `9500 + s`. No run used
  them. What names them: the web lookup test's early note (9680-9694; its owner confirms only 9680 was used), RIW's first plan (9610-9699, never started, replaced by 52010 on), G9's proposal 9456-9472 (dropped, never claimed), G3's spares
  9516-9519 (never needed), one script's simulation number 9696 (no brain), a test's made-up values 9500-9599.

**Correction, 2026-12-29 (the keeper's check at the claim, board line 288).** "No run used them" above is wrong for three seeds: on 2026-11-06
runs on the PC used 9516, 9517 and 9518 as starting-weight numbers of a separate speech network. That was no Brain and none of this
design's problems. No other use was found for the 28.

**The program**: `run.py.txt` (one seed, one problem), `run.sh.txt` (all of them, 4 at a time), `read.py.txt` (once, at the end). It
starts nothing new once 26 core-hours are used, so that what still runs ends below 30; a run cut short that way gives no verdict. Every
start writes what it runs on (commit, clean tree, shas, Python, NumPy, processor), and the reader refuses two different codes.
Three endings (A and B, 09:30Z): a seed stopped from outside runs again from nothing, and the rows it had must come out the same to the
bit; a seed that ended by the program's own error is not started again and goes to A and B with its log, without scores; rows that differ
the second time go to A and B by name only, with the ENV files. No score is read before `DONE`.
P3 says little where nothing had to grow: the result prints on how many f16 seeds a kind grew and, below 8, that it was hardly tested. It
prints beside P1 how many f256 seeds passed their first attempt without a unit, and its first line names the kinds that pass.

**Sample size (P1).** 28 seeds, up from 16 because the slow pool at 0.999 solves about half. If a kind truly solves 95% of
seeds, P1's count passes with chance 0.998 (0.945 at 90%). P5 passes with chance 0.944 against a pool that solves 50% and 0.787
against one that solves 60%. P2 passes with chance over 0.99 against a partner that solves 25%. P5 is the binding line.

## 6. The build (small, off by default)

1. `grown_code.GrownUnit` gets a last field `kind = ""`. It is saved, hashed and journaled only when set, so every
   existing row and digest keeps its bytes. The one-turn functions (`latency`, `segment_psp`) refuse a unit with a kind, so
   a path that wasn't built for memory stops loudly instead of reading it wrongly.
2. `neuron_zoo` gets `MEMORY_KINDS` and one function that steps the kinds once per turn. State is a function of the
   units and the turns so far: no clock, no random draw, nothing saved.
3. `PosedActor._turn_features` calls it, the only live caller. `fires_on_taught` replays through it.
4. `growth_loop` gets `memory_batch` beside `column_batch`, seven source names in `GROWTH_FIXES`
   (`memory.<alif|lif|autapse|autapse.cut|dendritic|dendritic.cut>.v1`, `memory.static.v1`), and an adapter whose closed
   list is the three problems above. A memory source is refused on any other problem and on the live home.
5. A dated P3 line: no live caller, expires 2027-02-28, then deleted unless a counted run keeps them.

Refused by name: links into or out of a memory unit, a feed law other than v3, the training core, a served sitting.

Tests that must fail without the build: the posed path solves f64 with each kind on one spent seed and not with its
partner; state is fresh for each episode and steps once per turn (a second read gives the same answer); a restart
rebuilds the same units and answers; the rebuild test of 3a with its three reds; an old unit's saved bytes and digest do not move; each refusal above.

## 7. Not in this part

- The brain choosing between memory and capacity by itself (C5). It needs the STATE licence on the posed path, which is
  your gate 10 point 5 ruling, and an edit of a pinned file.
- Holding a word inside a sentence: that gate belongs to the thread "Close the gap between SNDL and LLMs".

## 8. Questions

- Q1. Are problem, arms and equal size right (sections 2 and 3)?
- Q2. Is the pass mark right (section 5), and does 3a satisfy the October amendment?
- Q3. May the build start on this text? The counted run comes back to you with its measured cost and seeds.
