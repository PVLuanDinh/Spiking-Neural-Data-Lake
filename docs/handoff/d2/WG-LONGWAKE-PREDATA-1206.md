# Owed read 4: stability over a long run on recorded input, pre-data r0 (2026-12-06)

Measure only. Nothing live changes, and TUNED stays as it is. This is owed line 4 of row (b)'s result (C+D 02:16Z):
stability over a much longer run, because slow drift would not show in 6,000 ticks. C and D set the input-source
order and the design requirements on 02:55Z.

## 1. Input source: what the cloud can reach

C and D's first preference is CI-IN/CI1 recordings in recorded order, through the 64-input front end. Here is what
this cloud session can reach:

- **The SHD train split** (the CI-IN/CI1 recordings, and the set CI1's front end is fit on) is **not on GitHub or in
  this container**. CI1's code takes it from the caller (`ci1_stream.py`: "the caller loads them"); it sits only on
  Luan's machine.
- **`models/shd_pack.npz` is tracked in git and reachable here.** It holds 256 real SHD recordings x 100 frames x
  700 channels, which is 25,600 frames, as integral event counts 0-5. It is the pack the live brain itself loads as
  its audio input (`engine/brain.py`, SNN_SHD_PACK). The frames are 24,631 distinct vectors of 25,600, or 96%.
  - **Caveat for C+D to rule on:** the pack is drawn from the **SHD test split** (`training/make_packs.py`: proven by
    event-count multiset, 256/256). CI1's R-D1 treats the test split as spent and refuses to open it. This read
    trains and scores no classifier, and the live brain already reads these frames, but that is C+D's call.

So the proposal is:
- **Source 1a (recommended):** the tracked SHD pack, played once in recorded (pack) order with no looping, through
  CI1's front end law.
- **Source 1b (alternative):** the same design on the SHD train split, on Luan's machine, in its lock turn.
- **Fallback:** if neither is accepted, the synthetic floor C+D named (E1's multi law extended to full length). A pass
  on it clears only "no slow drift on a stationary synthetic stream".

## 2. Front end (the 64 inputs the pool actually gets)

CI1's PROJ front end (`ci1_stream.py` on PR 14, head 39ea306d) is used verbatim:
- `P = projection_matrix(seed)`: a seeded N(0, 1/64) 64 x 700 draw;
- `(mean, sd, c) = fit_front_end(frames, fit_recordings, P)`: one pass, then frozen;
- `u = clip(c * max(P x_n, 0), 0, 1)`.

The fit uses the **first 32 recordings in pack order** (3,200 frames). The stream is the **remaining 224 recordings**
(22,400 frames), so the stream never contains a frame the normaliser saw.

`ci1_stream.py` is vendored byte for byte from 39ea306d, with its sha256 checked at import. The projection's apply
rule gets a red against PR 14's `EncoderInput.projection(P, mean, sd, c).apply` on 200 frames, run once in a
checkout of PR 14 with the output hash recorded. Neither width uses the trained encoder: its record lives only in
the real lake, and it is not today's live front end. If widening adopts a different encoder, this read is re-cut at
that encoder (owed line 5).

## 3. Design

**Length: 22,400 ticks** of stream, one frame per tick, with pool state carried across recording boundaries and no
reset. That is 3.7 times row (b)'s 6,000-tick multi stream and 9.3 times its 2,400-percept wake stream.

**Arms, on the same input per seed:** TUNED and W1 0.8125 at **N 256** (the live width; part M's builder
`wg_measure.pool`) and at **N 2,048** (row (b)'s 64_2048 builder `wg_wide.pool`). The four pools share the seed's
P and normaliser.

**Blocks:** 14 blocks of 1,600 ticks (16 recordings each). Per block, the runner records:
- firing rate;
- saturated share (above 0.9) and silent share (below 0.01) of units, both absolute;
- mean |drive| per tick.

**Runaway probes at several points:** after blocks 1, 7 and 14, a deep copy of the pool gets 200 zero-input ticks.
The rate at tick 200 and the first tick below 1% are recorded. The copy is discarded, so the stream's own state is
never disturbed.

**Input non-stationarity (measured and reported, not judged):** per block, the mean and sd of the 64 front-end
inputs, the mean input norm, and the share of nonzero inputs. Also the largest block-to-block change in the input
mean, as a fraction of the overall mean.

**Distinct inputs:** the number of distinct 64-input vectors in the stream is reported. The read is **VOID** if it is
below a tenth of the ticks (2,240).

## 4. Frozen lines (proposed; set before any seed, never revised after rows)

An arm is **UNUSABLE ON THIS STREAM** if any of the following holds, on seed medians of the paired difference from
TUNED at the same width:
- **Drift:** |rate(block 14) - rate(block 1)| exceeds TUNED's + 0.02;
- **Trend:** the least-squares slope of block rate over the 14 blocks, times 13, exceeds TUNED's + 0.02 in absolute
  value;
- **Late saturation:** the block-14 saturated share exceeds TUNED's + 0.05;
- **Runaway:** at any of the three probes, the tick-200 rate is at or above 1% on more than 5% of seeds where TUNED's
  is below 1% at the same probe. Row (b)'s rule, applied at three points.

If TUNED itself drifts by more than 0.02 or runs away, that is reported on its own line and never hidden. The
verdicts are per width: "W1 USABLE AT <N> ON THIS RECORDED STREAM" or "W1 UNUSABLE AT <N> (line named)". There is no
sequential test, because this is a property read.

## 5. Seeds, sizing, where

- **Seeds:** 62 fresh seeds from the board (DEV is not needed; one read). At 62 seeds, "more than 5%" is 4 seeds,
  as in owed read 2.
- **Cost:** at 2,048 a tick costs about 0.4 ms, so the four arms take about 25 s of pool time per seed, plus the
  front-end fit and probes. That is roughly 1-2 minutes per seed and under 10 minutes for 62 seeds on 4 workers, at
  under 1.5 GB per worker.
- **Where:** this cloud container (source 1a), in foreground batches of 10 minutes or less with the session kept
  active. It does not take HEAVY-RUN.lock or use Luan's machine. Source 1b would be Luan's machine in its lock turn.

## 6. What a result does and does not license

- **Source 1a pass:** binds to N 256 and N 2,048, k 8, constant threshold, 22,400 ticks of real SHD audio frames
  through CI1's projection front end.
  - It clears owed line 4 for recorded audio input.
  - It does not clear owed line 3 (the brain's own input as the live brain mixes it) or any posed-problem line.
- **Synthetic floor:** clears only "no slow drift on a stationary synthetic stream".
- Changing TUNED is always Luan's decision.

## 7. Seen while sizing (disclosed)

- The throwaway brain's default wake stream repeats: 4,800 percepts held only 225 distinct vectors (fixture seed 0).
  That is why it is not proposed here.
- `shd_pack.npz` frame statistics were read: 96% distinct, 10.5% nonzero cells, labels 6-19 per class. No pool was
  run on the pack.
