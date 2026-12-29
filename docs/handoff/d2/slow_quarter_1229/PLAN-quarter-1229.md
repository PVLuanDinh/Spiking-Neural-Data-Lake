# Registered read: the slow quarter against today's reservoir, read from rest (r2, 2026-12-29)
**SIGNED by A (15:30Z) and B (15:31Z) on r1 0c49481d70d9 with the changes that are in here; both asked for no new round.** A freeze commit, one run (about 0.15 core-hours), one read. No brain, no engine change.

**Question:** on fresh seeds, does a reservoir in which a quarter of the neurons forget more slowly (leak 0.99 instead of 0.9, the engine's own switch) hold a word better over mixed lengths and with new words, without harming anything it does from rest?
**Why again:** G5's counted row (PR 251, MET) used four filler words at one length. Looks 2 and 3 used spent seeds.

## Run (`row4.py.txt` f8b1bf361e95, the signed f38f5173511e plus the one line of seeds, once a seed)
Both pools on the same seed, texts and lessons; 256 neurons, links 0.25; the reader of today (start 160) and its older start 1; 1,600 lessons.
- Words, all from rest, as in look 3: MIXED and NEW WORDS (one cue, 16 to 64 fillers), one cue over 8 to 32 and 1 to 8, p XOR q of the last sentence after 1 to 8 fillers, two cues over 4 (first, second, first XOR second).
- Sound-like streams rank1 and multi, 4,800 steps cut into events of 20, 60, 80 and 160 steps, each from rest.

## Words of the verdict (`read4.py.txt` d9ccce91f96b, read once)
**MET** needs all of:
1. fewer wrong than today's pool on MIXED and on NEW WORDS, both starts (95% interval below 0);
2. no counted word problem worse by more than 0.05, both starts (one-sided 95% bound);
3. on both streams at most a tenth of today's mean memory lost (one-sided 95% bound), **read from rest, from the charge and from the spikes, over events of 20, 60 and 80 steps**.

NOT MET names its reason: harm; not better; or "harm not ruled out" when only the interval is too wide. In all three cases Luan isn't asked.
MET is always written with "only for new brains, for reads from rest, and for events of up to about 80 steps".
VOID: a row is missing or the program fails. Then nothing is read before A and B answer.

## The changed measure (joint, A 15:30Z and B 15:31Z)
Look 3 read the memory from spikes in one stream of 600 steps without a reset. No reader in the engine reads that way. Here it is read from rest, from the charge and from the spikes.
**"From rest" alone doesn't carry the claim (A and B, each on their own try): the sign turns with the length of the event.** So 20, 60 and 80 steps are counted. 80 covers the longest word texts here (66 steps). On the 96 used seeds of look 3 (mean, today to quarter):

| Memory | rank1 | multi | limit |
|---|---|---|---|
| events of 20, charge / spikes (counted) | 0.890 to 1.039 / 0.548 to 0.531 | 2.598 to 3.027 / 0.866 to 0.857 | a tenth |
| events of 60, charge / spikes (counted) | 0.910 to 0.880 / 0.571 to 0.548 | 2.342 to 2.362 / 0.843 to 0.825 | a tenth |
| events of 80, charge / spikes (counted) | 0.914 to 0.858 / 0.576 to 0.554 | 2.314 to 2.232 / 0.839 to 0.818 | a tenth |
| events of 160, charge (printed) | 0.947 to **0.825** | 2.297 to **2.052** | would fail |
| one stream, charge (printed) | 1.090 to **0.895** | 2.340 to **1.943** | would fail |

So the quarter holds graded inputs better only over short events (about 20 steps), costs a little around 80 and too much from about 160 on. That is why "for reads from rest, and for events of up to about 80 steps" is part of the word MET, and why the refusal of other reads is built together with the setting. Luan is told that sentence too.

## Sample size (P1)
- 48 seeds. Drawn 4,000 times from the 96 practice rows, 48 at a time (`size4.py.txt`, `size4.out`): MET 3,992 times (99.8%); the other 8 say "harm not ruled out" on rank1 at 80 steps, charge. With only half the gain on MIXED and NEW WORDS left: 998 of 1,000.
- The narrow place is that one measure: it loses 0.057 with a spread of 0.053 against a limit of 0.091.
- One look, no early stop, no added seeds. All conditions must hold together, so no correction for their number is needed.

## Seeds
**261746-261793**, board line 300 (keeper, 15:32Z). They go into `SEEDS` of row4.py in the freeze commit, and nothing else changes there. Searched for by this thread on all 532 branch heads (17,303 distinct files, 15:4xZ): not used; the nearest block, H01's, ends at 261745. The program refuses to run any other seed as a counted one, and refuses to overwrite a row.
A seed stopped from outside runs again from nothing with the same number and is named.

## Checked
- Practice on the 96 used seeds (`practice4-1229.tar.gz` a5d693050ebd): the word rows and the 600-step memory equal look 3's rows exactly.
- Events from rest equal the engine's own pool with its own reset, bit for bit, charge and spikes. The memory measure equals the old one when nothing is cut. Verdict program: MET, not better, harm on a word problem, harm on memory, harm not ruled out.

## Pins
`src` tree 7351a857463b (main 2b8887865), Python 3.14.6, one thread. look3 99c09f41ef0a, look2 325725d9ce2f, weaker 76bbc4745338, cue_texts 02d52f15b78e, e1_run 5ef8c05c1b73, read3 0e72a6f2690b (for its limits and list of problems), run4.sh 7cf87150378e, and the stand-in for `zlib.crc32_combine` of PR 49.

## What follows
- **MET:** the G5 thread goes on with its list: the no-harm read for the rank-code reader, the two refusals and B's third (no mask in a home that holds a reader taught without it), the refusal of reads without a reset, all built with the setting. Then Luan is asked: "only for new brains, for reads from rest, and for events of up to about 80 steps". The living brain's answers aren't touched.
- **NOT MET:** the switch stays off, parked until 2027-02-28.

## Limits
Synthetic streams, not real sound. Words of one synapse each. The reservoir alone, not a whole brain: G5's row 1 and PR 251 cover that part.
