# Owed read 2: stability at 256 units (the live width), pre-data r0 (2026-12-06)

Measure only. Nothing live changes, and TUNED stays as it is. This is owed line 2 of row (b)'s result
(`WG-WIDE-PREDATA-1205.md` section 14, C+D 02:16Z). The 256-unit curve (row (a)) and part M's claim never read
stability.

## 1. What is read

**Arms.** The pools are built by `wg_measure.pool`, the one builder that carried part M's 256 claim (k 8, TUNED
config, only w changed):
- TUNED;
- **W1 = 0.8125**, the 256 claim's pool and the verdict arm;
- **1.5 and 2.0**, the 256 curve's top, report only.

**Streams.** The same as row (b) at n 256:
- E1's multi law at 6,000 ticks (`wg_wide.stream(n=256)`);
- 2,400 wake percepts recorded from a throwaway 256-unit brain in a temp NORD_HOME (`wg_wide.wake_percepts`), never
  the live brain or the real lake.

**Measures.** Row (b)'s, unchanged:
- block rates and block drift;
- saturated and silent shares, reported in absolute terms for every arm;
- repeat Hamming;
- wake rate, wake saturated share and wake drive;
- zero-input decay, 200 ticks after multi and after wake.

## 2. Verdict rule (row (b)'s lines, frozen at 23:37Z, not revised)

An arm is **UNUSABLE** if any of the following holds:
- **Relative lines,** on the seed-median of the paired difference from TUNED: saturated share above TUNED's + 0.05;
  wake saturated share above TUNED's + 0.05; block drift above TUNED's + 0.02; wake rate above 2 x TUNED's.
- **Runaway:** the firing rate at zero-input tick 200 is not below 1% (after multi or after wake) on more than 5% of
  seeds where TUNED's is below 1%.
- **Wake line:** the seed-median wake saturated share is above 0.10. If TUNED itself is above 0.10 on a seed, that is
  reported on the seed's line.

The reader is `wg_wide_dev.stability`, the same function the row (b) block reader used. It runs on this read's
rows, with this read's seed list. W1's verdict is the result. The 1.5 and 2.0 verdicts are report only.

**Labels.** "W1 USABLE AT 256 ON THESE STREAMS" or "W1 UNUSABLE AT 256 (line named)". There is no sequential test,
because this is a property read and not a contrast.

## 3. Code and reds

`docs/handoff/d2/wg_stab256.py` (sha in the cover message). It reuses wg_wide's measures. The reds run first on every
seed:
- **A-E:** `wg_wide.parity`, unchanged.
- **F:** `wg_measure.pool` equals `wg_wide.pool(n 256)` at every arm's w (params fingerprint, w_in, config).
- **G:** this file's `stability()`, run at n 2,048 with wg_wide's builder on a 200-percept wake prefix, equals
  `wg_wide.stability` value for value. This ties the 256 read to the measure C+D signed.

## 4. Seeds (for C+D to choose)

- **Recommended: re-use part M's 62 claim seeds 49081-49142** (board L102, SPENT) for TUNED and W1. Stability is then
  read on the exact pools the 256 claim was made on. This is a new measure, not a re-test of memory, so no memory
  number is recomputed. The re-use is disclosed.
- **Alternative:** a fresh 62-seed block from the board. This avoids any re-use but describes different pools from
  the ones that were claimed.

In either case, 62 seeds give the runaway line's "more than 5%" a resolution of 4 seeds.

## 5. Sizing and where it runs

On fixture seed 0 in this cloud container (smoke only, not a board seed), one seed takes 107 s, most of it the wake
recording. 62 seeds take about 28 minutes on 4 workers, at under 1 GB per worker. It runs here and does not take
HEAVY-RUN.lock or use Luan's machine. The session is kept active for the whole run, because an idle session's
container is reclaimed (row (b) lesson).

## 6. Disclosed: fixture seed 0's smoke rows were seen while sizing

| arm | saturated | silent | wake rate | wake saturated | below 1% after inputs stop |
|---|---|---|---|---|---|
| TUNED | 0.316 | 0.488 | 0.178 | 0.012 | ticks 1 and 2 |
| W1 | 0.273 | 0.492 | 0.195 | 0.012 | ticks 3 and 4 |
| 1.5 | | | 0.253 | | never; 13% and 20% of units still firing at tick 200 |
| 2.0 | | | 0.309 | 0.102 | never; 26% and 27% of units still firing at tick 200 |

So at 256, as at 2,048, the top of the curve appears to run away and W1 does not, on this one seed.

## 7. What a result does and does not license

- The verdict binds to N 256, k 8, these fixture and wake streams, and the constant threshold.
- A "usable" verdict clears only owed line 2. Lines 1 and 3-7 still stand before any TUNED recommendation.
- Changing TUNED is always Luan's decision.
