# Memory units grown through the engine's own path: practice and cost (2026-12-28)

Exploratory, exposed growth seeds 9900 and 9901, never evidence. Code 26d51485 (PR 264; the later commit changes only
`may_fire_on_taught`, which this path does not call). Program `engine_practice.py.txt`, rows `engine-practice.txt`.
Grown units with memory solve it; nothing here shows that growth picked them.

Each run: one Brain in a throwaway home, 480 lessons without units, the exam, nine units grown on failure, the reader starts
over, the next 480 lessons, the exam, then 32 held-out questions (split `future`).

| problem | source | seed | first attempt | after growth | held-out right | CPU seconds |
|---|---|---|---|---|---|---|
| f64 | alif | 9900 / 9901 | failed / failed | passed / passed | 32 / 32 of 32 | 124 / 128 |
| f64 | autapse | 9900 / 9901 | failed / failed | passed / passed | 32 / 32 of 32 | 124 / 132 |
| f64 | dendritic | 9900 / 9901 | failed / failed | passed / passed | 32 / 32 of 32 | 131 / 122 |
| f64 | lif (memory cut) | 9900 | failed | failed | 15 of 32 | 113 |
| f64 | autapse.cut | 9900 | failed | failed | 15 of 32 | 114 |
| f64 | dendritic.cut | 9900 | failed | failed | 21 of 32 | 113 |
| f256 | alif | 9900 | failed | passed | 32 of 32 | 334 |
| f256 | autapse | 9901 | failed | passed | 32 of 32 | 325 |

Not run through the engine: dendritic and the partners at f256, f16 at 480 lessons, the reported arms.

**Cost of the counted run (an estimate from these times).** At f256 the lessons before growth take about 130 CPU seconds
and everything after it about 200. Arms the pass mark needs at f256: none, three kinds, three partners, three cleared, the slow pool.
On 28 seeds that is about 28 core-hours when every arm starts from nothing, and about 18 when the ten arms on the ordinary
pool share their first 480 lessons. f16 adds about 2. The seven reported arms (static, shuffled, random) add about 11 on all 28 seeds, or
3 on eight. So the smallest full run is about 23 core-hours, above the 20 that need a yes first.

**Still to write before that run**: its program, with the cleared arm, the slow pool at decay 0.999 and `none`; none of
the three is in `src/`.
