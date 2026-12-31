# G10 selection row, S0 logging replay: RESULT (one re-run, 2026-12-06 ~20:45-21:50Z). Report only

Criteria: selection row r1 (PR 28 6cebe3e0, section 3, causes A-F) + dated re-run line f2550f01. Instrument
PR 44 e1ba3a34 (`g10_selection_s0.py`, blob 85d2c841), overlaid alone on the spent tree c3c461e5 in a scratch
worktree (_native 62bb43d4). Stored rows: `g10-capacity-why-not-learned-nb/rows-992{2,3}.jsonl` (N-B, SPENT).
Rows: `g10-selection-s0/s0r-992{2,3}.jsonl`; reading `g10-selection-s0/reading.json` (script
`/mnt/project-files/g10/selection-s0-reading.py`, stdlib). SIGNED by A+B 21:49Z with the folds below (B recomputed from the s0r files).

## Identity and agreement (gate for reading any field)
- 64/64 runs byte-identical to the stored N-B rows. Deposit outcomes observed from out before/after: applied
  7,010,874, clipped (sign bound) 168,131, skipped 0, mismatch 0. Reader passed.
- 42 of 64 runs have a lift (matches N-B). Max |grown out| 89.96 (w_max 4.0; no band on this tree).

## Causes (rules written before data)
| Cause | Count | By the rule |
|---|---|---|
| A. fire on all 4 items + per-item e spread <= one step | 47 of 50 lifting units fire on all 4 with exactly two deposit latencies one step apart (spread = exp(1/8) = one step, from the latency counts); 3 have a single latency but do not fire on all 4 | SUPPORTED on 47 of 50 lifting units (spread half from latency counts, not the item table); the per-item table re-replay is owed |
| B. uncentred reward (mean term > covariance term) | 115 of 115 lifting unit-labels; over all units 1,641 of 1,960 unit-labels have a single latency, so cov is about 0 (median ratio 0) (B) | B CONSISTENT: holds by construction, not discriminating; S1 is the test of B |
| C. the old leading label wins > half after the lift | 17 of 42 runs (share 0.469-0.515 on 34; 8 runs no trial before the lift) | NOT SUPPORTED (shares sit at ~0.5: no label dominates) |
| D. a mask freezes links | 0 neuron, 0 line, 890,100 none | RULED OUT on this figure |
| E. weights at a bound | clip majority 0 of 42 runs (max clip share 0.246) | NOT SUPPORTED (sign clip only; band clip not on this tree) |
| F. signs the readout cannot take | not read in S0 | owed step |

## A+B folds (21:49Z)
- The return-port stale-trace defect (G3's eligibility row) does not touch these runs: `chat_grown_deposit`
  computes a fresh e on every call.
- A+B's wording asked for "single latency and fires on all 4, zero e spread". On the counts no lifting unit is
  both (a lifting unit separates items by latency, so it has two). The rule as written (spread <= one step) is
  met by 47 of 50 with a one-step spread, and that is the count reported. Passed to G3's unit-source row labelled
  "spread half partly measured".
- Hook cause found and fixed (PR 44 daed9ba5); the 64 spent runs are re-replayed once under a dated line (selection
  row draft), new outputs s0r2-*. The fixed hook carries into the S1 build.
- S1 1a and 1b CONFIRMED as a dev, report-only read on the 64 spent runs, band ON, with control arm 1-0 (band ON,
  rule untouched); each arm read against 1-0. It cannot adopt alone; adoption needs a fresh confirmatory block
  written before data. B's prediction on record: 1b stops the constant-e units learning; 1a turns them into biases
  that halt the runaway. F criteria drafted as text, frozen before any S1 reading.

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

## Item-table re-replay (dated line in the selection-row draft; ran ~22:00-23:00Z)
- Fix PR 44 daed9ba5 (blob b3fb48b7) overlaid alone on the spent tree c3c461e5 (_native 62bb43d4). Rows
  `g10-selection-s0/s0r2-992{2,3}.jsonl`, reading `g10-selection-s0/reading-r2.json` (same script). The earlier
  s0r rows stay.
- Gate: 64/64 identical, 0 mismatches. Item table filled on 64/64 runs, 4 item indices each.
- **Cause A, spread half now measured:** 47 of 50 lifting units fire on all 4 items with a per-item mean-e spread
  of exactly exp(1/8) = 1.1331 (one latency step); the other 3 fire on 1 or 3 items (spread 1.0 among the items
  they fire on). By the rule: **A SUPPORTED on 47 of 50 lifting units; 39 of 42 lift runs** (all lifting units of
  the run meet it). Agrees with the latency-count reading above. Label for G3's unit-source row: "spread half
  measured (item table)".
- B, C, D, E counts are unchanged from the first re-run (115/115; 17/42; 0 masks; 0/42).

- 2026-12-31: `instruments/g10_selection_s0.py` and its tests are deleted from main (this note is signed; that was their retire
  condition). To rerun: 46094d50 (PR 44, not an ancestor of main) or main 1124af875.
