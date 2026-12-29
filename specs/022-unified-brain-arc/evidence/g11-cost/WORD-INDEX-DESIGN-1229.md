# The word index: a read works out only the units whose words are present (row G11, r1, 2026-12-29)

Off by default. `shared_home.teach(words=True)`, and `night_practice(words=True)` through it, sets
`grown_code.WORD_INDEX` for the process; the start row then says `"words": "index.v1"`. Code: `_lines_needed`, `_word_index`,
`_within_reach`, `every_unit` in `growth/grown_code.py`. (P3: owner = thread "Make saved-answer checks
affordable at scale"; expires 2027-02-28, by then on for practice or gone.)

**Why.** Every lesson and every read on all units times each unit in the brain, heard or not: 0.4 s a text at 2,401 units, 2.3 s at
9,403 (SAVED-CHECK-DESIGN-1228.md, section 8). Nearly all of those units can't fire on that text, because a unit that growth makes
fires only when all its words are present. A counted run's lessons, and the eight whole reads of every
saved-answer check, pay for them all.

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

**What stays as large as the brain**: sorting and listing the units, one feed column per unit, the port's list of arrivals. Small per
unit, to be measured.

**Not touched**: `latency`, `latencies`, `_drive`, `_psp`, `segment_psp` and the rest of the capacity table's pinned functions.
`_latencies` and `kept_latencies` are not in that list.

**Owed**: its tests, and its cost at 2,401 and 9,403 units (tests are paused until 03:00Z, 2026-12-29).
