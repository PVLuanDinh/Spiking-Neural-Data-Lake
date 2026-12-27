# Rule: when the new training core gives "the same answers" as today's engine (r1, 2026-12-27)

| Item | Value |
|---|---|
| Ask (Luan, 2026-12-27) | "keep the engine as it is, and rebuild only the training core so it runs many brains, or one very large brain, in a single batch. That core could run on a GPU, with Rust for any slow parts left on the processor." |
| Owner | thread "Check the new training core's answers" |
| Status | r1 SIGNED by reviewers A and B, 2026-12-27 06:11Z, before this thread had seen any result of a new core (signed text: sha256 2b72d198b367, which differs from this file in this row only). The signatures cover the rule, not the checking program (C and D) nor any list of fields left to the engine |
| Design it judges | `/mnt/project-files/training-core-1227/DESIGN.md` r1 (two functions, `forward` and `lessons`) |
| Seeds | exposed ones only, 9900-9907. None claimed |

## 1. The rule in short
**Same = every lasting value is byte-identical to the engine's. One differing byte is a fail. There is no "close enough" for a counted test.**
A core that is close but not identical may be used for practice only (section 5).

## 2. Why the strict rule is possible, on a GPU too
Read from the code at main 0a63fdfd5:
- The reader (`event.v1/raw`) sees a 0/1 mask of the pool units that fired.
- A lesson adds or subtracts one fixed float64 number, lr*d*e, on the active lines. Single float64 additions round the same way on any IEEE 754 device.
- A drive is a correctly rounded sum (`math.fsum`), and it is used only to choose: which label is largest, and whether the lead reaches m_r per active line.
- The forward pass rounds in three more places, each used only to choose: a unit's drive against its threshold (Python `sum`),
  the summed feed into a pool line (`sum(..., 0.0)`), and `rint` of that line to fixed point (the tie is a half).
  Python's `sum` has been compensated since 3.12, so a plain running sum is not the same expression.
- So rounding can change a result only by changing a choice. If every choice is right, the weights are identical.
- An equal-pulse unit delivers 1 only if it fired before step `t_post_g`. One that fires at or after it delivers 0.

Measured on today's engine (exposed seeds, attempts cut short, no new core involved):

| Seed, problem | Grown units | Lessons | Lessons that changed a weight | Closest choice to a tie |
|---|---|---|---|---|
| 9900 gf.mid | 0 | 2,560 | 160 | 1.7e-3 |
| 9900 c1d | 135 | 640 | 71 | 6.2e-3 |
| 9901 c1d | 9, then 18 | 1,280 | 499 | 2.1e-4 |
| 9902 c1d | 135 | 417 | 14 | 8.7e-5 |

The worst rounding error of a plain float64 sum over 256 lines is about 5e-11, so none of these choices was in doubt. Rarer, closer ones must be expected in longer runs.

## 3. What must be identical, and what may differ
| Value | Rule |
|---|---|
| Fired masks, first-spike steps of grown units | identical |
| Answer before each lesson; which labels were changed | identical, every lesson |
| Reader weights after the attempt, and after any lesson where the run is cut | identical bytes (float64) |
| Every other field of the actor's saved state the core writes back | identical, or named in the core's own list of fields it leaves to the engine |
| Exam answers, and whether the attempt passed | identical |
| Drives, and the reported gap to a tie | may differ by the rounding bound below |
| Time, memory, source digests, machine name | not compared |

**Close choices.** A choice nearer to its tie than its guard is redone with the engine's own expression, operation by operation:

| Choice | Gap that is guarded | Redone as |
|---|---|---|
| Which label answers | the largest drive against the runner-up over ALL labels, not only against the target | `math.fsum` of the float64 products w*c per label, lowest index on a tie |
| Whether the margin is met | the target's lead over the best other label, against m_r * k | the same `fsum` values, then the engine's own subtraction, `m_r * k` and `>=`, each rounded to float64 |
| A unit reaches its threshold | drive - threshold, at every step up to the first crossing | Python `sum`, terms in line order, zero weights left out |
| A pool line fires | the fed drive in fixed point, against the half that decides `rint` | Python `sum(..., 0.0)` over the units that fired, in unit order, then g, 2^f and `rint` |

"Exact" means the engine's rounded answer, not the true real number: a core that compares unrounded sums is wrong at the margin.

The guard for the first two is at least `max(1e-9, 4 * k^2 * 2^-53 * M)`: k = active lines, M = the largest |weight * c| among the
CURRENT weights. It assumes the core adds the same rounded float64 products w*c, in any order. 1e-9 alone stops being enough
near 800 active lines at the band of 4. The last two use the same `max` with their own terms (k = non-zero terms, M = the
largest |term|). A pool line counts its base drive as one more term, and its guard is scaled by g * 2^f.

