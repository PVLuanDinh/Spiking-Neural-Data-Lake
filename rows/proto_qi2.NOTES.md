# Round 7 -- diagnosis of the QI false positives (rows only)

`rows/proto_qi2.py` (UNTRACKED, same reason as proto_qi.py: `tools/p4c_ratchet.py` counts any new `.py` outside the
governed tree) wrote `rows/proto_qi2.out.txt`. It imports the round-6 statistic from `rows/proto_qi.py` unchanged.
Nothing in `src/` or `tests/`. Synthetic data only. 10 seeds per row, `N_NULL` 200, 28-thread pool on the free-threaded
interpreter, `resource:timing` held, total 887 s (D1 174 s). PASS = readable and E > 0.

## D1 -- ablation of x6 (5 ms, G4)

| step | QI pass/10 | QI median E | permutation pass | median T | K | stretches |
|---|---|---|---|---|---|---|
| 0 iid codes, 15 lognormal weights, bursts of 20 bins, no units | 0 | -0.021 | 0 | 574 | 15 | 36 |
| 1 + per-unit Poisson, one fixed rate, 131 units, 4 fixed groups, 180 s | 0 | -0.037 | 0 | 236 | 10 | 36 |
| 2 + lognormal unit rates | 0 | -0.030 | 0 | 252 | 11 | 36 |
| 3 + variable burst length (10-40 bins) | 0 | -0.031 | 0 | 338 | 10 | 36 |
| 4 + quadrant geometry (median split of uniform positions) | 0 | -0.029 | 0 | 318 | 11 | 36 |
| 5 + 308 units | 0 | -0.000 | 0 | 11 | 3 | 36 |
| 6 + 600 s span | 0 | -0.000 | 0 | 26 | 5 | 120 |
| **7 + 20 % uniform background spikes** | **10** | **+0.068** | 10 (E +0.005) | 2316 | 15 | 15664 |
| 8 = row x6 itself | 10 | +0.078 | 7 (E +0.002) | 1666 | 15 | 13645 |
| 7L step 7, stretches of >= 10 bins only (the 100 ms bursts) | 0 | -0.047 | 0 | 81 | 11 | 120 |
| 7S step 7, stretches of < 10 bins only (background chains) | 3 | -0.006 | 2 | 2233 | 14 | 15544 |
| 8L x6, >= 10 bins only | 0 | -0.064 | 0 | 68 | 10 | 120 |
| 8S x6, < 10 bins only | 0 | -0.008 | 0 | 1592 | 13 | 13525 |

**The flip is step 7: adding the 20 % uniform background.** Reading:
- Steps 0-4 fail as an exchangeable-by-construction process must, so the QI generator is not wrong where it was tested
  (a fitted QI chain on i.i.d. codes gives E < 0 at every step with a real structure behind it).
- Steps 5-6 carry no information: at 18 Hz per unit in-burst, 308 units fill all four groups in every bin, so the
  burst is the single code 15 (K = 3-5, T = 11-26, unreadable). The ladder as specified saturates there.
- With the background, the "bursts" (maximal non-silent stretches, no parameter) are 15,664 stretches, of which 120 are
  the planted 100 ms bursts; the rest are chains of chance-adjacent non-silent bins. The pooled table mixes TWO stretch
  populations (dense cores that are mostly code 15, and sparse chains), and a block-pooled quasi-independence fit
  cannot model a mixture: each population ALONE fails (7L 0/10, 8L 0/10, 8S 0/10, 7S 3/10 at E -0.006), the pooled
  table passes 10/10. That is composition heterogeneity across stretches, not within-stretch order.
- A small residual order effect is also present: the permutation null itself reads 10/10 at +0.005 (step 7) and 7/10 at
  +0.002 (x6), against 0/10 at -0.007 on the bin-permuted twin. A real core is flanked by sparse background bins on
  both sides (sparse | dense | sparse), an ENVELOPE inside the stretch.

## D2 -- within-burst law of each generator

(one line per row in the out file; summary) EXCHANGEABLE given burst: a1, a2 (but each burst has its own random unit
composition), a1-R3, a2-R3, c, c4, h, j, x5, x6. Run order i.i.d. no-repeat = the QI law by construction: f, g, x2, x4.
NOT exchangeable: b, b4 (onset-locked windows), d, e (drift), i (PC2 cycle), k (successor map), x1, x3 (planted cycles).

