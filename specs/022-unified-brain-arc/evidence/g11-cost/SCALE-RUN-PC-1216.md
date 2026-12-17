# G11 scale run: the owner's PC, 2,560 to 1e6 units (2026-12-16), report-only

Driver `instruments/g11_scale_run.py` at tree c73bf2029 (PR 118; tree unchanged after the run), brain seed **960001**
(SEEDS.md line 179), lane g11-1216, scratch NORD_HOME on D:, guard on. Windows 11, Intel (28 logical cores), 34 GB RAM
(21.5 GB free at start), CPython 3.15.3t, numpy 2.5.5, BLAS/OpenMP/torch threads 1 (reported by every worker),
device cpu. 06:38-07:12 CST, **34 min**, rc 0. Raw: `SCALE-RUN-PC-1216.json` (copied byte for byte from the run).
One seed, one platform: not a claim.

## Never-forget (structure): PASS 15/15

Every restart at every size, 1e6 included, restored the reservoir (born at n, grown by 4-7 joins) with the same n
and the same joins, and it continued bit-identically to its never-stopped twin over 12 percepts. Every close()
wrote its record; no SAVE_FAILED, no MACHINE or CODE limit.

## Medians over each 4-process chain

| n | wake tick | fingerprint | percept | join (draw + apply) | night flush (bytes) | restart construct | peak RSS |
|---|---|---|---|---|---|---|---|
| 2,560 | 0.040 s | 0.005 s | 0.001 s | 0.025 s | 0.02 s (0.7 MB) | 2.2 s | 1.70 GB |
| 1e4 | 0.058 s | 0.021 s | 0.002 s | 0.107 s | 0.08 s (2.8 MB) | 2.4 s | 1.74 GB |
| 1e5 | 0.345 s | 0.256 s | 0.030 s | 1.39 s (0.12 + 1.27) | 0.93 s (29 MB) | 5.8 s | 2.34 GB |
| 3e5 | 1.08 s | 0.875 s | 0.108 s | 4.51 s (0.30 + 4.19) | 2.9 s (89 MB) | 15.0 s | 3.93 GB |
| **1e6** | **3.98 s** | **3.45 s** | **0.49 s** | **16.5 s (1.09 + 15.4)** | **10.6 s (300 MB)** | **69 s** | **9.38 GB** |

At 1e6 the sleep-entry tick (which flushes the reservoir) took 11.8 s; an ordinary sleep tick 0.014 s. The scratch
lake reached 1.38 GB over the 4-process chain (append-only; every start replays it).

Exponents (whole span / top pair; interval over process repeats): wake tick 0.78 / 1.08, fingerprint 1.10 / 1.14,
percept 1.14 / 1.25, join 1.09 / 1.08, night flush 1.02 / 1.08, flush bytes 1.01, restart construct 0.55 / 1.27,
peak RSS 0.26 / 0.72 (a 1.7 GB brain floor). **Findings:** DENSE on wake tick, fingerprint, percept, join, night
flush and restart construct. No SUPERLINEAR (bar 1.5), though the restart construct's top-pair 1.27 is the
steepest and the one to watch.

## Reading (facts on today's path, no verdict)

- **A brain carrying a 1e6-unit reservoir runs, saves and restarts without losing anything**, in 9.4 GB and about
  4 s per wake tick. 87% of that tick is the per-percept fingerprint, not the percept (0.49 s).
- **Growth by joins does not reach 1e6.** One join is 16.5 s at 1e6, 93% of it `apply_join` (list copies, full
  recompile, two sorted fingerprints); the A4 coin draw is 1.1 s. Summing about 1.65e-5 s per existing unit from
  256 to 1e6 gives about 8e6 s, about 3 months. The ranked options are SCALE-RUN-DESIGN-1216.md section 10.
- **Each night writes the whole grown structure:** 300 MB and 10.6 s at 1e6 (binary checkpoint: restart row).
- **Restart at 1e6 is 69 s**, and its top-pair exponent (1.27) is the largest measured: lake replay grows with
  the append-only lake as well as with n.
- EXTRAPOLATION (report-only, labelled): at 1e9 units, today's path would need about 900-4,000 s per wake tick
  (power law / linear) and 57 GB to 7.7 TB of RAM; a join 4.6-8.5 h.

Not read: a learned answer kept at scale (nothing on main reads the reservoir; design section 4).
