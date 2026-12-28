# G11 scale run: cloud DEV look, 2026-12-16 (direction only, not a claim)

Driver `instruments/g11_scale_run.py` at a1aa2434c (PR 118), base main 1791791e. Cloud: 4-core Xeon, 15 GB,
CPython 3.15.0b4t, BLAS/OpenMP/torch threads 1 (as reported by each worker), device cpu, seed 0 (development), T = 40,
J = 4 + 1 per restart, 3 restarts. Raw: `SCALE-RUN-DEV-1216.json`. Wall time about 20 min.

## Never-forget (structure)

NF_STRUCT **PASS on all 12 restarts** (2,560 / 1e4 / 1e5 / 3e5, 3 each): every restored reservoir, born at n and
grown by 4-6 joins, continued bit-identically to its never-stopped twin over 12 percepts. Every close() wrote
its record; no SAVE_FAILED.

## Medians over the chain (4 processes per size)

| n | wake tick | fingerprint | percept | join (draw + apply) | night flush | save bytes | restart construct | peak RSS |
|---|---|---|---|---|---|---|---|---|
| 2,560 | 0.025 s | 0.006 s | 0.001 s | 0.035 s (0.003 + 0.032) | 0.03 s | 0.7 MB | 2.2 s | 1.47 GB |
| 1e4 | 0.051 s | 0.026 s | 0.005 s | 0.147 s (0.010 + 0.137) | 0.11 s | 2.8 MB | 2.5 s | 1.47 GB |
| 1e5 | 0.498 s | 0.384 s | 0.073 s | 2.09 s (0.20 + 1.88) | 1.33 s | 29 MB | 7.9 s | 2.10 GB |
| 3e5 | 1.62 s | 1.28 s | 0.24 s | 6.51 s (0.58 + 5.94) | 4.16 s | 89 MB | 22.0 s | 3.65 GB |

Exponents (whole span, bootstrap interval over the process repeats): wake tick 0.89 [0.88, 0.91], fingerprint 1.12
[1.10, 1.14], percept 1.12, join 1.11 [1.10, 1.13] (draw 1.17, apply 1.10), night flush 1.05, save bytes 1.01.
**Findings printed:** DENSE on wake tick, fingerprint, percept, join, night flush and restart construct (each
follows the units that exist). No SUPERLINEAR, no MACHINE or CODE limit.

## For the PC run at 1e6 (projection from these slopes, not a measurement)

Wake tick about 5.4 s (fingerprint about 4.3 s of it), one join about 22 s, night flush and save about 14 s and
300 MB each, restart construct about 70 s, peak RSS about 9 GB (plus the continuation twin). One 1e6 chain about
25 min; the whole five-size run about 35-45 min. EXTRAPOLATION (report-only): at 1e9 units, linear, a wake tick
about 5,400 s and about 7 TB of RSS on today's path.
