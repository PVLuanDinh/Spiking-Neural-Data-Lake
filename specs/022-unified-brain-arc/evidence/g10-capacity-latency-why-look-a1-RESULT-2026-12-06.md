# G10 capacity family, latency read of all 128 arm-path runs: RESULT (2026-12-06; NUMBERS SIGNED by A+B 06:31Z, both recomputed from the rows; folds below)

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
| lift present, unsolved (run-level latency lift) | 48 = 46 not learned + 2 read right at run end, not solved by the loop's rule | 46 |
| INSTRUMENT FAULT (solved run with a run-level latency witness) | 0 | 0 |
| solved runs whose reader misses an item at run end | 0 | 0 |

## Reading (A+B 06:31Z restatement; author's first reading withdrawn)

Two findings:

1. **Source.** Targeting draws timing-lifting units no more often than SHAM: 4.5% vs 3.5% of units, 51 vs 46
   runs. Lifts arise incidentally from one-step timing. By firing set alone, 2 vs 0.
2. **Learner.** With a lift present and growth stopped, it learned through the lift in 3 of 51 runs.
   SHAM's 46 runs cannot learn by design (grown outputs held at zero). SHAM is a reference, not a comparison (B).

**What stopped growth (A's correction, checked against the rows).** All 51 TARGETED lift runs follow one path.
- Every diagnosis before the final admission read CAPACITY.
- At the admission that brought the lift, the diagnosis went UNRESOLVED and stayed there.
- The run then idled to A_MAX with no further growth: 48 ended "A_MAX idle, terminal" and 3 solved.

The 13 no-lift runs read CAPACITY throughout and stopped on "budget spent". So growth STOPPED once a lift
appeared. The over-growth is the batch of 9 per admission times the admissions made before a lift was drawn. My
first reading said "over-grew instead"; that was wrong and is withdrawn.

**B's amendment: 2 runs read right but were not solved by the loop's rule.** Of TARGETED's 48 unsolved lift
runs, 2 read every item right at run end: 9921 gen.cap4r.v1.w1.i40 and 9921 gen.cap4.v1.w1.i10. So 46 are
"present, not learned" and 2 are "read right at run end, not solved by the loop's rule". What the rows show:
- Each run's last attempts were 400 epochs at 18 units. Epoch-end validation reads were solved in 8, 10, 28 and
  53 of 400 epochs (i40), and 0, 3, 3 and 14 of 400 (i10).
- The loop's rule needs a stable run of consecutive solved reads, and that never formed.
- Run-end margins were small: i40 0.128, 0.052, 0.306, 0.052; i10 0.051, 0.015, 0.076, 0.022.
- So the final read was right but unstable. Why the reads did not stabilise is not measured.

**Not read:** why latencies differ by item; fragility; why the learner does not learn through a present lift.

**Disclosure (recorded with A+B's note):** the reading red for the 05:27Z folds was rewritten together with the
code, not strictly before it. Both reviewers judged that this costs little here, because the counts recompute
independently from the rows. Reds go in first from now on.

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
