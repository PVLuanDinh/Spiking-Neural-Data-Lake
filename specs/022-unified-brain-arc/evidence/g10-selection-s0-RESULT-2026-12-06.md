# G10 selection row, S0 logging replay: RESULT (one re-run, 2026-12-06 ~20:45-21:50Z). Report only

Criteria: selection row r1 (PR 28 6cebe3e0, section 3, causes A-F) + dated re-run line f2550f01. Instrument
PR 44 e1ba3a34 (`g10_selection_s0.py`, blob 85d2c841), overlaid alone on the spent tree c3c461e5 in a scratch
worktree (_native 62bb43d4). Stored rows: `g10-capacity-why-not-learned-nb/rows-992{2,3}.jsonl` (N-B, SPENT).
Rows: `g10-selection-s0/s0r-992{2,3}.jsonl`; reading `g10-selection-s0/reading.json` (script
`/mnt/project-files/g10/selection-s0-reading.py`, stdlib). Author's reading; awaiting A+B. Nothing to Luan before.

## Identity and agreement (gate for reading any field)
- 64/64 runs byte-identical to the stored N-B rows. Deposit outcomes observed from out before/after: applied
  7,010,874, clipped (sign bound) 168,131, skipped 0, mismatch 0. Reader passed.
- 42 of 64 runs have a lift (matches N-B). Max |grown out| 89.96 (w_max 4.0; no band on this tree).

## Causes (rules written before data)
| Cause | Count | By the rule |
|---|---|---|
| A. fire on all 4 items + per-item e spread <= one step | fires on all 4: 47 of 50 lifting units; spread: NOT MEASURED (see gap) | NOT MEASURABLE (script's "not supported", 0/42, is an artefact of the gap) |
| B. uncentred reward (mean term > covariance term) | 115 of 115 lifting unit-labels | SUPPORTED (expected by construction, fold 1; claims nothing alone) |
| C. the old leading label wins > half after the lift | 17 of 42 runs (share 0.469-0.515 on 34; 8 runs no trial before the lift) | NOT SUPPORTED (shares sit at ~0.5: no label dominates) |
| D. a mask freezes links | 0 neuron, 0 line, 890,100 none | RULED OUT on this figure |
| E. weights at a bound | clip majority 0 of 42 runs (max clip share 0.246) | NOT SUPPORTED (sign clip only; band clip not on this tree) |
| F. signs the readout cannot take | not read in S0 | owed step |

## Instrument gap (disclosed, builder's fault)
The per-item e table (`items`) is empty in all 64 rows. The hook keyed per-item e on the stimulus only when
`interact` received a str, and recorded nothing otherwise; the cause (stimulus type on this path, or deposits
outside the `interact` window) is not confirmed. The red set did not cover it. So cause A's spread half is not
measured, and A is reported NOT MEASURABLE, never "not supported". Spent rows are not re-run. The per-unit,
per-label latency counts (`units[].latencies`) are present but are not per item, so they do not stand in.

## Consequence by section 4 (S1, each only after A+B confirm)
- B supported -> arms 1a (error-gated) and 1b (global centring), each judged alone on the same 64 spent runs, band
  ON, adoption rule as written. B is supported by construction, so it moves to S1 only on its arm's result.
- A: not decided here. Whether A goes to G3's unit-source row needs the spread; that needs a fix plus a fresh
  read, which is the reviewers' call.
- C, D, E: no S1 arm. F: owed.

Platform key: Linux 6.18.44, py 3.14.6t, numpy 2.5.5/scipy 1.18.1 openblas 0.3.34.237.2, _native sha 62bb43d4.