**Fields left to the engine.** The core's list of saved fields it does not write is signed by A and B, and names for each field
who writes it instead. No field that a later lesson, exam, sleep or restart reads may be on the list without its writer.
The replay ring and its event ids are such fields: the engine records each lesson that changed a weight.
For a brain that is kept, the whole saved state is compared, not only the fields the core wrote.

**Also required of the core itself:**
- The same brain gives the same bytes alone, in any batch, at any place in it, beside shorter or longer neighbours.
- An attempt cut in two at any lesson and continued equals the uncut one.
- Two runs give the same bytes.
- Anything the design does not cover (a felt return arrival, more than one turn, T_in above 1, another reader or teaching rule, naca, a stack) is refused by name.

## 4. The evidence a core owes before anyone says "same"
For one core version on one kind of device with one set of library versions:
1. **Recorded engine attempts:** all 8 exposed seeds, each with no grown units, with 9 to 45, and with more than 100. That is at least 24 whole attempts. No differing byte.
2. **Made-up cases:** at least 1,000 small brains, taught by the engine's own learner and teaching step (`posed_problem.MarginTeacher` on `EventCodeLearner`). They have 2 to 6 labels. A further 1,000
   made-up brains go through the forward pass, against the engine's own `_turn_features`.
   At least 100 choices inside the guard of EACH kind, with the counts printed: label tie exact, label near, margin exact, margin near
   on both sides, the band reached, unit threshold exact and near on both sides, pool line exact half and near on both sides.
   For labels, units and lines, at least some where a plain running sum decides wrongly.
   (`training_core_check.made_up`, `made_up_forward`; a set with fewer is refused.)
3. The batch, cut and repeat checks above.
4. **The checks must be able to fail:** every planted fault is caught, among them float32 weights, a fused multiply-add, a tie sent to the higher label, `>` for `>=` at the margin, a missing band, a neighbour's mask, one lesson out of order, plain unit and feed sums, and a late equal pulse delivered as 1.

A fail is reported with the first differing brain, lesson and field. A repaired core repeats the whole set. All failures stay on record.
A pass holds for the device, driver and library versions it was made on. A pass on Colab's GPU says nothing about Luan's card until the set has run there.
**A pass also holds only up to the largest number of units, pool lines, labels, texts, lessons and brains per batch that was tested.**
The report prints those six numbers, and a larger run needs the set repeated at its size.

## 5. What each result allows
| Use | Identical | Close, not identical |
|---|---|---|
| Speed trials, looking for settings, choosing what to try next, on exposed seeds | yes | yes, labelled "not the engine"; a setting chosen this way is repeated on the engine before any text is frozen on it |
| A brain that is kept, or a growth choice written to its ledger | after A+B sign the wiring and C+D the code | no |
| Fresh seeds | as for a counted test | no: a seed seen there is spent |
| A counted test, or any number in a plan row | yes, under the conditions below | no: rerun on the engine |

**Conditions for a counted test on an identical core:**
- The test's own signed text names the core version and the device.
- The made-up cases and 3 recorded attempts pass on that very machine, before the run and after it.
- The engine itself takes every exam that decides "solved" or growth, on the weights the core returns.
- EVERY attempt's lesson loop is repeated on a processor by a second exact loop: the engine's own teaching step
  (`training_core_check.EngineCore`), or a separately written loop that has passed this judge. All bytes must match.
- The whole engine repeats at least 59 attempts PER ARM, or all if there are fewer. They are picked by a fixed seed written down
  beforehand, on different brains, and include the largest brain and every batch shape used.
  If 5% of an arm's attempts were wrong, 59 would miss it 1 time in 20.
- The fired masks are not covered by the second loop. Either the engine recomputes the masks of every attempt and all match,
  or the report states how many wrong seeds would flip the verdict, and the 59 must be able to exclude that many.
- One mismatch anywhere voids the run.

**A brain too large for the engine to repeat.** The core is compared with the engine at the largest size the engine finishes, then the device is compared with the same core on a processor at the full size.
Such a result is called "checked by steps", not "same as the engine", and A+B decide what it may be used for, case by case.

## 6. What this rule does not settle
- Whether the core is worth building. That needs the speed comparison against all processor cores.
- What is journalled when, if a whole attempt is committed at once instead of lesson by lesson. That needs its own signed text.
- Whether the brain learns well. A core with the same answers has the same faults.

## 7. How r1 differs from r0
A's six edits and B's six are all in: the forward pass's own guards, "exact" as the engine's expression, both reader gaps, the bound's
assumptions, the signed list of fields with the replay ring, the counts per kind, the tested-size limit, the repeat of a setting chosen on a
close core, 59 per arm, and the second loop over every attempt.
Found while building the checks, and added: the late equal pulse (section 2). The first version of this thread's own test core got it wrong.
