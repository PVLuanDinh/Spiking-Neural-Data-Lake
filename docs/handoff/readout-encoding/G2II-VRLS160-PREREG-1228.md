# G2(ii) word order with the repaired ridge reader (event.v3/vrls160): pre-registration, r1 (2026-12-29)

Owner: T131 thread. Status: SIGNED by reviewers A and B at r0; r1 adds only the text they asked for. The pins are in section 5
(2026-12-29 03:02Z); no fresh seed had been drawn when they were written.

## 1. Question and why now
G2(ii) closed on 2026-12-23 with `event.v2/ticks4` (`G2II-ORDER-CODE-RESULT-1223.md`). On 2026-12-27 A and B ruled that ticks4 stays until
G2(ii) and G5's D2 pass with vrls160 (`VRLS160-FRESH-RESULT-1227.md`). **Does vrls160 also learn G2's word-order mapping, by G2's
own rule, on every seed?** The G5 thread repeats D2 itself.

The problems are December's: the four orders of "cat dog" and "sun sky", the same four words each time. **ii.xor** is the mapping no
weighted sum of words can give; **ii.twin** is its separable twin ("cat" before "dog").

**Already known, and not evidence for this rule:** in the fresh test of 2026-12-27 vrls160 had all 16 held probes right after 1,600
lessons on 96 of 96 seeds, on both problems. That was one read at a fixed lesson count, without G2's ten reads in a row, the re-ask or
the word-order controls.

## 2. The solved rule
December's, unchanged and run by G2's own code (`taught_campaign.attempt`): an epoch teaches the four texts once; at its end 16 validation
probes are read with learning off; a problem is **solved** at 10 epoch-end reads in a row with 16 of 16, within 400 epochs (1,600
lessons). Every clause must hold on EVERY seed.

## 3. Arms (all four on every seed; both problems in each)

| arm | what differs | what it must do |
|---|---|---|
| `main` | nothing. Both problems in one brain: first to solved, then the second, then the first is asked again (32 probes). ii.twin is first on even seeds, ii.xor on odd | solve both; still solve the first |
| `ordrem` | each text's words are sorted before the door, so the four texts are one | read them as one text; 8 of 16 (or 0) at all 400 reads |
| `shuf` | G2's shuffled labels, dealt again each epoch, never the true deal | never 10 solved reads in a row in 400 |
| `presized` | G2's presized nonlinear control, no brain | solve both |

**Three changes from December:**
1. **Reader and bind.** vrls160 binds on arm RSTDP_D with no teach rule, band or teach cap: the fresh test's bind.
2. **`onetick` is gone.** It was only reported, and it says nothing about this reader.
3. **The re-ask's plant is new.** December's `shared` arm taught one reader the first problem, then the second, and had to lose the
   first. **vrls160 does not always do that:** on 2 of 29 spent seeds (9902, 50454) it still gave the first problem's answers after 200
   epochs of the second. It forgets nothing, so a contradicting lesson must outweigh the old ones. With that arm a good reader would read
   HALT. The new plant asks the **second problem's reader the first problem's questions**, by the same code. The two problems disagree
   on two of the four texts, so it must get exactly 8 of 16 on both splits. It shows that the re-ask can report a wrong answer. Like
   December's plant, it says nothing about forgetting. It guards against mixed-up readers and labels and nothing more. A change inside
   the first problem's reader is caught by the other check, the bit-for-bit drives.

## 4. Readings (the judge is `g2ii-vrls160-1228/read.py.txt`; the first that applies decides)

| reading | when | what follows |
|---|---|---|
| VOID | a row is missing, doubled, not registered or incomplete; src tree or driver is not the pin; the reader, teach count or growth record is wrong | no result; the block is spent; a new read needs A's and B's yes |
| HALT | on any seed `presized` fails, `ordrem` tells the texts apart, or `shuf` is solved | the instrument is blind or leaks; no claim. **ticks4 stays, the block is spent, a new read needs A's and B's yes** |
| NOT MET | `main` fails a problem on any seed | G2(ii) stays closed by ticks4 alone; **ticks4 stays**. Report "k of 10" and which problem. No rerun without a new idea and A's and B's yes |
| HALT (re-ask) | `main` solved both, and the plant is not exactly 8 of 16 on both splits | the re-ask is not shown able to see a wrong answer. **ticks4 stays, the block is spent, a new read needs A's and B's yes** |
| NOT KEPT | the first problem is not solved when asked again | as NOT MET, and reported as a never-forget failure (P4b) |
| MET | none of the above | **G2(ii) also holds with vrls160, and this row no longer keeps ticks4.** ticks4 is deleted only after G5's D2 also passes, in its own reviewed build |

