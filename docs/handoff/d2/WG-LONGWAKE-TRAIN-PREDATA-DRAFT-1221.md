# Owed read 1b: long wake on the SHD train split, about 812,000 ticks, pre-data d0 (2026-12-21)

Draft for C+D. Nothing has run on real data. This is the "1b" that read 4's signed result
(WG-LONGWAKE-PREDATA-1206.md s9, C+D 03:28Z Dec 6) left owed before any TUNED recommendation: the same design
as read 4, on the SHD train split, on Luan's machine, played once.

Measure only. Nothing live changes, and TUNED stays as it is. Changing TUNED is Luan's decision.

## 1. What changes from read 4, and what does not

**Unchanged (read 4 r1, signed):**
- CI1's PROJ front end, `ci1_stream_vendored.py` (sha 1fb26a6d, PR 14 39ea306d), with PR 14's own arithmetic. The
  apply red is re-checked on every seed against the pinned hash 6264e212d9c2d1bb on the tracked pack, as in read 4.
  Main's `ci1_stream.py` differs from the vendored file only by an added `GRADIENT_CLAIM` dict; the math is the same.
- Arms: TUNED and W1 0.8125 at N 256 (`wg_measure.pool`) and N 2,048 (`wg_wide.pool`), the same seed's P and
  normaliser for all four. Row (b)'s reds A-E (`wg_wide.parity`) on every seed.
- 14 blocks; per block: rate, saturated share (>0.9), silent share (<0.01), mean |drive|; input mean, sd, norm and
  nonzero share. Runaway probes after blocks 1, 7 and 14 on a discarded deep copy (200 zero-input ticks).
- The probe red (block 2 identical with and without the block-1 probe), at the new block size.
- The frozen lines of read 4 s4, read by read 4's own `read` function: drift 0.02, trend 0.02, late saturation 0.05,
  runaway more than 5% of seeds (probe 14 reported apart), TUNED's own drift reported on its own line. VOID if
  distinct inputs after the front end fall below a tenth of the ticks.

**Changed:**
- **Source.** CI1's train memmap on Luan's machine, `D:\AI-project\data\shd\memmap\framesA_f32.npy` (the file
  `run_ci1.py` opens), passed by path. The path goes through `refuse_test_split` before it is opened. Labels and
  speakers are never opened. The runner refuses a file whose shape is not (n, 100, 700), with n below 8,000, or whose
  first 32 recordings are not non-negative integers (event counts). The full file's sha256 goes on every row.
- **Fit and stream.** The fit is the first 32 recordings in memmap order, as in read 4. The stream is the next
  14 x B recordings, B = floor((n - 32) / 14). At n = 8,156 (SHD train), B = 580, so the stream is 8,120 recordings
  = **812,000 ticks**, 36 times read 4, and 4 recordings at the end go unused (`unused_tail`, on the row).
- **Blocks** are 58,000 ticks (580 recordings), so a block is longer than read 4's whole stream. The trend line is
  still the slope over the 14 blocks, times 13.
- **Code identity (D's low from line 3).** Every input row records the src git commit, a clean `src/` (the runner
  refuses otherwise), and the `_native` file and sha256. The runner puts its own checkout's `src` first and refuses
  if `snn_data_lake` is imported from anywhere else (the stale 9986ca48 package under `python -I`; line 3's lesson).
- **Recurrent pool code.** `recurrent_pool` hashes 4e7089a0065c at PR 49 b0ec1404b (read 4: 7442cd7fec39; main
  changed it since). Reds A-E check the builders still make the brain's reservoir law at this code.

## 2. Disclosures (for C+D to rule)

1. **This is CI1's split.** The train split is the set CI1's counted runs draw tasks from and fit its front end on.
   This read fits no scored model, reads no labels and decides nothing that is scored on that split; CI1's R-D1 is
   about the test split and is unchanged. The proposed wording: "The frames are the SHD train split, used as
   unlabelled drive only. This read trains and scores nothing on them. No CI1 run reads anything this read
   produces." C+D: is that enough, or must 1b wait until CI1's counted runs are done?
2. **Same kind of audio as read 4** (D, 03:28Z Dec 6): light drive (about 14-17% firing, almost no saturated units
   on the fixture). 1b says nothing about long runs under heavy drive. Line 3 covered heavy drive on 22,400 ticks only.
   Option for C+D, not proposed: add read 4's x3 heavy-drive arms (line 3's `min(3u, 1)`); that doubles the cost.
3. **Order.** Memmap order is whatever order CI1's memmap was written in. If it is grouped (by class or speaker),
   blocks differ in input; that is reported by the non-stationarity lines, not judged.
4. **Read 4's verdict label.** Read 4's `read` prints "22,400 ticks; source 1a" in its verdict line; the 1b reader
   swaps that label (its selfcheck fails if the label moves). Nothing else in the read changes.

## 3. Seeds, cost, where

- **Seeds:** 62 fresh seeds from the board (as read 4 and line 3; "more than 5%" = 4 seeds). None claimed yet.
- **Cost (smoke on a fixture memmap, NOT the train split):** the tracked pack tiled to 312 recordings (B = 20,
  28,000 ticks), seed 0, cloud box: 100 s wall, peak RSS 0.93 GB, all reds passed. Rates matched read 4's fixture
  smoke (TUNED 0.136-0.142 / W1 0.144-0.150 at 256). Scaling the per-tick part gives about **40 minutes per seed**
  on one cloud core, so 62 seeds is about 42 core-hours: about 10 h at 4 workers, 5 h at 8. Peak RSS at 812,000
  ticks is estimated at 2-2.5 GB per worker (the stream array alone is 416 MB), to be read off seed 1 before more
  workers start.
- **Where:** Luan's machine only, in its HEAVY-RUN.lock turn, with scratch `NORD_HOME` and `SNDL_LIVE_HOME_GUARD=1`
  (no brain is booted; no lake is opened). A fresh worktree of this branch at the freeze commit, `core.autocrlf=false`.
  OUT_DIR outside any git worktree. The rows hold block statistics only, no frames, so they may come back to the
  branch; the frames never leave the machine.

## 4. Runner and reader

- `wg_longwake_train.py <FRAMES_NPY> <OUT_DIR> <seed> ...` writes `<OUT_DIR>/<seed>.jsonl` (`.part` until
  complete; a seed with either file is refused). It reuses read 4's `wg_longwake.py` functions unchanged; only the
  block size (derived from n) and the source differ.
- `wg_longwake_train_read.py <OUT_DIR>`: ORDER and PINNED are empty until the board line, filled in their own commit.
  Refuses rows outside ORDER, hashes other than PINNED, more than one frames sha or code identity, duplicates,
  missing seeds, or any `.part`. Selfcheck (`-O`): read 4's own selfcheck, then flat synthetic rows read USABLE with
  the 1b label.

## 5. What a result does and does not license

- **Pass:** W1 0.8125 is as stable as TUNED at N 256 and N 2,048 over 812,000 ticks of recorded SHD train audio
  through CI1's projection front end, under light drive. It clears 1b. It does not clear lines 1 (posed-problem
  read), 5 (widening adopted first) or 6 (re-opened rows and the params_crc migration), and says nothing about heavy
  drive or the live front end.
- **Fail:** W1 UNUSABLE AT <N> (line named). Any TUNED recommendation stops at that width.
- Changing TUNED is always Luan's decision.

## 6. Owed before a seed runs

C+D ruling on s2 items 1 and 2, then the 62-seed board line, then a freeze commit (ORDER, PINNED), then the machine
session runs the seeds in the lock turn and returns the rows and the reader's output once.
