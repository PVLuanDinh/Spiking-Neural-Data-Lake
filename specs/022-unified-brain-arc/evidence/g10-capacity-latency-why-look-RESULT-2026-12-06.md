# G10 capacity family, latency why-look: RESULT (2026-12-06, SIGNED by A+B 05:21Z, both recomputed from rows.jsonl)

**Label: "latency why-look, arm path, not positive control B, not engine binding; cell `a`, unprotected; exposed
seeds".** REPORT ONLY. UNCERTIFIED. Criteria r1 (PR 28 cbd46c26), build PR 44 bb575d60.

## Run

- Replayed ONCE, 2026-12-06 ~05:12-05:13Z, in a scratch worktree at dd835f59 (tree
  3c96368bdbd543953ff36b3cfde7982c4e6f2a69) with only `instruments/g10_latency_look.py` overlaid (blob
  50cf5340810c4545eb9006b281f4d64dccac7096; `git status` showed that one untracked file and nothing else).
- Command: `python -m snn_data_lake.instruments.g10_latency_look <arm-path rows.jsonl> rows.jsonl`.
- Rows: g10-capacity-latency-why-look/rows.jsonl (one per target); console: run-log.txt. No retry, no crash.

## Checks

| target | identical (every spent field) | differing fields | solving attempts recorded | digest before = after measure() | real reader, 4 items |
|---|---|---|---|---|---|
| 9920 gen.cap4r.v1.w0.i10 | yes | none | 1 | yes | all right |
| 9920 gen.cap4.v1.w0.i30 | yes | none | 1 | yes | all right |
| 9921 gen.cap4r.v1.w1.i70 | yes | none | 1 | yes | all right |

## Reading (one label per target, by the written rule)

| target | units | units with unequal latencies | flattened keys: exact Farkas witness | real keys: witness | margins (4 items) | label |
|---|---|---|---|---|---|---|
| w0.i10 (cap4r) | 18 | 3 | yes (4 multipliers) | none | 0.298, 0.308, 0.119, 0.266 | **LATENCY SEPARATES** |
| w0.i30 (cap4) | 18 | 4 | yes (4 multipliers) | none | 0.241, 0.188, 0.244, 0.265 | **LATENCY SEPARATES** |
| w1.i70 (cap4r) | 9 | 4 | yes (4 multipliers) | none | 0.108, 0.162, 0.175, 0.110 | **LATENCY SEPARATES** |

The unequal-latency units fire on all four items and differ by one step, for example (items in order a c, a d,
b c, b d):
- i10: [5,5,6,6], [12,11,12,12], [7,7,8,7];
- i30: [7,7,8,8], [8,7,8,8], [8,8,9,8] (twice);
- i70: [9,9,9,10], [8,9,9,9], [6,6,7,7], [2,2,3,3].

Every other firing unit has one latency on all four items.

- **Single steps (A+B, as found, not judged):** every separating difference is a single step. That makes it a
  fragile route: any change to tau, the window or the rank code could remove it. Fragility was NOT measured.
- **One-item features (B):** several unequal patterns single out exactly one item: [12,11,12,12], [7,7,8,7],
  [9,9,9,10], [8,9,9,9]. Each is a one-item, conjunction-like feature made by a one-step timing shift. That is
  the same kind of unit the source almost never drew by firing set.

## What the written rule says follows

- On all three solves, firing sets alone leave the items inseparable (exact witness on the flattened keys). The
  same units' latencies separate them, and the real reader reads every item right.
- Count of units with unequal latencies: 3 of 18, 4 of 18 and 4 of 9.
- These latencies come from the replay of these 3 runs only. The claim does not extend to the other 61 TARGETED
  runs or to SHAM.
- **"Fires on S" undercounts lifting units.** The source-design row must measure lifting with latencies. The
  arm-path look's count of 2 lifting units of 1,476 is a lower bound on lifting by firing sets only, not a
  measure of lifting.

## Not read / not claimed

- Whether latency lifting is common among the other runs' units.
- Why these units' latencies differ by item (a one-step difference in first-spike time).
- Anything about `combined`, the engine, the chat learner, PC-B, the port screen or the judged rung.
- No pooled claim.

## Owed (A+B 05:21Z)

Before G3 drafts the unit-source design row: a latency read of all 64 TARGETED and all 64 SHAM runs, on the same
spent tree with the overlay, by the same deterministic replay. It is read at each run's end, under dated
amendment 1 of the criteria. Purpose: a latency-inclusive lifting rate in both arms for the redesign to beat.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed on the cloud key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. The latency why-look replay ran on a worktree with no native module present (not loaded) and reproduced the spent rows byte for byte. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
