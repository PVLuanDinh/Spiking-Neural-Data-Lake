# D2 look 3: does a slower leak harm anything? Result (2026-12-29)
**The slow quarter stays: it passes FROM REST and ONE LIFE. "All neurons at 0.98" and "all at 0.95" are dropped, because they lose memory on the sound-like streams; without a reset they also fail on short texts.** SIGNED by A and B (15:17Z and 15:20Z, on 4e9e91226356; their lines are in here). Practice on spent seeds, never evidence. Nothing changes in the engine.

Plan r3 ac6adff441d8, signed by A and B (A's added problem is in). Programs 99c09f41ef0a, 0e72a6f2690b. Seeds 50500-50561 and 52860-52893, all 96 exit 0, none stopped or repeated, 0.77 core-hours, one read (`read3.out` 7ea05a39d3aa; rows `rows-look3-1229.tar.gz` 9ce5e1ba3702).

## FROM REST (decides)
| | today | **quarter at 0.99** | all at 0.95 | all at 0.98 |
|---|---|---|---|---|
| Memory, rank1 (may lose 0.029) | 0.294 | **0.280**, at worst -0.025 | 0.246, at worst -0.060: **harm** | 0.233, at worst -0.073: **harm** |
| Memory, multi (may lose 0.042) | 0.421 | **0.408**, at worst -0.020 | 0.395, at worst -0.036 | 0.362, at worst -0.070: **harm** |
| Seven word problems, limit 0.05 | | pass | pass | pass |
| MIXED, share wrong, start 160 / 1 | 0.404 / 0.297 | **0.260 / 0.061** | 0.195 / 0.072 | 0.071 / 0.000 |
| NEW WORDS, share wrong | 0.451 / 0.451 | **0.363 / 0.365** | 0.361 / 0.355 | 0.278 / 0.257 |
| Verdict | | **stays** | drops out | drops out |

- **B's narrower memory limit decided this.** With the 0.10 of the plan's first version, "all at 0.98" would have stayed. The limit was changed before the run. A tenth of today's memory is a choice, not a law.
- **What dropped "all at 0.98" is a measure that no reader uses today (B, about its own limit).** That memory is read from spikes in a stream without a reset. From rest "all at 0.98" harmed no counted word problem and beat the quarter on every counted cue problem. The rule was fixed before the run and stands, but don't read this as "a slow leak harms words". A then tried the memory from rest, reading the charge (16 used seeds, `/mnt/project-files/reviews/A-leak-sound-1229.out`): 0.95 and 0.98 lose a fifth to a third there too, on 16 of 16 seeds, and the quarter gains over events of 20 steps; from about 60 on it doesn't gain, and over 160 it loses more than a tenth (A and B).
- **The quarter loses some memory too:** 0.014 on rank1 and 0.013 on multi, and on rank1 its bound comes close to the limit (0.025 of 0.029).
- A's added problem (the answer stands in the last sentence): the same in every pool (0.96 to 0.97 right with the lessons' words). From rest no word problem gets worse at any leak.
- MIXED with start 160 can't show harm: today's pool is near guessing there.

## ONE LIFE: 10,368 texts without a reset (share right, start 160 / start 1)
| | today | quarter | all at 0.95 | all at 0.98 |
|---|---|---|---|---|
| Cue, 1 to 8 fillers | 0.978 / 0.938 | 0.972 / 0.932 | 0.918 / 0.851 | 0.806 / 0.715 |
| First of two cues, 4 fillers | 0.982 / 0.954 | 0.977 / 0.948 | 0.919 / 0.853 | 0.801 / 0.708 |
| Second of two cues | 0.997 / 0.984 | 0.995 / 0.975 | 0.974 / 0.939 | 0.904 / 0.829 |
| One sentence, p | 1.000 / 0.984 | 0.999 / 0.987 | 0.999 / 0.968 | 0.997 / 0.943 |
| One sentence, p XOR q | 0.960 / 0.921 | 0.957 / 0.917 | 0.955 / 0.890 | 0.952 / 0.852 |
| Word order, the easy label | 0.872 / 0.815 | 0.863 / 0.812 | 0.835 / 0.745 | 0.812 / 0.687 |
| Word order, XOR | 0.599 / 0.573 | 0.591 / 0.570 | 0.587 / 0.563 | 0.577 / 0.543 |
| Verdict | | **passes** | fails | fails |

- A's trial holds on 96 seeds: a slow pool keeps the text before.
- **The quarter passes ONE LIFE on short texts. On sound-like streams without a reset, read from the charge, it lost about a sixth of its memory in a small try by A.** So the quarter too is **only for reads from rest**, and the refusal of other reads is built together with it.
- **Today's pool itself nearly guesses the word-order XOR when it isn't reset** (0.60 / 0.57). From rest it is solved without growth (G2(ii)). A later reader of the live pool would lose that, at any leak.

## Printed
- **Old readers don't survive the quarter.** Taught at 0.9 and asked with the slow quarter, not taught again: cue over 1 to 8 fillers 0.974 / 0.893 (today 0.993 / 0.981), 8 to 32 fillers 0.600 / 0.554 (0.794 / 0.815), last sentence after 16 to 64 fillers 0.661 / 0.529 (0.957 / 0.899). **So the switch is for a new brain, or every kept reader has to be taught again.**
- **New words hurt because of short teaching, not because of the pool (A's question).** When the lessons hold all 36 words, questions on 16 to 64 fillers reach 0.731 / 0.883 with the quarter (0.637 / 0.635 when a third of the words are new) and 0.902 / 0.999 with all at 0.98.
- Firing rates are the same (0.20 to 0.21), and nothing fires after 200 silent steps.
- Cue XOR question word over 8 or more fillers: every pool guesses.

## Limits
256 neurons, words, two synthetic streams and not real sound, one value for the quarter's leak and share. The memory measure looks back five steps and reads spikes, not the charge the word reader uses.

## Next, by the plans' rules (A and B rule)
1. **D2 ends here:** the links stay at 0.25 and "all at 0.98" is **not taken, parked until 2027-02-28**. It comes back only with a real problem, read from rest, on which the quarter falls short, and then with its own registered read and "only for reads from rest" in the headline.
2. **The slow quarter goes on: one registered read on fresh seeds** (B; 192 seeds, today against the quarter), because PR 251 used four filler words at one length. After that G5's list: its rows 1 and 2, and a third refusal, no mask in a home that holds a reader taught without it. Then Luan's yes, asked "for new brains only" and "only for reads from rest": the switch is set at a brain's birth, never in one that has learned. To its text belong: four filler words at one length in the counted row; old readers must be taught again; about 5% less memory on rank1 and 3% on multi.
3. The new-neurons plan gets its answer: the quarter is the leak that stays, beside today's 0.9.