- The judge is a copy of the signed one with these three changes. Its self-check fires every reading: 2 MET, 23 VOID, 4 HALT, 4 NOT MET, 2 HALT
  (re-ask), 1 NOT KEPT. It lists `main`'s failures whatever the reading; they are carried into any later read.
- **A HALT (re-ask) is reported with the plant's counts and is not called an instrument fault before A and B have looked.** The plant also asks the
  second split, on which the second problem's own reader is never checked. If that reader misses an answer there, the cause is the reader.
- **When ticks4's deletion comes up, A and B also see how much slower vrls160 is:** by G5's estimate about one brain in six needs more than 1,000
  lessons for the lead that D2's release check asks for. That build also lists every saved home and record that names ticks4, because a
  home saved with it could no longer be opened.
- A seed whose drives are not bit-identical at the re-ask may not be called "kept by separation" (`reask_drives_moved`).
- **No reruns.** A job that ended without rows may be started once more, with a RUN-NOTE that gives its log.

## Sample size (P1)
All sizing is on 29 spent seeds (9901-9903, 50452-50467, 261108-261117), src tree 24ce0e4f42cb: `g2ii-vrls160-1228/rows-practice.jsonl` (its driver is
the one at 097536fcb, which still had the `shared` arm). It carries no claim.

| measured | seeds | result |
|---|---|---|
| `main` ii.twin | 29 | solved on 29, always at epoch 10, the earliest possible |
| `main` ii.xor | 29 | solved on 29; mean 19.0 epochs, **SD 16.9**, median 13; the three slowest took 59, 69 and 74 |
| `main` re-ask | 29 | 16 of 16 on both splits, drives bit-identical, on 29 |
| `shuf` | 3 | longest run of solved reads: 1 in 2,400 |
| `ordrem` | 3 | 8 of 16 at all 2,400 reads, texts read as one |
| the new plant | 2 (9902, 9903: the rehearsal) | exactly 8 of 16 on both splits, on 2 |

- **One-shot:** a fixed count and one look. Success needs every seed, so there is no early success, and all seeds run even after a failure.
- **Effect, as in December:** the reader solves G2(ii) on more than 7 in 10 seeds. If the true rate were 0.7 or less, ten of ten
  would happen with probability at most 0.7^10 = .028.
- **Target: n = 10.** The smallest n with 0.7^n below .05 is 9; one more balances the two teaching orders. Ten of ten excludes a rate of 0.74 or
  less at one-sided .05.
- **Power:** at least .8 if the true rate is .978 or more. The chance of ten of ten is about **.86** from the 29 practice seeds (this
  exact rule) and about .95 from the fresh test's 96 seeds (the easier rule), both with a Jeffreys prior.
- **Budget:** the slowest of 29 took 74 of 400 epochs. The epochs are skewed, not normal: a seed that needs more than 400 is possible, and
  it would read NOT MET. In the fresh test one of 96 seeds was not yet right after 400 lessons (100 epochs).
- **Multiplicity:** none is owed; MET needs every clause at once.
- **Seeds:** ten in a row, first one even or odd, not drawn by any earlier run. Claimed through the coordinator, not chosen here.

## 5. Running it
- **Cost, measured:** the rehearsal took 1.19 core-hours for two seeds, so ten seeds are **about 6 core-hours, about 1.5 hours of cloud time**
  at four jobs at a time (`ordrem` and `shuf` about 17 minutes each a seed, `main` 0.5 to 2 minutes). Practice and rehearsal so far: 3.5 core-hours.
- **Command:** `PY=<python 3.15t> bash docs/handoff/readout-encoding/g2ii-vrls160-1228/run.sh.txt FIRST 10 OUT`, then once
  `python -P docs/handoff/readout-encoding/g2ii-vrls160-1228/read.py.txt OUT/rows.jsonl FIRST 10 SRC_TREE`.
- **Where:** cloud, throwaway homes, `SNDL_LIVE_HOME_GUARD=1`. The live brain, the real lake and the PC are not touched.
- **Pins (a dated line here before any row):** commit, src tree, Python version, sha256 of the driver, judge and runner, the block. The run uses
  this branch's src tree (main 0b5926467), also if main moves on. A changed src tree needs the rehearsal again.
