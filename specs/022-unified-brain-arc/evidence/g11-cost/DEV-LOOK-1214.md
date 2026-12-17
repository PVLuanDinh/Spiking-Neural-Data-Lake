# G11 / T142 -- DEV look, 2026-12-14 (cloud, report-only)

> **Re-run 2026-12-14 after the review folds** (reviewers A and B: `reservoir.join_s` added, the real restore
> through `restore_outcomes`, flags on the larger of the two exponents, build/save/restore timed over reps). The
> numbers below are the re-run's; the first run's are in git history (`dad5adc90`).
>
> **Report-only. Not a claim.** One seed (0, a development seed), one cloud machine, before the pre-registration
> (`PREREG-G11-DRAFT.md`) is frozen. These numbers set no bar and decide nothing. The sizes 1e6 (and a repeat of
> 1e5 and 3e5) go to the owner's PC.

## Platform

- Cloud container, Intel Xeon @ 2.10 GHz, 4 cores, 15 GB RAM, Linux.
- CPython 3.15.3 free-threaded (uv-managed), numpy 2.5.5; `_native` built locally with maturin.
- Base `697c0961`; the instrument as committed beside this file (folds in `3a861063`).
- Tests and this look ran with `_native` built and on CPython 3.15.3t (free-threaded).
- Command (3 min 14 s wall; a gate-test pytest ran on another core at the same time):

      python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000 --reps 3 --out dev.json

  The raw result is `DEV-LOOK-1214.json` beside this file.

## Numbers

L = 4 labels, ACTIVE = 64 reader inputs, reps = 3 (time is the fastest of 3; build, save and restore are now timed
over reps too). Slope is per added unit; intercept is the fixed overhead (S2's method). "exp" is the log-log
exponent over all four sizes; "top" is the exponent between 1e5 and 3e5. The flags read the larger of the two.

| Metric | 2,560 | 1e4 | 1e5 | 3e5 | slope / unit | intercept | exp | top |
|---|---|---|---|---|---|---|---|---|
| `reservoir.build_s` | 0.0279 | 0.092 | 1.62 | 5.37 | 1.81e-05 s | -0.0877 | 1.13 | 1.09 |
| `reservoir.bytes` | 3.6e+06 | 1.46e+07 | 1.52e+08 | 4.45e+08 | 1,480 B | 6.88e+05 | 1.01 | 0.979 |
| `reservoir.join_s` (one added unit) | 0.051 | 0.217 | 3.81 | 10.7 | 3.58e-05 s | -0.00758 | 1.15 | 0.935 |
| `reservoir.percept_s` | 0.00131 | 0.00498 | 0.0807 | 0.226 | 7.58e-07 s | 4.2e-05 | 1.11 | 0.937 |
| `reservoir.active` | 391 | 1,519 | 14,925 | 44,832 | 0.149 | 9.23 | 0.995 | 1 |
| `reservoir.quiet_percept_s` (0 active) | 0.000947 | 0.00338 | 0.0483 | 0.157 | 5.26e-07 s | -0.00192 | 1.09 | 1.07 |
| `reader.bytes` | 6.57e+05 | 2.58e+06 | 2.56e+07 | 7.76e+07 | 259 B | -7.17e+04 | 1 | 1.01 |
| `reader.answer_s` (64 active) | 0.002 | 0.00841 | 0.0852 | 0.25 | 8.33e-07 s | 0.000458 | 1.01 | 0.98 |
| `reader.answer_peak_bytes` | 2.04e+05 | 1.1e+06 | 1.19e+07 | 3.59e+07 | 120 B | -1.03e+05 | 1.08 | 1.01 |
| `reader.teach_s` | 0.00303 | 0.012 | 0.128 | 0.301 | 9.96e-07 s | 0.00811 | 0.978 | 0.778 |
| `reader.teach_bytes_per_item` | 1.63e+05 | 6.32e+05 | 6.3e+06 | 1.89e+07 | 63 B | 1.59e+03 | 0.998 | 1 |
| `save.reservoir_s` | 0.0173 | 0.0714 | 0.944 | 3.01 | 1.01e-05 s | -0.0305 | 1.09 | 1.05 |
| `save.reservoir_bytes` | 1.75e+05 | 6.59e+05 | 6.51e+06 | 1.95e+07 | 65 B | 8.55e+03 | 0.99 | 0.999 |
| `save.reader_s` | 0.0207 | 0.0709 | 0.514 | 1.52 | 5.02e-06 s | 0.0136 | 0.894 | 0.987 |
| `save.reader_bytes` | 6.61e+05 | 2.12e+06 | 1.55e+07 | 4.6e+07 | 152 B | 3.98e+05 | 0.885 | 0.991 |
| `restore.kernel_s` | 0.000998 | 0.00136 | 0.00498 | 0.0113 | 3.45e-08 s | 0.0011 | 0.517 | 0.749 |
| `restore.reader_s` | 0.0135 | 0.0634 | 0.422 | 1.23 | 4.06e-06 s | 0.0136 | 0.924 | 0.975 |

`restore.reservoir_s` is absent: the restore refused at every measured size, and a refusal's time is left out.

## Findings the instrument printed

- **RESTORE_REFUSED at 2,560, 1e4, 1e5 and 3e5**, every time with
  `REFUSED: reservoir record bound to another ['params_crc', 'input_crc']`. The born-size control (256) was
  accepted. Reported, not worked around.
- **DENSE:** `reservoir.join_s` (1.15), `reader.answer_s` (1.01), `reader.answer_peak_bytes` (1.08),
  `reader.teach_s` (0.98), `reader.teach_bytes_per_item` (1.00) and `reservoir.quiet_percept_s` (1.09). Each was
  measured at a fixed count, and each still grows with the units that exist. The lowest DENSE-set reading at
  either exponent was `reader.teach_s`'s top pair, 0.78; none fell near the 0.5 bar.
- **The join (new):** one added unit costs about 3.6e-5 s per existing unit (0.05 s at 2,560, 10.7 s at 3e5).
  Summed over the fitted slope, growing one unit at a time from 0 to 3e5 would take about 1.6e6 s (about 19
  days) of join time alone: total growth cost would go as N^2 once T117a wires the join into the grower. Every join was applied; none refused.
- **The reader's DENSE readings partly reflect its input format:** `respond` and `interact` take a dense list of n
  values, and `interact` keeps a copy through `_remember`, so the interface itself pays n per call.
- **SUPERLINEAR:** none at either exponent. The highest was `reservoir.join_s` at 1.15 (whole span). In the first
  run `save.reservoir_s` read 1.35 between 1e5 and 3e5 (single-shot timing); timed over reps it reads 1.05.
- **UNCONSTRUCTED:** none. Every size up to 3e5 was built.

## What this look does not say

- Nothing about 1e6; that is the PC run.
- No claim about the slopes: one seed, one platform, one label count.
- `restore.reservoir_s` is not reported: every resized restore refused. `restore.kernel_s` is what the size-neutral
  part of a restore would cost.
- `reservoir.join_s` leaves out the join's ledger row and feed-column retirement (PREREG section 10, item 6). The
  19-day figure sums the fitted slope within the measured range; it is not a forecast past 3e5.
