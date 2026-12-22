# T4's wiring half on H01's kernel: the counted read (2026-12-22)

**Status: CONFIRMED by reviewers A and B, 2026-12-22.** T4's wiring half passes.

One run, no stop, on commit 01a2d32395712a8572fc209c358d1612c8ce13df, 19:23Z to 20:50Z, by the larger-N row
(`LARGER-N-ROW-DRAFT-1222.md`) and its dated line. N 25,000, M 126,511, networkx 3.6.1. Output:
`counted-10090-RESULT.json` (sha256 ab82f640212a79179262c64e38e0bd0154d8da7a1ceed7dc437969e4c23c54ca). `counted-10090-draws.txt`
has two lines with the same arguments, which is one read. **Spent: 10090, 13300-13307, 13310-13317 and the confirmatory arm seeds
13210-13217** (SEEDS.md lines 213 to 215). Before today 13210-13217 had no board line of their own, only G7's reserved
block; a future row claims its arm seeds by line.

**Instruments, before the draw:** IR1 passes (NMI 0.993-0.995, bar 0.9; 0.774-0.778 without the finishing step). IR2 passes
(finished t -0.28, mean difference -0.00015, SD 0.0015; plain t -1.73). The output stores only that it passed; A and B
each recomputed the finished t from the saved graphs.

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

IMPOSED at k = 8 was refused by the count limit, so G-R9 (vii) is untested at the engine's column size; the
coordinator reports that to the owner by name. The k* = 25 secondary scored 0.999 for IMPOSED and for its random control alike; that is set by the construction and decides nothing.

**What it says (reviewer A's sentence).** On one substrate draw, 25,000 placed units wired by the rule, with H01's distance
fall-off from one tissue sample, are more modular than randomly attached units (Q 0.598 against 0.298 and 0.308). The
distance term earns that lead. This was expected from distance alone, and it says nothing about layers, shared partners or
function.

**Limits.** RULE also carries the layer term, so the credited rule is distance and layers together, with the layer part not
shown to add anything. The kernel is measured within 200 um of depth and extrapolated beyond it. M is a lower bound. The
layer difference (0.0029) is below the 0.0064 the row gave as the smallest effect at power .8 on a made-up kernel. The
layer term is deleted only if G9's task half also fails to credit it.