- **SPENT: the block ran 03:02Z to 04:27Z on 2026-12-29; the result is `G2II-VRLS160-RESULT-1229.md`.**
- **PINNED 2026-12-29 03:02Z, before any row.** Block **261441 to 261450** (SEEDS.md line 287, one use). Scripts at commit fdf94ed6c: driver
  `0adc3d1f0b7b2bf8d0d9e7ba91a5e5f551b8cb4ea599a38711bd404c479af596`, judge `dc7272f255f3a985f9674f806e45ae4598dda320c8bf32216424489c97db0dcf`,
  runner `af09dba8345a1616828a11c7501a281a627a154e2ca30e46094c5b4814c74d02`. src tree `24ce0e4f42cbd06408b34c241aa690974337cfd6`, the rehearsal's. Python
  3.15.0b4 free-threading, x86_64 Linux, 4 cores.
- **Rehearsal** on spent seeds 9902 and 9903, the final scripts, all four arms at full budget, 2026-12-28 17:07Z: eight jobs, all exit 0,
  the judge reads MET (two seeds, no claim). The rows of `main`, `ordrem` and `shuf` equal the practice rows in every field but the driver hash, the run time and the
  added plant (`g2ii-vrls160-1228/rows-rehearsal-9902.jsonl`). Hashes at the rehearsal: driver 0adc3d1f0b7b, judge dc7272f255f3, runner af09dba8345a.
- **Paused by Luan, 2026-12-28 17:23Z:** "Keep building all parts with no tests right now". Allowed again 2026-12-29 01:40Z, then "Skip tests for now until 9PM" (01:41Z, 9 PM
  Chicago = 03:00Z). The coordinator accepted the cost of 6 core-hours at 01:41Z. The
  27 further looks at the new plant on spent seeds were not run. They are not needed: the plant follows by counting once `main` solved the second problem.
  The sample-size gate and the document guards run on this text once it is committed, before any row.

## 6. What a MET does and does not show
- Word order can be taught on the posed path with this reader, with no growth step, on ten fresh seeds.
- **It costs something, and any text about it says so:** vrls160 learns f16 more slowly than the reader with the old start (46 against 86 of 96
  seeds after 200 lessons), and below 400 lessons also ii.xor.
- **It is not never-forget evidence.** The first problem is kept because each problem has its own learner.
- **It does not show that this reader is corrected quickly.** The practice above shows the opposite on 2 of 29 seeds: old lessons outvote new ones.
- It does not compare vrls160 with ticks4; no difference is tested here.
- "Held-out" means new presentations of the same four texts, not new sentences. It says nothing for the live chat learner.
- It turns nothing on and deletes nothing. A live bind or default is Luan's own yes.

## 7. Pre-mortem and ambition (self-applied)
- **How it could fail:** a seed with a poor split needs more than 400 epochs (NOT MET, honest, section "Sample size"); a control borrowed from
  another reader misfires (found in practice, replaced); src moves under the run (the driver refuses a changed src).
- **Axis: depth. Picked:** G2's frozen rule, every control, and the re-ask. **Next rung up:** teach some word quadruples and ask others, a real test of order
  as a rule. Not taken: the plan fixes these four texts, and a new problem needs its own registration first.
- **Outside judge:** G2's `solved` and `attempt`, written before this reader existed.

## 8. Open items, not part of this read
- `taught_problems.py` is not in the posed carriers' source receipt (`ONLINE-RIDGE-READ-R1-DESIGN-1221.md`, "Owed after r1"). Byte-identity tests guard its
  streams today. Left as it is (coordinator, 2026-12-28).

## 9. Review record
- r0 (cc32563ac): **SIGNED by A and by B** (2026-12-28 17:28Z, `/mnt/project-files/reviews/A-ANSWERS-1228.md` and `B-ANSWERS-1228.md`): text, driver, judge and runner.
  Both compared the scripts with December's and recounted the practice rows; neither ran anything. Both signatures carry if only their lines,
  the seeds and the pins are added.
- r1: their lines (section 3, change 3; section 4, the two HALT rows, HALT (re-ask), ticks4's deletion). No script changed.
- Result (bda9dca11): **MET, SIGNED by A and by B** (2026-12-29 04:29Z and 04:30Z). Each ran the pinned judge again and counted the rows with own code.