Rows whose expectation changes:
- **d and e** were listed "must FAIL (no succession)". That is a statement about succession, not about exchangeability.
  Without silence the session is ONE burst and the drift is within-burst order: d is not exchangeable, and a
  within-burst test reads it (permutation null 10/10, E +0.061; its bin-permuted twin 0/10). e is too weak to read (1/10).
  Relabel: d "NOT exchangeable (drift): a within-burst test should read it; refuse it on burst structure".
- **a1, a2, x6** "must FAIL" is right for a within-burst ORDER test and wrong for QI as built: the twin of a2, x6, i and k
  (bins permuted inside each burst, a true null for any within-burst statistic) STILL passes QI 10/10 (a2 +0.051,
  x6 +0.062, i +2.05, k +1.16), while the permutation null reads all four twins at 0-2/10. QI also reads which codes
  co-occur in a burst (composition), not only their order.
- **x1** (planted three-phase cycle) is below power (K = 3, T = 72, flicker), not wrong: relabel "planted, unreadable".
- **b** (G2): K = 2, one transition type; a 2-state table carries no order information for any first-order test.

## D3 -- real rows and permuted twins under QI, within-burst permutation, and both on popcount codes

pass/10 (median E); T, K and stretch counts from the QI column. Stretches = maximal non-silent stretches; >=2 runs =
those that carry a transition.

```
row    kind           QI         perm        QIpop      permpop      T   K bursts >=2runs
a1     real    6(+0.004)    0(-0.015)    8(+0.047)    4(-0.003)    730  14   4856     628
a1     twin    2(-0.007)    1(-0.015)    8(+0.028)    1(-0.003)    743  14   4856     628
a2     real   10(+0.052)    4(-0.001)   10(+0.304)    9(+0.010)   1647  14  13668    1456
a2     twin   10(+0.051)    2(-0.004)   10(+0.228)    0(-0.017)   1684  14  13668    1456
a1-R3  real    1(-0.001)    0(-0.002)    0(-0.001)    0(-0.001)  10664  15   8748    4785
a1-R3  twin    0(-0.002)    0(-0.003)    0(-0.001)    1(-0.001)  10679  15   8748    4785
a2-R3  real    1(-0.001)    1(-0.001)    0(-0.000)    0(-0.000)  26151  15  30040   13926
a2-R3  twin    0(-0.001)    1(-0.001)    1(-0.000)    1(-0.000)  26136  15  30040   13926
b      real    0(+0.000)    0(+0.000)       0(nan)       0(nan)     49   2     49      49
b      twin    0(+0.000)    0(+0.000)       0(nan)       0(nan)    244   2     49      49
c      real       0(nan)       0(nan)       0(nan)       0(nan)      0   0     49       0
c      twin       0(nan)       0(nan)       0(nan)       0(nan)      0   0     49       0
d      real   10(+0.081)   10(+0.061)    0(+0.000)    0(+0.000)    399   6      1       1
d      twin    0(-0.002)    0(-0.003)    0(+0.000)    0(+0.000)   5034   6      1       1
e      real    1(-0.009)    0(-0.016)       0(nan)       0(nan)    499   4      1       1
e      twin    1(-0.001)    1(-0.001)       0(nan)       0(nan)   5629   4      1       1
f      real    0(-0.009)    0(-0.016)       0(nan)       0(nan)    449   4      1       1
f      twin    1(-0.001)    0(-0.001)       0(nan)       0(nan)   6324   4      1       1
g      real    0(-0.027)    0(-0.025)       0(nan)       0(nan)    140   4    140      94
g      twin    3(-0.006)    0(-0.005)       0(nan)       0(nan)    639   4    140      94
h      real    0(-0.000)    0(-0.001)    0(+0.000)    0(+0.000)   4026   3   9606    2829
h      twin    0(-0.001)    0(-0.001)    0(+0.000)    0(+0.000)   4032   3   9606    2829
i      real   10(+3.366)   10(+1.261)   10(+0.566)   10(+0.382)    730  15   4856     628
i      twin   10(+2.047)    0(-0.064)   10(+0.179)    0(-0.018)    770  15   4856     628
j      real    0(-0.012)    0(-0.014)    0(+0.000)    0(+0.000)    186   3     94      63
j      twin    0(-0.012)    0(-0.014)    0(+0.000)    0(+0.000)    191   3     94      63
k      real   10(+2.731)   10(+1.570)    0(-0.000)    0(-0.002)   1998   8    400     400
k      twin   10(+1.161)    0(-0.008)    0(-0.001)    0(-0.001)   3431   8    400     400
x1     real    2(-0.025)    2(-0.025)    0(+0.000)    0(+0.000)     72   3     92      30
x1     twin    0(-0.026)    0(-0.024)    0(+0.000)    0(+0.000)     82   3     92      30
x2     real    0(-0.033)    0(-0.034)    0(+0.000)    0(+0.000)     72   3     94      32
x2     twin    0(-0.022)    0(-0.025)    0(+0.000)    0(+0.000)     94   3     94      32
x3     real   10(+1.508)   10(+1.483)    0(+0.000)    0(+0.000)    114   4      1       1
x3     twin    1(-0.003)    1(-0.006)    0(+0.000)    0(+0.000)   1501   4      1       1
x4     real    0(-0.057)    0(-0.086)    0(+0.000)    0(+0.000)    112   4      1       1
x4     twin    1(-0.003)    0(-0.005)    0(+0.000)    0(+0.000)   1493   4      1       1
x5     real    2(-0.006)    2(-0.013)    4(-0.000)    2(-0.005)    738  14   4845     641
x5     twin    2(-0.014)    0(-0.015)    4(-0.000)    2(-0.001)    752  14   4845     641
x6     real   10(+0.079)    7(+0.003)   10(+0.398)    9(+0.014)   1666  15  13645    1470
x6     twin   10(+0.062)    0(-0.007)   10(+0.278)    2(-0.011)   1703  15  13645    1470
b4     real   10(+1.115)   10(+1.072)       0(nan)       0(nan)    135   4     45      45
b4     twin    1(-0.009)    1(-0.012)       0(nan)       0(nan)    544   4     45      45
c4     real    0(-0.016)    0(-0.085)    0(+0.000)    0(+0.000)     42   6     45      18
c4     twin    0(-0.014)    0(-0.052)    0(+0.000)    0(+0.000)     40   6     45      18
```

