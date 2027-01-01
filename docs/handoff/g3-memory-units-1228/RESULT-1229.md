# G3 memory units: result of the counted run, 2026-12-29 (signed by A and B, 2026-12-29)

**Grown units with memory (alif, autapse, dendritic) solve it; nothing here shows that growth picked them.**

Run at commit 497b07f81 (4276395d5 plus the board's claim line), 28 claimed seeds, 03:05Z to 08:01Z, one start, no failed and no
stopped seed, 19.3 core-hours of the 30 that Luan allowed. No score was read before DONE; `read.py.txt` was run once. Its whole
output is `counted-READ.txt`, the rows are `counted-f256.jsonl` and `counted-f16.jsonl`, the machine is `counted-ENV.json`.

## The pass mark (design section 5): all three kinds PASS on all five points

Problem `i.S1C0.f256`: one cue word, 256 filler words, then a question. Solved = at least 29 of 32 held-out questions right.

| arm | mean | solved | without seeds 9516-9518 (information only) |
|---|---|---|---|
| **alif** | 1.000 | **28 of 28** | 25 of 25 |
| **autapse** | 1.000 | **28 of 28** | 25 of 25 |
| **dendritic** | 1.000 | **28 of 28** | 25 of 25 |
| no units (`none`) | 0.558 | 1 of 28 | 1 of 25 |
| slow pool (0.999) | 0.756 | 4 of 28 | 4 of 25 |
| lif (alif's partner) | 0.538 | 0 of 28 | 0 of 25 |
| autapse.cut | 0.538 | 0 of 28 | 0 of 25 |
| dendritic.cut | 0.559 | 1 of 28 | 1 of 25 |
| alif, its state cleared every turn | 0.564 | 2 of 28 | 2 of 25 |
| autapse, cleared | 0.568 | 1 of 28 | 1 of 25 |
| dendritic, cleared | 0.558 | 1 of 28 | 1 of 25 |

- P1 (at least 23 solved, mean at least 0.90): 28 and 1.000 for each kind. No f256 seed passed its first attempt, so every one of the
  28 grew its nine units.
- P2 (against the partner), solved by the kind alone and by the partner alone: 28 to 0, 28 to 0, 27 to 0; p at most 7.5e-9.
- P3 (no harm at 16 fillers): 0.992 for each kind, 0.988 for `none`; all solve 28 of 28. 19 seeds passed their first attempt and grew
  nothing, so each kind grew on 9 of 28 seeds: just over the line of 8 below which the reader calls this hardly tested.
  On those nine each kind has 288 of 288 right and `none` 284 of 288, and no seed lost an answer. That is no sign of harm, on nine
  seeds. On the other 19 the numbers are the same by construction.
- P4 (state cleared, at most the partner's count plus two): 2 against 0, 1 against 0, 1 against 1. alif is at its limit;
  one of its two seeds (9690) is the one that `none` solves too. The cleared dendritic units never speak: weights and answers equal
  `none` on 28 of 28 seeds, to the bit. So P4 shows only that this kind needs its state to fire at all, and `dendritic.cut` is the
  partner that tests its memory.
- P5 (against the slow pool): 24 to 0 for each kind, p = 6.0e-8.

`none` stands a little above half: 500 of 896 questions, 3.5 times the usual spread. That is not explained. It doesn't touch the
kinds' 1.000.

## Reported only, first eight seeds, no gate

| | solved | mean |
|---|---|---|
| one-turn units (`static`) | 0 of 8 | 0.543 |
| labels shuffled for the source: alif / autapse / dendritic | 4 / 8 / 4 of 8 | 0.805 / 1.000 / 0.875 |
| random word sets: alif / autapse / dendritic | 1 / 5 / 5 of 8 | 0.707 / 0.816 / 0.918 |

Steps and moving numbers per unit: every kind takes one step per turn (257 in an f256 episode). alif keeps 2 numbers that move
(potential, extra threshold), lif 1, the autapse 2 (potential, its last spike), the dendritic kind 3 (two potentials, the plateau's
countdown); each cut partner keeps as many as its kind. Nine units per brain, in every arm that grew.

This is why the first line says what it says: with shuffled labels the autapse still solves 8 of 8. Before anything says that growth
chooses memory units, a problem is needed where the shuffled source solves at most half of the seeds.

## What stands beside this pass

- **A plain rival.** A program that keeps one stored word solves this at any gap.
- **The dendritic kind is told more than the others.** Its input is routed by the turn's role, so it knows which turn is the question.
- **A latch can't replace a word.** The autapse and the dendritic unit let go only at the end of an episode, and the living brain has
  no episode end. alif fades slowly instead.
- **The slow pool** was given its best decay from practice (0.999) and solves 4 of 28.
- lif and autapse.cut give the same 28 numbers, as in practice: they are one comparison, not two.
- No kind is called best. A pass turns nothing on: these units stay off by default with no caller in `src/`.
- One problem, one cue of two words, one question. Nothing here speaks about longer or changing memories, or about the live brain.

## The seeds

- Every Brain also draws from its seed plus 1 to 13 in curiosity, sleep and replay, so 9472 meets G5's 9473-9485 there and 9698 meets the
  9700s. This run never ticks, sleeps or replays, and the design shows that those streams reach no row.
- Seeds 9516-9518 had been used once before, as starting-weight numbers of a separate speech network on 2026-11-06, with no Brain
  (corrected in 3325a5e29). A and B let them stay; the counts without them are in the table and change nothing.

Signed: reviewer A (08:04Z) and reviewer B (08:04Z), 2026-12-29, on 8bffc6dd3bab with the additions they named, now in. Each recounted
the table from the rows with an own program. The run's commit 497b07f81 is merged into this branch.
