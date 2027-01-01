# D2 look 2: many filler words and lengths that vary. Result (2026-12-29)
**"NO LOOPS" IS CLOSED: w stays 0.25. What stays a candidate is all neurons at leak 0.98, with the loops as they are.** SIGNED by A and B (14:54Z and 14:55Z, on dc72934d97eb; their lines are in here). Practice on spent seeds, never evidence. Nothing changes in the engine.

Plan r2 f800eb0b2328, signed by A and B. Programs 325725d9ce2f, 02d52f15b78e, 099849ab0c68. Seeds 261300-261395, all 96 exit 0, 1.05 core-hours, one read (`read2.out` 87c285e6b7bc; rows `rows-look2-1229.tar.gz` a5f8a337b2ab).

**The run was started twice.** My first start gave the result files a relative path that didn't exist where the program runs. 52 seeds computed and failed at the write, 4 more were stopped. No score was saved, printed or seen. Then all 96 were run with full paths, same programs.

## By the rule (share wrong after 1,600 lessons, start 160 / start 1)
| | today | quarter at 0.99 | **all at 0.98** | no loops |
|---|---|---|---|---|
| MIXED | 0.389 / 0.299 | 0.250 / 0.065 | **0.069 / 0.000** | 0.303 / 0.169 |
| NEW WORDS | 0.444 / 0.451 | 0.354 / 0.337 | **0.273 / 0.261** | 0.440 / 0.449 |
| Guard: first XOR second, 4 fillers | 0.213 / 0.144 | 0.194 / 0.122 | **0.151 / 0.078** | 0.355 / 0.354 |
| Rule | | passes | **passes** | fails NEW WORDS and the guard |

- **No loops fails twice.** With words no lesson had it is no better than today's pool (-0.005 [-0.013, 0.004] and -0.002 [-0.010, 0.006]), and combining two cues gets 0.142 and 0.210 more wrong; the limit was 0.10.
- **Quarter and all pass everything, both starts.** Mean share wrong 0.252 and 0.151, so "all" is taken and the lead line is printed.
- "All" against the quarter, compared after the read: MIXED -0.181 [-0.194, -0.169] and -0.065 [-0.076, -0.053]; NEW WORDS -0.081 [-0.101, -0.061] and -0.076 [-0.098, -0.055].

## Printed, no bar (share right, 1,600 lessons, start 160 / start 1)
| One cue | today | quarter | all | no loops |
|---|---|---|---|---|
| MIXED, noise 0.01 | 0.598 / 0.684 | 0.735 / 0.935 | 0.931 / 0.999 | 0.649 / 0.743 |
| MIXED behind another lesson, no reset | 0.617 / 0.709 | 0.710 / 0.842 | 0.924 / 0.978 | 0.707 / 0.833 |
| MIXED, four words | 0.634 / 0.732 | 0.864 / 0.998 | 0.982 / 1.000 | 0.747 / 0.852 |
| fixed 64, 24 words | 0.491 / 0.500 | 0.822 / 0.906 | 0.990 / 1.000 | 0.498 / 0.536 |
| fixed 64, four words | 0.630 / 0.668 | 0.985 / 0.999 | 0.999 / 1.000 | 0.840 / 0.860 |
| 8 to 32 fillers | 0.868 / 0.931 | 0.937 / 0.994 | 0.996 / 1.000 | 0.938 / 0.993 |
| 1 to 8 fillers | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |

- **The first look's gain needed both the four words and the fixed length.** At 64 fillers no loops falls from 0.840 to 0.498 when the words are 24.
- The firing rate is the same in all pools (0.20 to 0.21).
- "Quarter without loops" is worse than "all" everywhere on MIXED and NEW WORDS.

## What no pool here can do
- **New words hurt every pool.** "All" falls from 0.931 / 1.000 to 0.727 / 0.739 on MIXED. At fixed 64 the quarter falls to 0.613 / 0.590. What the reader learns is partly these filler words, not only the cue.
- **Cue XOR question word** over 8 or more fillers from 24 words is guessed by every pool (0.49 to 0.51). First XOR second over 8 to 32: "all" 0.569 / 0.694, the others 0.50 to 0.59.

## Limits
- 256 neurons, words, spent seeds, one leak value for "all" and one for the quarter. Nothing says 0.98 is the best leak.
- **Why nobody saw this before (B):** when the pool was tuned, the leak could only be 0.5, 0.7 or 0.9 (`recurrent_pool.py` line 113). Today's 0.9 is the top of that list. `make_pool` would have to learn a new value before the engine could use it.
- Only one earlier lesson ran before each text in the line without a reset. The live pool is never reset, but **taught problems are read from rest**: `posed_problem.py` resets the pool's copy before every event (A).
- In the real brain filler words share synapses; here they never do.
- Every result read so far with leak 0.9 (sound, word order, growth, memory after a restart) would have to hold at 0.98 too. None was looked at.
- A's trial quoted in the plan isn't clean on the guard: one filler each shared the synapse of "cab" and "cud". This read replaces it.

## Next (A and B, joint)
1. "No loops" closed; w 0.25 stays.
2. A look aimed at harm before any registered read: `PLAN-look3-1229.md`.
3. G5's slow quarter waits for that look, at the latest until 2027-02-28. Its counted row stands, with the limit that it used four filler words at one length.
