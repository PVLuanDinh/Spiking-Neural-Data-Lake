# Memory units: the counted run's program, tried once from end to end (2026-12-28)

Exploratory, used seed 9900, never evidence. Rows: `run-practice-f256-9900.jsonl`, `run-practice-f16-9900.jsonl`. No seeds are claimed.
The f256 rows come from run.py 26ba7af22409. The version here (a2033627751e) differs in one point: `--check` skips the second start when a seed
passes its first attempt (it stopped there on f16, which was then run again from nothing).
Later versions add the 28 seeds, their guard and the exit codes; the f16 rows with them are the same to the bit.

**B's equality check holds.** Autapse started from the shared first 480 lessons, with its source named only after the copy, and autapse
started from nothing give the same nine units, the same learned state (weights, inverse, running means) and the same 32 answers and
drives, to the bit. So the first 480 lessons may be shared. The scratch actor behind `none`, the slow pool and the cleared arm also
equals the Brain to the bit, both without units and with nine autapse units.

**f256, right answers of 32** (solved = 29):

| arm | right | arm | right | arm (reported only) | right |
|---|---|---|---|---|---|
| none | 14 | lif | 16 | static | 14 |
| alif | 32 | autapse.cut | 16 | alif, shuffled / random | 16 / 26 |
| autapse | 32 | dendritic.cut | 16 | autapse, shuffled / random | 32 / 32 |
| dendritic | 32 | cleared: alif / autapse / dendritic | 15 / 14 / 14 | dendritic, shuffled / random | 11 / 32 |
| slow pool 0.999 | 28 | | | | |

f16: the first attempt passes, 32 of 32, so nothing grows. That a failed f16 seed grows in every arm was seen only with 32 lessons in place of 480.

**To know when reading.** Three random word sets out of three nearly or fully solve it here, as in the first practice: the result's first
line stands. static equals `none` to the bit (its units never fire at the probe), and lif equals autapse.cut to the bit, so on this
seed those pairs are one arm each.

**Cost, measured.** One f256 seed takes 1,863 CPU seconds for the needed arms and 1,365 for the reported seven; one f16 seed 36 when it
passes at once. That is 14.5 + 3.0 + about 1 = about 18.5 core-hours. At most two processes ran at once here; four at once may be slower, so
the figure asked for stays "about 25, stop at 30". The queue starts nothing new once 26 are used.

**The queue and the reader** (`run.sh.txt`, `read.py.txt`) were tried on made-up rows: a stopped seed runs again and is compared, a missing seed, a
missing arm or a changed second run is refused, the stop at 26 works, an error of the program is not started again, a half line is skipped and
said, two different codes are refused, and P5's two sentences come out as section 5 says.
If no kind passes, the first line says so instead of the fixed sentence.
