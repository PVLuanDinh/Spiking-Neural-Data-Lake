# Owed read 1b: long wake on the SHD train split, about 812,000 ticks, pre-data r1 (2026-12-21)

r1 folds C's and D's rulings on d0 (77a07cb03, 06:30Z), section 7. Nothing has run on real data. This is the "1b" that read 4's signed result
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

## 7. r1: C+D rulings on d0 (2026-12-21 06:30Z, both CONFIRM), folded

**Item 1 (CI1's split): wording is enough; 1b does not wait for CI1's counted runs.** The disclosure is now:
"The frames are the SHD train split, used as unlabelled drive only. This read trains and scores nothing on them. No
CI1 run reads anything this read produces. No CI1 choice (seeds, tasks, front end, any threshold) is made or
revised from this read's output (D). Any CI1 amendment drafted after 1b's result discloses that 1b's train-split
block statistics were seen (C). 1b's seeds are disjoint from CI1's seed range 741,000-743,999 (C); the board line
states it." CI1's own record gets one dated disclosure line, after the run, that read 1b drove a reservoir with the
train frames, unlabelled, with the frames' sha256 (D).

**What keeps the test split out (D).** `refuse_test_split` only checks whether the file NAME contains "test". The
guard that actually keeps the test split out is the count: the runner refuses n < 8,000 (test 2,264 recordings,
train 8,156).

**Item 2: no heavy x3 arms (C+D).** 1b says nothing about heavy drive. If a TUNED change is later put to Luan for a
context where drive can be heavy, a long heavy-drive read is owed as its own row first and the recommendation names
it.

**Folds:**
1. **Code identity pinned, not only uniform (C fold 1, D (b)).** Each input row carries `src_tree` =
   `git rev-parse HEAD:src` (a tree hash, which the docs-only ORDER/PINNED commit does not move), the commit and the
   `_native` sha256. The reader pins `SRC_TREE` (= `git rev-parse <freeze>:src`) and `NATIVE_SHA` (the machine's
   built `_native`, read before seed 1 and pinned in its own commit before any row is read) and refuses anything
   else. The result note quotes the commit. At r1 the src tree is 39ace358010b.
2. **Native build file and the clean check (C fold 2).** `src/snn_data_lake/_native.*` is gitignored
   (`.gitignore` line 193), so the built `.pyd` does not trip `git status --porcelain`. The machine session confirms
   the clean check passes before seed 1.
3. **Input order (C fold 3, D (a)).** Report-only. When any line fails, the reader prints the per-block input mean
   and norm (median over seeds) beside it. From code, not labels: CI1's memmap row i is recording i of the SHD
   train file (`D12/shd_robustness.py` asserts memmap frames and labels equal `shd_frames.read_recordings(TRAIN_GZ,
   ids)` at the same indices), so the memmap is in the published train file's order. The builder `shd_frames.py`
   is on Luan's machine only; the machine session quotes its write loop in the run note before seed 1. If that order
   is grouped (by class or speaker), the result note names it beside any failing drift or trend line.
4. **Memory (C fold 4).** The stream array is now filled in place (no 812,000-element list before `np.array`); the
   fixture smoke gives the same inputs bit for bit (block means unchanged) and 0.92 GB. Peak RSS is read off seed 1
   before more workers start.

**Seeds for the board:** 62 fresh, disjoint from 741,000-743,999.

## 8. FREEZE (2026-12-21 ~06:50Z; r1 96be010de confirmed by C and D, 06:47Z)

- **Seeds:** 50500-50561 (62, fresh), board SEEDS.md line 189; disjoint from CI1's 741,000-743,999 and every D3 line.
- **Reader** `wg_longwake_train_read.py`: ORDER = those 62 seeds; PINNED = every key the runner writes (ww.FILES +
  wg_longwake 72c3c728aa1f, wg_longwake_train 8d76197e1dec, ci1_stream_vendored 1fb26a6d1ea8, shd_pack
  295eef1755e2; recurrent_pool 4e7089a0065c); SRC_TREE = 39ace358010bd43610be73d21693a201b88b39a6.
  NATIVE_SHA stays None until its own commit, from the machine, before any row is read.
- **Owed before seed 1 (D):** the NATIVE_SHA pin commit; the run note quotes `shd_frames.py`'s write loop; the clean
  check passes on the machine. The run note also records peak RSS off seed 1 before more workers start.
- Nothing has run on these seeds.

## 9. NATIVE_SHA pin and what was owed before seed 1 (2026-12-24; nothing has run)

- **NATIVE_SHA** = 1f304aabf4cc38c574d6b5ddc2b1d5ab9c72878927844f6961691d4f7c412860, the PC's
  `_native.cp315t-win_amd64.pyd` (228,864 bytes) in `lanes\\wg-1b` at 4c92fce4c, as reported by the PC keeper; it
  matches `_native.build.json`. The runner, the src tree and every other pin are unchanged.
- **Clean check:** `git status --porcelain -- src` printed nothing there. The runner repeats it on every start.
- **Write loop:** `shd_frames.py` (sha256 fa48d79d2dd0..., D12's pin) contains no writer of `framesA_f32.npy`, so the
  run note says "writer not found". The order rests on D12's equality check (memmap row i = train file recording i).
- **One commit for the whole run.** The reader refuses rows from more than one code identity, and that includes the
  commit. The worktree moves to this commit before seed 1 and stays there until the read is done.

## 10. AMENDMENT 1 (2026-12-28, r1.1, proposed): run the 62 seeds in the cloud, not on the PC

Pre-data. The PC keeper's statement, checked 2026-12-28 02:32Z: 1b never started; `lanes\wg-1b-out` does not exist; no
file in the lanes folder carries a seed number 50500-50561; board line 189 says "nothing run"; the checkout is clean at
4c92fce4c. 1b is held on the PC and will not start there. If a PC file for these seeds turns up, this amendment is void.

**Why.** Luan, 2026-12-28 02:19Z: "Run as much as you can on the cloud, everything". The run has waited for the PC since
Dec 21.

**What changes:** where it runs, with the operating system, processor, Python and native build that go with that, and
the re-run rule. The frames, seeds, arms, blocks, probes, reds, lines, runner (8d76197e1dec) and src tree
(39ace358010b) all stay as frozen.

1. **Frames.** The PC keeper packs `framesA_f32.npy` with `wg_longwake_train_carry.py pack`. The counts are whole
   numbers, so uint8 holds them exactly (pack refuses otherwise). The keeper sends the PC file's full sha256 apart from
   the packed file. It is written here and in the reader (FRAMES_SHA) before the first seed. `unpack` takes it from
   there, rebuilds the float32 file under another name, and renames it only when the sha matches. The reader refuses
   rows whose frames are not that file. Section 3 said the frames never leave the machine; this replaces that sentence.
   SHD is a public dataset, and the file holds no labels, no speakers and nothing from the lake. It goes to the
   project's shared folder, not to GitHub.
   **PC file sha256 (from the keeper):** `184259b6652141e5e3be6937d6e751a3eee62bc56813d7277f06f35488976218`
2. **Builds.** NATIVE_SHA becomes 79ecb06ffe48..., one Linux cp314t `_native` built with maturin from this branch's
   `native/` at fecff0f9 (in a temporary copy, `requires-python` lowered from 3.15 to 3.14; no Rust source changed).
   Every container uses that one file. It replaces the PC's cp315t build 1f304aabf4cc, which never ran a seed. On the
   28,000-tick fixture (seed 0) its arm rows equal the earlier Linux build's exactly. No Windows-Linux comparison was
   made. TUNED and W1 of a seed always run in one process, so the paired lines do not depend on the machine. Python is
   3.14.6 (free-threaded) and numpy 2.5.5 in every container; setup refuses others.
3. **Several containers.** Seeds are split over containers, 3 processes each, one thread each, and OpenBLAS held to one
   kernel set (OPENBLAS_CORETYPE=Haswell). All check out the one commit that carries the signed text; the reader refuses
   a second commit, src tree, build or frames file. Before its first seed, every container runs the 28,000-tick fixture
   (seed 0), and its rows must equal `wg_longwake_train_fixture_ref.jsonl` byte for byte (only the commit name is taken
   out). If they do not, that container runs no seed and it goes to A and B. The first two containers to pass are B's
   "one seed on two containers". Processor, Python, numpy and system are written beside every start of every seed.
4. **Interruptions.** `wg_longwake_train_shard.py` applies these rules and prints no values.
   a. *Stopped from outside* is a closed list: container lost, a kill (signals 1, 2, 9, 15; exit 137), the time limit, out of memory
      (MemoryError included), disk full (errno 28 included). Such a seed is repeated from the start until it finishes.
      The same build and seed give the same rows, so a repeat is no second chance. Every start is recorded, and the
      result note lists them all.
   b. *Time limit.* We set none. The platform stops a job after 2 hours, the same for every seed. The fixture gives
      70-80 minutes per seed with 3 running. That limit cannot be raised, so if it hits one seed twice, all seeds still
      to run go on with 2 processes per container, then 1. Out of memory is handled the same way in its container.
   c. *Any other error*, a red or a crash of the native build (signals 6, 11) included: that seed is never re-run. The others finish, nothing is read from any of
      them, and it goes to A and B.
   d. *Check on repeats.* A cut seed's complete `.part` lines are kept in `parts/`, outside the folder the reader
      opens. After all 62 are in and before the reader runs, `compare` requires each of them to equal the finished
      file's line. If one differs, nothing is read and it goes to A and B.
   e. Each finished `.jsonl` is copied to the shared folder at once. Until all 62 are in and `compare` passes, only file
      names and counts are looked at. The reader then runs once.

**Cost, from the fixture:** about 4.2 ms per tick alone and 5.0-5.9 ms with 3 running, so 70-80 minutes per seed and
about 80 core-hours of work (about 100 of container time). With 8 containers that is three rounds, about 4 hours. At
812,000 ticks a process is estimated at 1.5 GB; the first round's recorded peak confirms or corrects that.

**Checked:** `pack` then `unpack` on a full-size fixture (8,156 recordings, the pack tiled) returned the same sha256; the
packed file was 37 MB. `pack` refuses the 312-recording fixture; a refused `unpack` leaves no file under the final name.
With a stub runner, the shard tool repeats after MemoryError and after a kill, refuses to repeat after a red or a
signal 11, skips a finished seed, and `compare` stops on one changed line.

**Reviewers.** Folded from the readings of 203414f31: A item 1, 3, 4a-d; B 1-4, a-e; C 1-5; and D's
reading of 23e64cf7c (crash signals, network fault in a partial copy). Two points differ from what
was asked: B's (e) "raise the limit for all" is not possible on this platform, so 4b lowers the load instead; and A's
"three times the slowest fixture time" would be about 4 hours, above the platform's 2.
