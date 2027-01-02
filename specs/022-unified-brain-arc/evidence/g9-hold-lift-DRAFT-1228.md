# G9: lifting the hold on the screen (DRAFT 2026-12-28, for reviewers C and D, pre-data)

**The screen stays locked. Nothing here is a verdict, a claim or a run.** This file and its commit are written before the growth
confirmation (PR 169, run on PR 198) has been read, so that only the blanks are left to fill in. It changes no line of S1-S10
(`g9-first-counted-run-SIGNOFF-DRAFT-1223.md`, r9).

## 1. What the code does

`instruments/g9_screen.py` no longer has a hand-written `HOLD` text. `hold()` works it out from what is filled in, and a claimed
seed is refused while any of these is true:

| The record says | The screen |
|---|---|
| a blank anywhere in `VERDICT` | stays locked (today) |
| NOT SHOWN, FAIL or VOID | stays locked |
| PASS, and learned right on 46 of 84 or fewer | stays locked (stop rule) |
| PASS, and learned minus "no units" 21 seeds or fewer | stays locked (stop rule) |
| PASS clear of both, `BOARD_LINE` blank | stays locked until the keeper has claimed the 8 seeds |
| PASS clear of both, seeds claimed | runs, on committed code only, 25 epochs, on M1 |

Named in the same commit, as the signed text asks:
- **Problem:** `gc.m1` (M1, S3).
- **Seeds:** 672064, 672192, 672256, 672320, 672448, 672512, 672576, 672640, the first 8 of the clean list (S9's dated line). They are
  in `g9_screen.SEEDS` and in `g9_recut_run.SEEDS`. No brain has been built on any of them.
- **The one folder:** `/mnt/project-files/g9/screen-1228`. A claimed seed that names another folder is refused (`OUT`).

**Where it runs: proposed, the cloud.** Cost, an estimate: about 500 s an arm, taken from c1d (one A0 arm, 25 epochs, seed 9901), not
measured on M1. At that rate the 32 arms are about 5 core-hours, plus the reads. C ruled the cloud fine from the code side on 2026-12-28, on the
conditions below; A and B said yes to the move the same day, with the lines marked (A) and (B). Growth is confirmed on the PC and screened
in the cloud. No screen row is ever pooled with PC rows (B).

- One commit, one Python, one native build for all 32 arms, all named in every row; a seed's four arms in one container. The reading
  refuses anything else. Two seeds may come from two containers.
- Every row also names the processor, the math settings and the perception tier with its four files' hashes. The settings and the files must
  be the same for all 32 arms. A claimed seed is refused (`MATH`) unless one thread and one kernel set are fixed before Python starts:
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell`. It is refused (`PERCEPTION`) if one of the four
  files in `models/` is missing or has another sha256 than the registered one (A). The two `.pt` files are not in the repository, so
  each new container needs them copied in first: `eprop_nmnist.pt`
  9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3, `eprop_shd.pt`
  6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5. The two packs' hashes are in `g9_screen.PERCEPTION`.
- **A container proves itself first (B).** Before each claimed seed the driver runs seed 9900's four arms (c1d, 1 epoch) in a process of
  its own. Their rows, clocks and code record aside, must have the reference hash `g9_screen.FIXTURE`. If not, the seed is refused
  (`FIXTURE`) and goes to A and B. The reference is the same in two cloud runs of 2026-12-28 on one machine; it is taken again on the landed tree.
  Taken again 2027-01-01 with main f9fccb6de merged in (two runs, equal): every value of 2026-12-28 is the same, and only the reads' new
  `taught_*` fields (PR 229) were added, so the hash is new. It is still taken once more on the tree that runs the screen.
  **Taken 2027-01-02 on the screen's frozen tree (section 5): the same hash, a0d36056…; `FIXTURE` stays as it is.**
- **The machine as first suspect (A).** If A0 solves so few of 8 that the chance is under 5% at its planned rate (3 or fewer at .75, 2 or
  fewer at .65; `machine_alarm`), the reading says `machine_suspect` and goes to A and B before any size is fixed.
- **The setup follows the use (A, B).** The pilot and the campaign that take their size from here run on the same build, math settings and
  perception files. On the PC or another build, the rates and the spread are measured again there.
- **Cost stop:** at 10 core-hours for the whole screen, stop and ask (B; A's line was 20).
  **2027-01-02, A and B: 30 core-hours in place of 10.** After the first seed, eight times its core-seconds may not pass 30 core-hours; before each later group of seeds,
  the total and the dearest seed so far may not either. Every start counts, a repeated one too. A pause is no verdict, and nobody looks at an answer before all eight are whole.
- **Stopped from outside is a closed list:** signal 1, 2, 9 or 15, out of memory, disk full, container lost. A crash (signal 6 or 11) is
  not on it. The driver can't see the signal that ended it, so whoever starts a seed logs its exit status beside it. Such a seed is repeated whole
  (`--again REASON`). The cut file is kept in `parts/`, the new file names the reason and the start's number, and the reading refuses if a
  whole row of the cut run differs from the repeat in anything but clocks and code record.
- **The same list holds for the reading step (reviewer F).** Each arm's end read runs in a process of its own. If signal 1, 2, 9 or 15, a
  lack of memory or a full disk ends it, or the disk is full when a save fails, the seed is cut and may be repeated, not VOID. A crash is
  a VOID row. So is a read that runs past the driver's own 1,200 s: it normally takes seconds, and why it hung can't be told from outside.
- **Any other error** is written into the seed's file, and that seed is never repeated. Its missing arms are VOID, so S5 sends the
  screen back to C and D.
- **M1's time is not measured before the screen** (C and D, 2026-12-28): S2 keeps M1 unseen by G9 until then. The first claimed seed's
  rows hold the real seconds. An arm's time limit is at least three times the estimate (1,500 s; a seed's four arms 6,000 s). If the
  first seed's four arms take longer than that, pause once that seed is complete and report only the seconds, nothing about the outcome.
  Once the growth confirmation's verdict is agreed, its own M1 seconds may replace the estimate.
  **2027-01-02, C and D: the 6,000 s pause is replaced by the cost check after the first seed.** Its seconds are still reported, nothing about the outcome.

## 2. The blanks, and who fills them

1. The growth confirmation's record is read and agreed by A and B.
2. `VERDICT`: the name, `arms.learned.right`, `arms.none.right`, the record's sha256. All from the confirmation's own verdict record (`growth_confirm.verdict`).
3. If `hold()` then names only the missing claim: the keeper claims the 8 seeds; `BOARD_LINE` gets the line number.
4. The dated line below goes under HOLD in the sign-off text.
5. C and D read those four changes, which are the whole commit. S2's check was run again on the frozen tree (section 3). Then the screen starts.
   `test_g9_screen.py::test_the_screen_ships_locked` says that the blanks are blank, so it is expected to fail from that commit on, and only it.

> **DATED ____-__-__.** The growth confirmation says ____ on `gc.m1`: learned ____ of 84, "no units" ____ of 84, net lead ____ (record
> sha256 ____). The stop rule (46 or fewer; lead 21 or fewer) applies / does not apply. The hold is / is not lifted. Seeds: board line ____.
> Output folder: `/mnt/project-files/g9/screen-1228`. A0 is planned at ____, N0 at .25 until the pilot; need size ____ (table below).

## 3. S2's check before any dev seed: done twice, the second time on the screen's frozen tree

Exposed fixture seed 9901, c1d, through the screen's own poses (a scratch script named 9901 as the rehearsal seed, so it took no block), at PR 221's bb9b51e30 (2026-12-28). A check that the arms run, not a score.

| Arm | Epochs per attempt | Attempts | Teaches | Units | Check passed at attempts |
|---|---|---|---|---|---|
| N0 | 1 | 16 | 512 | 135 | none |
| N0R | 1 | 16 | 512 | 135 | 11 |
| A0 | 1 | 16 | 512 | 135 | 3, 4, 6 to 16 |
| A5 | 1 | 16 | 512 | 135 | 1 to 16 |
| A0 | 25 | 16 | 12,800 | 135 | 2 to 16 |

Each ran its whole schedule past passed checks, slept once for 10 ticks and had no sleep fault.

**Run again 2027-01-02 on the frozen tree (commit aeedcb3f5, code as in section 5): all five rows are the same**, attempts, teaches, units, passed checks and sleep.

**S2's condition 4 had no code.** The drive share of the top lines was to be "run beside S5", and nothing in a screen row held it, so it
could not have been worked out afterwards. PR 221 adds it, reported only: for each held-out text after the last attempt, the lines that
spoke for the winning label, how many carry 95% of its drive, and their effective count (the measures of `widening_runs.py`).

## 4. What each possible count would plan

By S7: A0 is planned at the one-sided 80% lower limit of learned's count. N0 is planned at .25 until the pilot, and then at the 80% upper
limit of its own count (the worse of the two forms). Need sizes are for both contrasts together at .8 power, margin .25, one-sided .0304.
"A0's own bar" is the seeds A0 needs to show it is above .5. The largest number sets the size. Other legs may need more.
Script: `g9-verdict-sizes-1228.py.txt` (the size functions of `g9-need-sizes-r7-1223.py.txt`, unchanged; it gives the signed 49 at
.80 against .25).

| learned right of 84 | A0 planned | need, N0 .25 (before the pilot) | after a pilot with 2 of 17 | 1 of 17 | 0 of 17 | A0's own bar |
|---|---|---|---|---|---|---|
| 53 | 0.580 | over 400 | over 400 | 152 | 66 | 291 |
| 54 | 0.592 | over 400 | 388 | 134 | 62 | 221 |
| 55 | 0.604 | over 400 | 314 | 117 | 56 | 174 |
| 56 | 0.616 | 326 | 257 | 104 | 52 | 137 |
| 57 | 0.628 | 271 | 216 | 96 | 46 | 113 |
| 58 | 0.640 | 227 | 184 | 86 | 43 | 96 |
| 59 | 0.653 | 191 | 159 | 76 | 42 | 80 |
| 60 | 0.665 | 163 | 141 | 70 | 39 | 69 |
| 61 | 0.677 | 145 | 123 | 62 | 36 | 60 |
| 62 | 0.689 | 124 | 104 | 59 | 36 | 53 |
| 63 | 0.702 | 110 | 96 | 55 | 33 | 46 |
| 64 | 0.714 | 97 | 86 | 49 | 30 | 39 |
| 65 | 0.727 | 86 | 76 | 46 | 27 | 34 |
| 66 | 0.739 | 76 | 70 | 43 | 25 | 32 |
| 67 | 0.752 | 70 | 62 | 39 | 24 | 30 |
| 68 | 0.764 | 63 | 59 | 36 | 22 | 27 |
| 69 | 0.777 | 59 | 55 | 36 | 21 | 25 |
| 70 | 0.790 | 55 | 47 | 33 | 21 | 22 |
| 71 | 0.802 | 49 | 46 | 30 | 20 | 20 |
| 72 | 0.815 | 46 | 42 | 27 | 18 | 17 |
| 73 | 0.828 | 42 | 39 | 25 | 18 | 17 |
| 74 | 0.841 | 39 | 36 | 22 | 17 | 14 |
| 75 | 0.854 | 36 | 33 | 22 | 16 | 14 |
| 76 | 0.867 | 33 | 32 | 21 | 16 | 14 |
| 77 | 0.881 | 30 | 27 | 20 | 14 | 12 |
| 78 | 0.894 | 27 | 25 | 18 | 13 | 12 |
| 79 | 0.908 | 25 | 22 | 18 | 13 | 9 |
| 80 | 0.921 | 22 | 21 | 16 | 12 | 9 |
| 81 | 0.935 | 21 | 20 | 16 | 12 | 9 |
| 82 | 0.950 | 20 | 18 | 13 | 11 | 9 |
| 83 | 0.965 | 18 | 16 | 13 | 11 | 6 |
| 84 | 0.981 | 16 | 15 | 12 | 9 | 6 |

**What it says.** The line that matters is 69 seeds: above it R1.11 asks Luan.
- 68 of 84 or more: at most 69 with N0 planned at .25. (3 or more of 17 in the pilot would raise N0 above .25, and the size with it.)
- 60 to 67: at most 69 only if the pilot's N0 arms solve few seeds: at most 2 of 17 at 67, 1 of 17 from 61, 0 of 17 at 60.
- 47 to 59: over 69 even at 0 of 17, because A0's own bar alone passes it (80 at 59, over 700 at 47). The stop rule still lets the screen
  start there. Rows 48 to 52 were not computed; 47 needs 127 at 0 of 17.

A pilot can also lower A0's plan (S7), never raise it. This is arithmetic on the signed rules. It forecasts no result.

## 5. The screen's own frozen tree (2027-01-02, signed by C and D with S2's dated line)

**The tree.** Commit 84201da55c8505179b6cf964d337c3e157886ec4 of branch `claude/g9-screen-tree-0102` (PR 377): batch 36's joined head 9e88f0003 (PR 368) and, merged on it,
PR 239's head 83be78c9f, which holds PRs 221 and 230. Later commits change only text, and then the blanks.
One file needed a hand: `tests/test_g8_move_gate.py`, a count of modules (430 to 431, for `g9_pilot`). The branch never lands; its parts land by their own pull
requests, 221 not before the growth run's last seed, 230 and 239 not before its verdict. The return path's leg (L6, PR 371) is not in it: it belongs to the campaign.

**Where "landed tree" stood** in sections 1 to 3, the screen alone now uses this tree. After landing, the files below are compared with main. If one differs, the
fixture and S2's check run again there before the pilot takes a size from the screen, and the fixture must give the same numbers on main; if not, the result speaks
of this tree only (B). Pilot and campaign stay on a landed tree. The driver's
rows of seed 9900 at 25 epochs (D) are compared whole too: `/mnt/project-files/g9/screen-kit-0102/c1d-9900-25-epochs-frozen.jsonl`. Compared: everything under `src/`, `native/` and `Cargo.toml`, and the four perception files by hash.

**What was checked on it:** the fixture's hash (equal, also in C's and D's containers), S2's five rows (equal, section 3), the concerned tests and the gates. C found `import_manifest`
red: the driver named the native build in a way the gate can't follow. Repaired in PR 230 on 2027-01-02; no number moves.

**How it starts.** `/mnt/project-files/g9/screen-kit-0102/` holds `prepare.sh` (makes this tree in a container, with the native build and the two `.pt` files, by hash),
`start_screen.py` (one command: the eight seeds, the log of exit codes, the cost pauses), `backup.sh` and the table of what is open. The start script refuses a tree that
isn't the commit it is given, and a container with another Python, numpy or torch than the one it names (D). It never prints an outcome. It repeats no seed by itself.

**Three notes for whoever runs it (reviewer E, 2026-12-28).**
- A run killed before its seed file's first line leaves a file that `--again` can't read. Move it to `parts/` by hand and write that down.
- `compare` may refuse when the finished file made first answers void that the cut run still held. Read its reason before anything else.
- An error of the reader inside `drive_lines`' slicing marks the seed as failed. Look at the row first.

**The time.** Section 1's 500 s an arm comes from c1d. The sign-off text's own cost paragraph gives 2.3 to 3 core-hours a seed on M1, from the confirmation's
rehearsal: 18 to 24 for the screen. So A, B, C and D moved the limits before the start (section 1, lines of 2027-01-02).
