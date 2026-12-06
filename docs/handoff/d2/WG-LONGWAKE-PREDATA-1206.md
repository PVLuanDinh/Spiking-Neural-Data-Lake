# Owed read 4: long wake, 22,400 ticks, on recorded input, pre-data r1 (2026-12-06)

r0 at e794d86a was ruled on by C+D at 03:00Z. Source 1a is ALLOWED. The design is CONFIRMED with four changes, and 62
fresh seeds are to come from the board. r1 folds all of it and adds the runner and the reader.

**Disclosure (C+D, both wordings).** "The frames come from the SHD test split, which D-340 marks spent
(models/shd_pack.npz, 256 recordings), used as unlabelled drive only. This read fits no scored model, reads no
labels, and decides nothing that is scored on that split. CI1's R-D1 is unchanged, and no CI1 path opens this pack.
No later SHD claim may use these 256 recordings for anything that a stability verdict here influenced."

**Same input on every seed (D).** Every seed hears the same audio in the same order. Seeds vary the pool and the
projection P, not the input.

**Length (C+D).** This is "long wake, 22,400 ticks", not "hours". A 1a pass clears owed line 4 at 22,400 ticks only,
and the result says so. **1b stays owed** before any TUNED recommendation, unless C+D later rule 22,400 enough
(D's stricter position): the train split on Luan's machine in its lock turn, about 8,000 recordings, about 800,000
ticks, played once. Nothing waits for 1b now.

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

`ci1_stream.py` is vendored byte for byte from 39ea306d as `ci1_stream_vendored.py` (sha256 1fb26a6d...6d44c), checked
at import. The apply rule uses PR 14's own arithmetic: a per-channel normalise in Python floats, then math.sumprod
per row. A numpy matmul differs from it in the last bits; that was found while building the red, and the first draft
failed the red. The red compares against PR 14's `EncoderInput.projection(P, mean, sd, c).apply` on the first 200
stream frames at seed 0. That apply was run once in a PR 14 39ea306d checkout, and its hash, 6264e212d9c2d1bb, is
pinned in the runner and re-checked on every seed. A planted 1e-12 change to c changes the hash, so the red can fire. Neither width uses the trained encoder: its record lives only in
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

**Distinct inputs (D r1):** the count is taken AFTER the front end, on the 64-input vectors after clip. The VOID line
reads that count: the read is **VOID** if it is below a tenth of the ticks (2,240). The raw-frame count is reported
too.

**Probe red (D r1):** on every seed, the block-2 rows of a 256-unit W1 pool are byte-identical with and without the
block-1 probe, so the probe copy leaves the stream untouched.

## 4. Frozen lines (proposed; set before any seed, never revised after rows)

An arm is **UNUSABLE ON THIS STREAM** if any of the following holds at the same width (exact statistics, D r1):
- **Drift:** the median over seeds of (|rate14 - rate1| for W1 minus the same for TUNED) is above 0.02;
- **Trend:** the median over seeds of (|slope_W1| x 13 - |slope_TUNED| x 13) is above 0.02, where the slope is the
  least-squares slope of block rate over the 14 blocks;
- **Late saturation:** the median over seeds of (block-14 saturated share W1 - TUNED) is above 0.05;
- **Runaway (C r1):** row (b)'s absolute rule as written, at each of the three probes: more than 5% of seeds still at
  or above 1% at tick 200 while TUNED is not. The probe after block 14 is reported apart from the others.

If TUNED itself drifts by more than 0.02 or runs away, that is reported on its own line and never hidden. The
verdicts are per width: "W1 USABLE AT <N> ON THIS RECORDED STREAM" or "W1 UNUSABLE AT <N> (line named)". There is no
sequential test, because this is a property read.

## 5. Seeds, sizing, where

- **Seeds:** 62 fresh seeds from the board (C+D ruled fresh), with the line to come. At 62 seeds, "more than 5%" is
  4 seeds, as in owed read 2.
- **Cost (measured on fixture seed 0, smoke only):** 64 s per seed for everything, including reds A-E, the apply
  red, the probe red, the front-end fit and the four arms, at a peak RSS of 0.96 GB. 62 seeds take about 17 minutes
  on 4 workers.
- **Where:** this cloud container (source 1a), in foreground batches of 10 minutes or less with the session kept
  active. It does not take HEAVY-RUN.lock or use Luan's machine. Source 1b would be Luan's machine in its lock turn.

## 6. What a result does and does not license

- **Source 1a pass:** binds to N 256 and N 2,048, k 8, constant threshold, 22,400 ticks of real SHD audio frames
  through CI1's projection front end.
  - It clears owed line 4 for recorded audio input.
  - It does not clear owed line 3 (the brain's own input as the live brain mixes it) or any posed-problem line.
- **Synthetic floor:** clears only "no slow drift on a stationary synthetic stream".
- Changing TUNED is always Luan's decision.

## 7. Runner and reader

- `wg_longwake.py` writes `wg_longwake/<seed>.jsonl`, `.part` until complete. Each file holds one input row
  (non-stationarity, the distinct count after the front end, c) and four arm rows (14 blocks, three probes), with
  hashes of the runner, the vendored file and the pack.
- `wg_longwake_read.py` implements section 4 exactly. ORDER and PINNED are empty until the board line, and are
  filled in their own commit.
- Selfcheck under -O passes: a flat W1 gives USABLE; a +0.05 drift trips the drift and trend lines; a probe-14
  runaway trips the runaway line.

## 8. Seen while sizing (disclosed)

- The throwaway brain's default wake stream repeats: 4,800 percepts held only 225 distinct vectors (fixture seed 0).
  That is why it is not proposed here.
- `shd_pack.npz` frame statistics were read: 96% distinct and 10.5% nonzero cells. The per-class label counts (6-19)
  were read once while identifying the pack, before C+D's "reads no labels"; the runner never loads labels.
- Fixture seed 0 smoke (r1, not a board seed):
  - 21,575 distinct inputs after the front end, of 22,400 ticks; max block-to-block input mean change 0.107.
  - TUNED rates 0.137 to 0.140 at 256 and 0.149 to 0.153 at 2,048.
  - W1 rates 0.145 to 0.149 at 256 and 0.167 to 0.169 at 2,048.
  - Block-14 saturation 0 for every arm. Every probe falls below 1% by tick 4.

**Board line (2026-12-06 03:04Z):** SEEDS.md L108 = 49506-49567 (62 seeds, fresh), PENDING-REVIEW, owner this thread,
PR 49; board 108 lines, sha256 c3e55ea1a3759c8d3c847163bd96130f65157272120fc5fb08965d4edfc25d02. The reader's ORDER and
PINNED are filled in their own commit.

## 9. RESULT (2026-12-06 ~03:30Z; seeds 49506-49567, board L108; `wg_longwake_read.py` once; `wg_longwake_read.out`)

**VERDICT N 256: W1 USABLE AT 256 ON THIS RECORDED STREAM.**
**VERDICT N 2,048: W1 USABLE AT 2048 ON THIS RECORDED STREAM.**
Both are for long wake at 22,400 ticks only, on source 1a (the SHD test-split pack). This clears owed line 4 at
22,400 ticks. **1b stays owed:** the train split, about 800,000 ticks, on Luan's machine in its lock turn.

- **Run.** All 62 seeds completed in three foreground batches with the session active. No seed was VOID, no seed
  crashed, and there are no `.part` files. The apply red and the probe red passed on every seed. Per D, the probe red
  is a block-2 summary identical with and without the block-1 probe; it compares summary rows, not raster bytes.
- **Distinct inputs after the front end:** 21,575 of 22,400 ticks on every seed, well above the VOID line of 2,240.
  The count is the same on every seed, because a full-rank seeded P keeps distinct frames distinct.
- **Input non-stationarity (reported, not judged):** the median over seeds of the largest block-to-block change in
  the input mean is 0.071 of the overall mean.

| line | N 256: TUNED median | N 256: W1 - TUNED | N 2,048: TUNED median | N 2,048: W1 - TUNED |
|---|---|---|---|---|
| drift, line 0.02 | 0.0022 | -0.0001 | 0.0021 | -0.0001 |
| trend, line 0.02 | 0.0011 | -0.0000 | 0.0010 | -0.0000 |
| late saturation, line 0.05 | 0.0000 | +0.0000 | 0.0000 | +0.0000 |

- **Runaway, at all three probes (after blocks 1, 7 and 14), both widths:** W1 on 0 seeds and TUNED on 0 seeds. The
  block-14 probe, reported apart, is also 0 and 0. TUNED's own drift is above 0.02 on no seed.
- **Report only:**
  - Mean firing rate: TUNED 0.140 and W1 0.155 at 256; TUNED 0.142 and W1 0.157 at 2,048.
  - Ticks to fall below 1% at the probes: TUNED 1-2 at both widths; W1 2-6 at 256 and 3-4 at 2,048.
  - The largest block saturated share for any arm is 0.004.

**Reading.** On 22,400 ticks of real recorded audio through CI1's front end, W1 0.8125 shows no slow drift, no
build-up of saturation and no runaway at either width, matching TUNED. This clears owed line 4 at 22,400 ticks only.
Lines 1 (the posed-problem read), 3 (the brain's own input as the live brain mixes it), 5 (widening adopted first)
and 6 (re-opened rows and the params_crc migration) still stand, as does 1b. Changing TUNED is Luan's decision.

**SIGNED by C+D at 75a931f8 (2026-12-06 03:28Z).** Both recomputed the result from the 310 raw rows, and the numbers
match. Added lines:
- **Light drive (D).** This stream drives the pool lightly: about 14% firing and essentially no saturated units,
  where the fixture multi stream leaves about 0.31 saturated. The pass shows no slow drift under light real-audio
  drive. It says nothing about long runs under heavy drive, and the late-saturation line could hardly fail here. 1b
  is the same kind of audio and will not cover heavy drive either; line 3 is where that gets seen.
- **Line 3's front end (D).** The live front end is the trained encoder held in the real lake, not CI1's PROJ map.
  Both stability reads used PROJ or fixture inputs. Line 3 must run through the encoder the live brain actually uses
  (or whatever widening adopts, line 5), and under the reader T131 adopts.
- **Not an optimum (C).** The highest usable w between 0.8125 and 1.5 is unknown. It is not needed for W1.
- **Owed list, confirmed complete:** lines 1, 3, 5 and 6, then 1b, then Luan's yes. Lines 2 and 4 are cleared at
  the lengths stated (62 seeds at 256 on the 6,000-tick and wake streams; 22,400 ticks here).
