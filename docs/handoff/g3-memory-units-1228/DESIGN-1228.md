# G3: grown units with memory, test arms (design r1, 2026-12-28)

Part 11 of UNBUILT-PARTS-1228.md. For reviewers A and B. Nothing in `src/` is written yet.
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

G5's practice with `event.v3/vrls160` and 480 lessons: 0.672 at 64 fillers, 0.988 at 16.

## 3. The arms: nine units each, same feed law, lessons and reader

A unit steps once per turn. Its input is the number of its words in the turn. Its state starts fresh with each episode.
A spike delivers the equal pulse of `join_law_ordinal.v3`. All constants are the neuron_zoo classes' own defaults.

| arm | what keeps the past | its simpler partner (same size, same steps) |
|---|---|---|
| `alif` | the threshold, tau 200 turns | `lif`: the same cell with beta 0 |
| `autapse` | one self-synapse, delay 1, weight 1 | `autapse.cut`: weight 0 |
| `dendritic` | context turns go to a separate apical input, the probe turn to the basal one | `dendritic.cut`: apical input disconnected |

Also run: today's one-turn units (`static`), and units with a feed of zeros (`none`).

**The source.** Candidates are every set of one to three words met in the first 64 taught episodes. A candidate's score is
the existing `contribution` of its spike at the probe turn against the centred labels. The nine best are kept, ties in a
seeded order, the last one inhibitory. Every arm uses the same candidates and score.

**The run.** One attempt without units, nine units on failure, the reader starts over (`start_weights.v1`), one attempt
of the same 480 lessons. A seed solved by the first attempt grows nothing and counts as solved in every arm.

## 4. Practice (exploratory, spent seeds 261003-261010, never evidence)

`practice.py.txt` is the posed read's arithmetic without a Brain: units present from the first lesson, 32 held-out reads.
Its `none` and slow-pool numbers equal G5's practice to three places. "Solved" is 29 of 32, G5's line.

| arm | f64 mean | f64 solved | f16 mean |
|---|---|---|---|
| none | 0.672 | 2 of 8 | 0.988 |
| static | 0.680 | 1 of 8 | 0.992 |
| lif | 0.613 | 1 of 8 | 0.988 |
| **alif** | **1.000** | **8 of 8** | 1.000 |
| **autapse** | **1.000** | **8 of 8** | 1.000 |
| **dendritic** | **1.000** | **8 of 8** | 1.000 |
| dendritic.cut | 0.648 | 1 of 8 | 0.977 |
| state cleared every turn (alif, autapse / dendritic) | 0.613 / 0.648 | 1 of 8 each | - |
| slow pool (a quarter of 256 units at 0.99) | 0.965 | 7 of 8 | - |
| labels shuffled for the source (alif / autapse / dendritic) | 0.746 / 1.000 / 0.777 | 2 / 8 / 3 of 8 | - |
| random word sets (autapse) | 0.793 | 4 of 8 | - |

Three things to know before signing:

1. **Shuffled labels do not remove the gain.** There are only two cue words among ten, so nine units chosen badly often
   hold one that latches on a cue. The autapse arm still solves 8 of 8. The memory does the work, not the choice of
   words. So a shuffled source is no null here, and this problem can't show that growth CHOOSES well.
2. **The slow pool nearly does as well** (7 of 8). A pass shows that grown memory units work. It doesn't show that they
   beat a slower pool.
3. **The dendritic unit holds by a self-sustaining plateau** that follows from the class's defaults. It is a switch that
   stays on, like the autapse. ALIF forgets slowly (0.72 of its trace is left after 65 turns).

## 5. Pass mark (a later counted run, 16 fresh seeds, not claimed)

Each kind is judged alone, against its own partner, at 0.05 / 3. A kind PASSES when all four hold:

- P1: it solves at least 13 of 16 seeds at f64, and its mean is at least 0.90;
- P2: an exact one-sided sign test on solved seeds, kind against partner, gives p <= 0.0167;
- P3: at f16 its mean is no more than 0.02 below `none`;
- P4: with its state cleared every turn, the same grown units solve no more seeds than the partner does, plus two.

Reported, never a gate: static, slow pool, random word sets, steps and stored numbers per unit. No kind is called best.
All three failing is reported as fully as a pass. A pass turns nothing on.

**Sample size (P1).** 16 seeds. If a kind truly solves 95% of seeds, P1's count passes with chance 0.993 (0.93 at 90%).
If its partner solves 25%, P2 passes with chance 0.97; at 40%, 0.84. The binding line is P2.

## 6. The build (small, off by default)

1. `grown_code.GrownUnit` gets a last field `kind = ""`. It is saved, hashed and journaled only when set, so every
   existing row and digest keeps its bytes. The one-turn functions (`latency`, `segment_psp`) refuse a unit with a kind, so
   a path that wasn't built for memory stops loudly instead of reading it wrongly.
2. `neuron_zoo` gets `MEMORY_KINDS` and one function that steps the kinds once per turn. State is a function of the
   units and the turns so far: no clock, no random draw, nothing saved.
3. `PosedActor._turn_features` calls it, the only live caller. `fires_on_taught` replays through it.
4. `growth_loop` gets `memory_batch` beside `column_batch`, seven source names in `GROWTH_FIXES`
   (`memory.<alif|lif|autapse|autapse.cut|dendritic|dendritic.cut>.v1`, `memory.static.v1`), and an adapter whose closed
   list is the two problems above. A memory source is refused on any other problem and on the live home.
5. A dated P3 line: no live caller, expires 2027-03-31, then deleted unless a counted run keeps them.

Refused by name: links into or out of a memory unit, a feed law other than v3, the training core, a served sitting.

Tests that must fail without the build: the posed path solves f64 with each kind on one spent seed and not with its
partner; state is fresh for each episode and steps once per turn (a second read gives the same answer); a restart
rebuilds the same units and answers; an old unit's saved bytes and digest do not move; each refusal above.

## 7. Not in this part

- The brain choosing between memory and capacity by itself (C5). It needs the STATE licence on the posed path, which is
  your gate 10 point 5 ruling, and an edit of a pinned file.
- The context-read journal owed before any R2 verdict on memory units.
- Holding a word inside a sentence: that gate belongs to the thread "Close the gap between SNDL and LLMs".

## 8. Questions

- Q1. Are problem, arms and equal size right (sections 2 and 3)?
- Q2. Is the pass mark right (section 5), with shuffled labels left out for the reason in section 4 point 1?
- Q3. May the build start on this text? The counted run comes back to you with its measured cost and seeds.
