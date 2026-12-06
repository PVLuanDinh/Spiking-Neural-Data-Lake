# G10 capacity bare-fails, PC-A dated amendment 1: RESULT (SIGNED BOTH HALVES SHOWN by A+B, 02:36Z, at 31b23323)

A+B recomputed from the 128 rows (all 512 bounds met; smallest ratio 3.90; smallest margin after the pass 0.127;
0 flips); fold 80aa4908 accepted; the fixture gate in 3a.2 is passed.

Date: 2026-12-06. UNCERTIFIED draft; testbed learner only; CAP_IN_SET False; no engine read.

- Criteria: g10-capacity-bare-fails-CRITERIA-2026-12-06.md, dated amendment 1 (PR 28 aed0282c; A+B confirm and
  subtraction-digest fold at 8eee3975).
- Build: PR 44 `80aa4908` (worktree clean at the run).
- Seeds (SEEDS.md line 106, FIXTURE): 49502 and 49503 on world 0, 49504 and 49505 on world 1. Each pair ran ONCE,
  in that order, with `barefailsa1`; then `readbarefailsa1` once.
- Rows: g10-capacity-bare-fails-a1/rows.jsonl (128 = 4 pairs x (21 cap4r + 11 cap4)); reading:
  g10-capacity-bare-fails-a1/reading.json.

## Label by the written rule: BOTH HALVES SHOWN

| pair | family | FLOOR solved | floor faults | highest FLOOR accuracy in the group | PC-A solved | static A0 solved | units | low margin | smallest bound / deposit | smallest margin after pass | flips |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 49502 w0 | cap4r | 0/21 | 0 | 0.75 | 21/21 | 21/21 | 4 | 0 | 3.90 | 0.144 | 0 |
| 49502 w0 | cap4 | 0/11 | 0 | 0.75 | 11/11 | 11/11 | 4 | 0 | 3.91 | 0.144 | 0 |
| 49503 w0 | cap4r | 0/21 | 0 | 0.75 | 21/21 | 21/21 | 4 | 0 | 3.94 | 0.129 | 0 |
| 49503 w0 | cap4 | 0/11 | 0 | 0.75 | 11/11 | 11/11 | 4 | 0 | 3.94 | 0.127 | 0 |
| 49504 w1 | cap4r | 0/21 | 0 | 0.75 | 21/21 | 21/21 | 4 | 0 | 3.94 | 0.132 | 0 |
| 49504 w1 | cap4 | 0/11 | 0 | 0.75 | 11/11 | 11/11 | 4 | 0 | 3.94 | 0.145 | 0 |
| 49505 w1 | cap4r | 0/21 | 0 | 0.75 | 21/21 | 21/21 | 4 | 0 | 3.94 | 0.143 | 0 |
| 49505 w1 | cap4 | 0/11 | 0 | 0.75 | 11/11 | 11/11 | 4 | 0 | 3.98 | 0.145 | 0 |

- FLOOR (bare learner, combined cell, cap 320): unsolved on 128/128; no row reached accuracy 1.0. Per row, the
  best accuracy was 0.75 on 123 rows and 0.50 on 5 (49502 cap4 i40; 49504 cap4 i90; 49505 cap4r i80, cap4r i120,
  cap4 i10). (Corrected after A+B's read; the first text said 0.75 everywhere.)
- PC-A (full cover, 0.1 x drive margin, learning-on pass kept): all 4 items right at the read on 128/128; every
  planted margin met its bound (1e-6 relative tolerance); every bound sits about 3.9x above the measured deposit
  (0.031); no "MARGIN AT OR BELOW THE MEASURED DEPOSIT" row; no item flipped during the pass; wrong = 0.
- Purity digest moved on every row across the learning-on pass, as expected (the pass teaches); it is recorded,
  not judged here.

## What this does and does not say

Says: on four fresh fixture pairs, the capacity family is out of reach for the bare testbed learner within 320
presentations, and a 4-unit witness at the amended margin solves every problem and survives one learning pass.
Does not say: anything about the engine, the chat learner, growth (no learner chose these units), stack-ON
certificates, or PC-B / the port screen (NOT READABLE until G3's gate 10). Seeds 49502-49505 are now SPENT.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed on the cloud key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. The latency why-look replay ran on a worktree with no native module present (not loaded) and reproduced the spent rows byte for byte. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
