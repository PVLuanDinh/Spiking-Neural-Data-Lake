# The word index: a read works out only the units whose words are present (row G11, r1, 2026-12-29)

**REMOVED, agreed by A and B 2027-01-01: at 2,520 units it saves nothing in the one large brain we have.** In the finished brain with 25 rules (2,520 units, practice, the
run named in SAVED-CHECK-DESIGN-1228.md section 8), 800 kept questions on all units took 23.5 core-seconds without it and 22.1 with it, on own units 10.7 and 10.7, inside the scatter
of the runs. It works there as built (210 of 2,520 units looked at). But `kept_latencies` already times each text once for a given set of units, and the 3,200
kept questions are only 288 different texts. In the stack samples of a whole rule learned there, all timing of units was 4 % of the time: no index can save more.
The tables below came from a made-up population where every text was new. Should a brain hold many problems with texts of their own, this text and
its code (8b1983b67, on main since batch 27) are where to start again. The text below is history.

Off by default. `shared_home.teach(words=True)`, and `night_practice(words=True)` through it, sets
`grown_code.WORD_INDEX` for the process; the start row then says `"words": "index.v1"`. Code: `_lines_needed`, `_word_index`,
`_within_reach`, `every_unit` in `growth/grown_code.py`. (P3: owner = thread "Make saved-answer checks
affordable at scale"; expires 2027-02-28, by then on for practice or gone.)

**Why.** Every lesson and every read on all units times each unit in the brain, heard or not. Nearly all of them can't fire on that
text, because a unit that growth makes fires only when all its words are present.

**What must hold: every latency stays equal to the bit.** A unit is left out only when it is certain that it can't fire.

1. Text ranks are whole numbers and no two are the same, so at one step the arrivals of a text have different ages of 1 or more.
   The most that a set of input lines can drive is then: largest weight at age 1, next at age 2, and so on. A
   weight below 0 only takes away.
2. From this bound each unit gets the lines it can't do without: the threshold is out of reach while any one of them is silent. A
   line sounds when its rank is below the longest window. For the units that growth makes that is usually every word they hear.
3. A unit with no such single line gets a set of lines of which at least one must sound.
4. The bound must stay under the threshold by 1e-9 of the threshold plus all weights, far above rounding.
5. Always worked out: a unit whose threshold is 0, below 0 or not finite; one with an answer on its way back to it (return
   port); every unit, when a text's ranks don't meet point 1.
6. What is left is timed by the same code as before. Units with links and lists of units (a brain
   that holds memory units) don't use the index.

The index stands for one tuple of units, as the kept latencies do, so any new, silenced or changed unit makes a new one. What a unit needs is
kept by its weights, threshold and the time constant, so only units with new values are worked out again.

**The last read of a counted run goes without it.** `saved_reads_settle(whole=True)` works out every unit and takes no answer
kept before (`every_unit`), so what a run says about kept answers doesn't rest on this shortcut. Two limits (reviewer E): that read
needs the saved-answer check on, so a counted run with `words=True` needs `saved=True` too; and it covers plain problems only, a
group's answers are read through the index. The
saved-answer check's alarm texts do use it: that alarm looks for units heard outside their scope, not for a wrong index.

**Measured** (one cloud run, 03:09Z, medians of 3; one hand-placed problem hears 103 units of a SHARED population, the others are
word units for 200 five-word texts; 64 texts):

| units in the brain | 64 texts on all units | with the index | full saved-answer check | with the index | limited check | with the index |
|---|---|---|---|---|---|---|
| 199 | 0.69 s | 0.64 s | 0.79 s | 0.81 s | 0.19 s | 0.19 s |
| 2,401 | 1.91 s | 1.31 s | 0.97 s | 0.88 s | 0.38 s | 0.29 s |
| 9,403 | 5.73 s | 3.16 s | 1.62 s | 1.25 s | 0.90 s | 0.62 s |

Timing the units alone is about 9 times faster (11 to 1.3 ms a text at 2,401 units; 44 to 5 ms at 9,403): about one unit in eleven is
looked at. But it was only a third to a half of a read on all units, so such a read gets a third to 45% faster and **does not stay
flat as the brain grows**. What still grows: the feed columns, the lists with one entry for every unit, and
the port's list of arrivals. Below about 200 units the index saves nothing worth having. What a whole growth saves was not measured.

**Not touched**: `latency`, `latencies`, `_drive`, `_psp`, `segment_psp` and the rest of the capacity table's pinned functions.
`_latencies` and `kept_latencies` are not in that list.

**Measured again with PR 304 in** (39c65be6b on batch 27, 05:25Z, same script, one cloud run). Its repair stops a read from cutting out the columns of fired units its
problem doesn't hear, so the index counts for more:

| units | 64 texts on all units | with the index | on own units, with it | full check | with the index | limited check | with the index |
|---|---|---|---|---|---|---|---|
| 2,401 | 1.54 s | 0.92 s | 0.60 s | 0.92 s | 0.77 s | 0.32 s | 0.24 s |
| 9,403 | 4.27 s | 1.68 s | 0.61 s | 1.38 s | 0.98 s | 0.71 s | 0.39 s |

So a read on all units takes 40% less time at 2,401 units and 61% less at 9,403. At 199 units the runs scatter too much to tell.

**Tests** (03:01Z to 03:10Z): all of tests/test_grown_code.py and tests/test_saved_reads.py passed; two whole small growths with and without
the index ended with equal exams, rows, units and weights.

Run once more by hand with the index switched on, and passed: two problems taught at night seven lessons a tick (equal to the run without
it), and a night that builds a pairs group, then a problem grown beside it.

**Owed**: the time a whole growth takes with it.
