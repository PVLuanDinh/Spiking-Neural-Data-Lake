# G10 capacity family, latency read of all 128 arm-path runs: RESULT (2026-12-06, author's reading, awaiting A+B)

**Label: "latency why-look, arm path, not positive control B, not engine binding; cell `a`, unprotected; exposed
seeds".** REPORT ONLY. UNCERTIFIED. Criteria dated amendment 1 with A+B's 05:27Z folds (PR 28 771fa768); build
PR 44 03be7dfe (blob a82491f58eaa92348714cd7b65941b11b2fd7464).

## Run

- Replayed ONCE per run, 2026-12-06 05:30-06:20Z. Two processes ran, one per seed (9920 w0, 9921 w1).
- Scratch worktree at dd835f59 (tree 3c96368bdbd543953ff36b3cfde7982c4e6f2a69), with only the overlay file
  present (`git status`: that one untracked file).
- Rows: g10-capacity-latency-why-look-a1/rows-9920.jsonl and rows-9921.jsonl; reading: reading.json (`readall`).
- No crash, no retry.

## Checks

- **Identity:** 128 of 128 runs are identical to the spent rows on every field. Not identical: 0. Not read: 0.
- **Digest:** before and after `measure` it is equal on all 128.
- **Nothing moved after the last attempt:** the last attempt's end digest equals the run-end digest on all 128.
  So run end and last-attempt end are the same state here, including the 3 solved runs.
- **The 3 signed solves:** their run-end reads equal r1's signed reads on latencies, both witnesses, the
  unequal-latency count, the reader's answers and the drives.

## Reading (per arm, side by side; no test, no pooled claim)

| | TARGETED | SHAM |
|---|---|---|
| runs read | 64 | 64 |
| units | 1,476 | 1,647 |
| lifting units, firing-set form (one unit, k\*=1) | 2 | 0 |
| **lifting units, latency form (one unit, k\*=1)** | **67 (4.5%)** | **58 (3.5%)** |
| runs with a lifting unit, firing set / latency | 2 / 51 | 0 / 46 |
| runs whose whole unit set lifts, firing set / latency | 2 / 51 | 0 / 46 |
| set lift (whole set lifts, no single unit does), firing set / latency | 0 / 0 | 0 / 0 |
| lift present, not learned (unsolved, run-level latency lift) | 48 | 46 |
| INSTRUMENT FAULT (solved run with a run-level latency witness) | 0 | 0 |
| solved runs whose reader misses an item at run end | 0 | 0 |

## Author's reading (for A+B; plain facts only)

- **Latency-inclusive lifting rate:** TARGETED 67 of 1,476 units (4.5%), SHAM 58 of 1,647 (3.5%). By firing set
  alone: 2 and 0. This is the baseline the redesign has to beat, in both arms.
- **No joint lifting was found.** In every run whose units lift together, at least one single unit already lifts
  alone. The k\*=1 per-unit count misses nothing here.
- **The lift is usually present but not learned.**
  - TARGETED: 51 runs hold a lifting set; 3 solved and 48 did not.
  - SHAM: 46 runs hold one and none solved. That is expected by design: SHAM holds the grown outputs at zero, so
    it cannot learn through them.
  - So in TARGETED, the source drew a usable unit in most runs. The run then failed to learn through it within
    its attempts, and over-grew while trying (the signed arm-path finding).
- **TARGETED vs SHAM:** the rates are close (4.5% vs 3.5%), and so are the run counts (51 vs 46). Draws differ
  between arms after the first admission, so this is not a paired contrast. No test was run.
- **Not read:** why latencies differ by item; fragility; why the learning step does not use the lifting units
  that are present.

## Limits

- Exposed seeds; testbed arm path only; cell `a` unprotected.
- Not the engine, not `combined`, not PC-B, not the port screen, not the judged rung.
- **Platform key:** Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; numpy 2.5.5 / scipy 1.18.1
  with scipy-openblas 0.3.34.237.2. Native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256
  62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601 on the spent run's tree. It was absent from
  the replay worktree (not loaded), and the replay reproduced every spent field.
- **Cross-platform exposure:** every latency lift found here is a one-step difference in first-spike time. That
  is the kind of result most exposed to a last-bit float difference between platforms. If the owed
  cross-platform check finds any discrete difference (a crossing or a latency flipped), these counts do not
  transfer automatically to Luan's machine or the live brain.