Reads:
- The permutation null passes every twin at 0-2 of 10 (the null level) and is the only column that does so; QI fails
  the twin on a2, x6, i, k (10/10 each).
- E_popcount vs E_full separates envelope from spatial order. a1, a2, x6: popcount is as large or larger than full
  (QI: a1 +0.047 vs +0.004, a2 +0.304 vs +0.052, x6 +0.398 vs +0.079; permutation x6 +0.014 vs +0.003) so their read is
  envelope. Planted spatial rows lose it: k +2.73 -> 0.00, x3 +1.51 -> 0.00, i +3.37 -> +0.57 (its cycle also has a
  popcount pattern), b4 popcount is a single code (undefined).
- The permutation null passes the planted rows (b4 +1.07, i +1.26, k +1.57, x3 +1.48) and fails the iid / Poisson / R3
  rows (a1-R3 0/10, a2-R3 1/10, h, j), the no-order propagation c4 (0/10), a1 (0/10, E -0.015) and x5.
  Borderline: a2 4/10 at E -0.001, x6 7/10 at +0.003 (the envelope residual above).

## D4

- **b4** (G4, quadrants fire 0,1,3,2 in 80 ms windows, codes 1,2,8,4, three transitions per burst): PASS 10/10 under
  QI (E +1.114) and permutation (+1.072), twin 1/10; **c4** (same units and onsets, no order): 0/10. A 2-state table
  (row b, E = 0.0000 exactly, twin the same) carries no order information for any first-order test.
- **Stretch counts per row** (median; of which carrying a transition): a1 4856 (628), a2 13668 (1456), a1-R3 8748
  (4785), a2-R3 30040 (13926), b 49 (49), c 49 (0), **d 1 (1), e 1 (1), f 1 (1)**, g 140 (94), h 9606 (2829),
  i 4856 (628), j 94 (63), k 400 (400), x1 92 (30), x2 94 (32), **x3 1 (1), x4 1 (1)**, x5 4845 (641), x6 13645 (1470),
  b4 45 (45), c4 45 (16). The rows with no silence (d, e, f, x3, x4) are ONE burst. On the real shapes about 36 / 120
  of the thousands of stretches are the planted bursts; the rest are chance chains of non-silent bins.
