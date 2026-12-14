# G11 / T142 -- DEV look, 2026-12-14 (cloud, report-only)

> **Report-only. Not a claim.** One seed (0, a development seed), one cloud machine, before the pre-registration
> (`PREREG-G11-DRAFT.md`) is frozen. These numbers set no bar and decide nothing. The sizes 1e6 (and a repeat of
> 1e5 and 3e5) go to the owner's PC.

## Platform

- Cloud container, Intel Xeon @ 2.10 GHz, 4 cores, 15 GB RAM, Linux.
- CPython 3.15.3 free-threaded (uv-managed), numpy 2.5.5; `_native` built locally with maturin.
- Base `697c0961`; the instrument as committed beside this file.
- Command (about 2 minutes wall):

      python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000 --out dev.json

  The raw result is `DEV-LOOK-1214.json` beside this file.

## Numbers

L = 4 labels, ACTIVE = 64 reader inputs, reps = 5 (time is the fastest of 5). Slope is per added unit;
intercept is the fixed overhead (S2's method). "exp" is the log-log exponent over all four sizes; "top" is the
exponent between 1e5 and 3e5.

| Metric | 2,560 | 1e4 | 1e5 | 3e5 | slope / unit | intercept | exp | top |
|---|---|---|---|---|---|---|---|---|
| `reservoir.build_s` | 0.0316 | 0.14 | 1.75 | 5.43 | 1.82e-05 s | -0.0381 | 1.08 | 1.03 |
| `reservoir.bytes` | 3.6e+06 | 1.46e+07 | 1.52e+08 | 4.45e+08 | 1,484 B | 6.88e+05 | 1.01 | 0.979 |
| `reservoir.percept_s` | 0.00148 | 0.00546 | 0.0749 | 0.256 | 8.6e-07 s | -0.00425 | 1.09 | 1.12 |
| `reservoir.active` | 391 | 1,520 | 14,900 | 44,800 | 0.149 | 9.23 | 0.995 | 1 |
| `reservoir.quiet_percept_s` (0 active) | 0.000937 | 0.00336 | 0.0459 | 0.122 | 4.07e-07 s | 0.00102 | 1.04 | 0.888 |
| `reader.bytes` | 6.57e+05 | 2.58e+06 | 2.56e+07 | 7.76e+07 | 259 B | -7.17e+04 | 1 | 1.01 |
| `reader.answer_s` (64 active) | 0.00209 | 0.00822 | 0.0863 | 0.261 | 8.72e-07 s | -0.000481 | 1.02 | 1.01 |
| `reader.answer_peak_bytes` | 2.04e+05 | 1.1e+06 | 1.19e+07 | 3.59e+07 | 120 B | -1.03e+05 | 1.08 | 1.01 |
| `reader.teach_s` | 0.00298 | 0.0124 | 0.132 | 0.31 | 1.03e-06 s | 0.00824 | 0.986 | 0.78 |
| `reader.teach_bytes_per_item` | 1.63e+05 | 6.32e+05 | 6.3e+06 | 1.89e+07 | 63 B | 1.58e+03 | 0.998 | 1 |
| `save.reservoir_s` | 0.0176 | 0.065 | 0.944 | 4.17 | 1.41e-05 s | -0.153 | 1.15 | 1.35 |
| `save.reservoir_bytes` | 1.75e+05 | 6.59e+05 | 6.51e+06 | 1.95e+07 | 65 B | 8.55e+03 | 0.99 | 0.999 |
| `save.reader_s` | 0.0276 | 0.0942 | 0.546 | 1.69 | 5.56e-06 s | 0.0167 | 0.844 | 1.03 |
| `save.reader_bytes` | 6.61e+05 | 2.12e+06 | 1.55e+07 | 4.6e+07 | 152 B | 3.98e+05 | 0.885 | 0.991 |
| `restore.reservoir_s` (to refusal) | 0.00486 | 0.0046 | 0.0125 | 0.0361 | 1.07e-07 s | 0.0035 | 0.418 | 0.963 |
| `restore.kernel_s` | 0.0023 | 0.00265 | 0.0117 | 0.0393 | 1.25e-07 s | 0.00104 | 0.599 | 1.1 |
| `restore.reader_s` | 0.0196 | 0.0662 | 0.483 | 1.64 | 5.45e-06 s | -0.00941 | 0.916 | 1.11 |

## Findings the instrument printed

- **RESTORE_REFUSED at 2,560, 1e4, 1e5 and 3e5**, every time with
  `REFUSED: reservoir record bound to another ['params_crc', 'input_crc']`. The born-size control (256) was
  accepted. Reported, not worked around.
- **DENSE:** `reader.answer_s` (exp 1.02), `reader.answer_peak_bytes` (1.08), `reader.teach_s` (0.99),
  `reader.teach_bytes_per_item` (1.00) and `reservoir.quiet_percept_s` (1.04). Each was measured at a fixed active
  count, and each still grows with the units that exist.
- **SUPERLINEAR:** none. The highest exponent was `save.reservoir_s` at 1.15 (1.35 between 1e5 and 3e5); worth
  watching at 1e6.
- **UNCONSTRUCTED:** none. Every size up to 3e5 was built.

## What this look does not say

- Nothing about 1e6; that is the PC run.
- No claim about the slopes: one seed, one platform, one label count.
- `restore.reservoir_s` is the time to the refusal, not a restore. `restore.kernel_s` is what the size-neutral part
  of a restore would cost.
