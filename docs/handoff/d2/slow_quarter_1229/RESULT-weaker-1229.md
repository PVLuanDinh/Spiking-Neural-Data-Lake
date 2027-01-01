# D2 look: weaker loops. Result (2026-12-29)
**GOES ON by its rule: w 0, "no loops". SIGNED by A and B, 14:17Z, on 77ea3d18858d with B's two text points, which are in here.** Practice on spent seeds, never evidence. All four weaker strengths passed the rule, and the weaker the loops, the fewer the errors in nearly every problem.
**No registered read follows yet (A and B, joint):** a second practice look comes first, because these texts may be what makes "no loops" look so good. Nothing changes in the engine.

Plan r2 d471bb34cb3c, programs 76bbc4745338 and 5cb93e63cf41. 96 seeds (261300-261395), all exit 0, none stopped or repeated, 0.95 core-hours, one read (`read.out`; rows `rows-1229.tar.gz`, sha 24850877ed0c).

## The groups, after 1,600 lessons
Share wrong, w 0.25 against each weaker strength; every difference below has its 95% interval below 0, but for the one marked *.

| Group | Reader's start | 0.25 | 0.1875 | 0.125 | 0.0625 | **0** |
|---|---|---|---|---|---|---|
| HOLD | 160 | 0.252 | 0.231 | 0.179 | 0.148 | **0.101** |
| | 1 | 0.180 | 0.164 | 0.114 | 0.073 | **0.078** |
| COMBINE | 160 | 0.183 | 0.178* | 0.163 | 0.144 | **0.128** |
| | 1 | 0.155 | 0.145 | 0.126 | 0.108 | **0.118** |
| SILENT (8 and 16 steps) | 160 | 0.143 | 0.113 | 0.084 | 0.059 | **0.046** |
| SILENT (8, 16 and 32) | 1 | 0.113 | 0.099 | 0.077 | 0.052 | **0.001** |
| TWO | 160 | 0.333 | 0.269 (three problems; 0.303 at 0.25) | 0.243 | 0.205 | **0.151** |
| | 1 | 0.206 | 0.177 | 0.134 | 0.094 | **0.094** |

- **Counted:** every problem, but silence 32 with start 160 (all strengths guess) and, for w 0.1875 with start 160, the second cue at 64 fillers. Combining two cues was tested.
- SILENT and TWO gained too, so by the plan "better memory" may be said, with its condition: **of a word over a fixed number of sentences made from four filler words**, in practice. A's worry that one bit in one neuron's timing wouldn't survive a pause or a second word did not come true here.
- Activity is the same at every strength (0.211 to 0.212).

## Share right, problem by problem (1,600 lessons)
| Problem | start 160: 0.25 | 0.0625 | 0 | start 1: 0.25 | 0.0625 | 0 |
|---|---|---|---|---|---|---|
| hold 16 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| hold 32 | 0.771 | 0.890 | 0.929 | 0.981 | 0.999 | 1.000 |
| hold 64 | 0.623 | 0.763 | 0.835 | 0.665 | 0.861 | 0.855 |
| hold 256 | 0.597 | 0.753 | 0.832 | 0.634 | 0.846 | 0.833 |
| cue XOR question word, 1 filler | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| the same, 4 | 0.855 | 0.882 | 0.898 | 0.865 | 0.892 | 0.912 |
| the same, 16 | 0.611 | 0.722 | 0.762 | 0.605 | 0.731 | 0.780 |
| **first XOR second cue, 4** | **0.946** | 0.914 | **0.906** | **0.986** | 0.986 | **0.911** |
| the same, 16 | 0.675 | 0.762 | 0.793 | 0.767 | 0.852 | 0.806 |
| silence 8 | 0.955 | 0.990 | 0.991 | 0.999 | 1.000 | 1.000 |
| silence 16 | 0.759 | 0.893 | 0.917 | 0.980 | 1.000 | 0.999 |
| silence 32 | 0.533 | 0.582 | 0.603 | 0.681 | 0.845 | 0.997 |
| two cues 32: first / second | 0.743 / 0.739 | 0.850 / 0.863 | 0.902 / 0.905 | 0.963 / 0.968 | 0.999 / 0.999 | 0.999 / 1.000 |
| two cues 64: first / second | 0.611 / 0.576 | 0.734 / 0.733 | 0.808 / 0.780 | 0.646 / 0.597 | 0.820 / 0.804 | 0.826 / 0.798 |

## Where the loops do help
**Combining two cue words that came just before, over 4 fillers.** Without loops 0.039 [0.021, 0.058] more answers are wrong with start 160 and 0.075 [0.057, 0.092] with start 1. That is inside the limit of 0.10, so it stops nothing, but it is the one place where loops do what they are for, and it is real in these rows.
At 16 fillers it turns round (0.118 fewer wrong with start 160).

**w 0.0625 keeps that with start 1** (0.000 [-0.005, 0.006] against 0.25) and not with start 160 (0.032 [0.015, 0.049] more wrong). Against w 0 it is worse on HOLD 64 and 256 with start 160 (by 0.072 and 0.079) and equal with start 1. This comparison was made after the read.

## What it doesn't say
- Not evidence: spent seeds, four strengths, and the lengths of two groups chosen after a look at w 0.25.
- 256 neurons, words, a pool that is reset before each text. Not the live pool, which is never reset; not sound, where wide pools held more at w 0.8125 on synthetic streams (Dec 6); not the G2 word-order problems (one text: loops change nothing there).
- The simplest rival, a slower leak, was compared only in A's small trial. Without loops a pool is 256 separate leaky neurons, so that rival matters.
- One seed isn't like another: at 256 fillers without loops (start 160) 40 of 96 pools are nearly perfect, meaning 0.95 or more (36 reach 0.97, 46 reach 0.90), and 12 are at 0.60 or below.
- **It doesn't fade, so it isn't stored like a memory (found by B):** without loops 64 and 256 fillers score the same (0.835 and 0.832), pool by pool too (correlation 0.97). A neuron falls into a rhythm and keeps it. That can be read because every text of a problem has the same number of sentences and all fillers come from four words.

## Next (A and B, joint)
A second practice look on the same spent seeds: many filler words, lengths that vary, and as rivals neurons that forget more slowly. Plan: `PLAN-look2-1229.md`.
A's trial on four used seeds (`/mnt/project-files/reviews/A-loops-rivals-1229.out`) says why: with 60 filler words the gain at 64 fillers is gone (0.53 against 0.50 with start 160), and "first XOR second, 4 fillers" gets much worse without loops (0.80 to 0.64; not clean in about one text of eight, where a filler shared a second cue word's synapse).
