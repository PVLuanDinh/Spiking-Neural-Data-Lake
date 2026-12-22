# T4's wiring half on H01's kernel: the counted read (2026-12-22)

**Status: the author's reading, NOT CONFIRMED. A and B confirm it before it is called a result.**

One run, no stop, on commit 01a2d32395712a8572fc209c358d1612c8ce13df, 19:23Z to 20:50Z, by the larger-N row
(`LARGER-N-ROW-DRAFT-1222.md`) and its dated line. N 25,000, M 126,511, networkx 3.6.1. Output:
`counted-10090-RESULT.json` (sha256 ab82f640212a79179262c64e38e0bd0154d8da7a1ceed7dc437969e4c23c54ca). `counted-10090-draws.txt`
has two lines with the same arguments, which is one read. **Spent: 10090, 13300-13307, 13310-13317 and the confirmatory arm seeds
13210-13217.**

**Instruments, before the draw:** IR1 passes (NMI 0.993-0.995, bar 0.9; 0.774-0.778 without the finishing step). IR2 passes
(the output does not store its finished t; the plain t is -1.73).

Mean Q over the 8 arm seeds:

| arm | finished (decides) | plain | RULE minus arm, finished: mean, SD |
|---|---|---|---|
| RULE | 0.5983 | 0.5971 | |
| RANDOM | 0.2975 | 0.2589 | 0.3008, 0.0026 |
| RANDOM-SEQ | 0.3076 | 0.2824 | 0.2907, 0.0028 |
| FLAT-KERNEL | 0.3102 | 0.2850 | 0.2881, 0.0031 |
| NO-LAYER | 0.5954 | 0.5942 | 0.0029, 0.0036 |
| DIST-ONLY | 0.5983 | 0.5971 | 0 (the same graphs, beta = 0) |

| verdict (bar t > 1.895) | finished t | plain t | reading by the row's rules |
|---|---|---|---|
| RULE > RANDOM | 327.5 | 374.1 | MET |
| RULE > RANDOM-SEQ | 295.6 | 287.9 | MET, so **RULE is credited** |
| distance | 261.1 | 231.1 | MET |
| layer | 2.26 | 1.72 | MET finished, NOT MET plain: **NOT CLAIMED**, depends on the search, inconclusive, deletes nothing |
| shared-partner | 0 | 0 | untested (beta = 0), not a null |

IMPOSED at k = 8 was refused by the count limit, so G-R9 (vii) is untested at the engine's column size. The k* = 25
secondary scored 0.999 for IMPOSED and for its random control alike; that is set by the construction and decides nothing.

**What it says.** On one substrate draw, H01's measured fall-off with distance, applied to a flat sheet, wires groups far
more modular than random graphs of the same size. The lead comes from distance: a flat kernel loses nearly all of it.

**What it does not say.** Nothing about layers or shared partners. Local wiring on a sheet is expected to be modular, so this
is no evidence that the brain works better with it; T4's task half is G9's. The kernel is from one tissue sample,
is extrapolated beyond 200 um of depth, and M is a lower bound. The layer difference (0.0029) is below the 0.0064 the row
gave as the smallest effect at power .8 on a made-up kernel.
