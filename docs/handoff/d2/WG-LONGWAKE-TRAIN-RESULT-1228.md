# Result of read 1b: long wake on the SHD train split, 812,000 ticks, 2026-12-28 (SIGNED by A, B, C and D)

Plan: `WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md`, frozen 2026-12-21, amendment 1 (section 10), signed by A, B, C and D. Run and
read at commit 4f32f6dd9. Seeds 50500-50561 (board line 189), now SPENT. Luan's yes to the cost: 2026-12-28 08:40Z.

## Labels, from the frozen reader (run once, `wg_longwake_train_run/read.out`)

- **N 256: W1 USABLE AT 256 ON THIS RECORDED STREAM.**
- **N 2,048: W1 USABLE AT 2048 ON THIS RECORDED STREAM.**

W1 is weight scale 0.8125, against TUNED's 0.25. Differences are medians over 62 paired seeds, W1 minus TUNED.

| Line | Limit | N 256 | N 2,048 |
|---|---|---|---|
| drift of the firing rate, block 1 to 14 | 0.02 | -0.0000 (TUNED 0.0003) | -0.0000 (TUNED 0.0002) |
| trend over the 14 blocks | 0.02 | -0.0000 (TUNED 0.0005) | -0.0000 (TUNED 0.0005) |
| saturated share, block 14 | 0.05 | +0.0000 | +0.0000 |
| runaway after blocks 1, 7 and 14 | more than 5% of seeds | 0, 0, 0 of 62 | 0, 0, 0 of 62 |

Distinct inputs after the front end: 754,122 of 812,000 ticks (VOID line: a tenth). Largest block-to-block change of the input
mean: 1.4% of the mean (median over seeds; the reader's 0.0139 is that share). No line failed.

The program that wrote the frames file was not found (section 9). That recording i of the file is recording i of the published train
set rests on D12's equality check.

**From a separate count of the rows (report only).** Mean firing rate: TUNED 0.142 at both sizes, W1 0.158 at both. The worst
single seed moved by 0.0011 (W1) and 0.0012 (TUNED) from block 1 to block 14, and by at most 0.0033 between any two blocks. The largest
saturated share in any block of any seed was 0.004. After the input stops, W1 falls below 1% within 7 ticks at 256 units and 4 at 2,048,
TUNED within 2 (B).

All 62 seeds heard the same recordings in the same order: the seeds vary the projection and the pool, not the audio.

## What it says, by section 5

**Signed sentence:** "Weight scale 0.8125 is as stable as TUNED at 256 and 2,048 units over 812,000 ticks of recorded SHD train
audio through CI1's projection front end, under light drive (62 random pools, one and the same audio stream)."

"Stable" means the firing rate does not drift or trend, units do not saturate, and activity dies out after the input stops. It does not
mean that the pool remembers or computes better: this read measured no benefit. The two pools are not the same either: at 0.8125 the
pool fires about 11% more (0.158 against 0.142).

- It clears owed line 1b.
- It does not clear line 1 (posed-problem read), line 5 (widening adopted first) or line 6 (re-opened rows and the params_crc
  migration). It says nothing about heavy drive, about the live front end or about memory. TUNED stays; changing it is Luan's own yes.
- The frames are the SHD train split, used as unlabelled drive only. This read trains and scores nothing on them. No CI1 run reads
  anything this read produces, and no CI1 choice is made or revised from it. A CI1 amendment drafted after today discloses that
  1b's train-split block statistics were seen.

## How it ran

- Eight cloud containers, 08:45Z to about 11:20Z, up to 3 processes each. 62 seeds, 62 starts. **Repeated seeds: none.** Cut: none.
  Failed: none. `compare` passed before the reader ran.
- 45.5 core-hours; 37.7 to 49.4 minutes per seed. Peak 3.9 GB per process as the system counts it, which includes the mapped frames
  file (2.3 GB). The plan estimated 70-80 minutes and 1.5 GB.
- Every container: Python 3.14.6 free-threaded, numpy 2.5.5, one native build (79ecb06ffe48). Two processor kinds: 38 seeds on a Xeon
  at 2.30 GHz, 24 at 2.10 GHz. Both arms of a seed always shared one process.
- Every container's fixture rows equalled the reference before its first seed.
- **One setup fault, before any seed; not covered by the plan, run again without asking.** In the containers of shards 1 and 3 the first `setup.sh` stopped in the fixture step: "Intel
  oneMKL FATAL ERROR: Cannot load .../torch/lib/libtorch_cpu.so". Nothing was changed; the next run passed with the fixture rows equal
  to the reference. The cause was not found. It did not come back in those 16 seeds.
- Frames: the PC keeper's file, sha256 184259b66521... for the float32 file, rebuilt in every container and checked before use.

## Follow-ups

- CI1's record carries the dated line (section 7, item 1, D) in `specs/022-unified-brain-arc/evidence/ci1-prereg/README.md`, same branch.
- Seeds 50500-50561 to be marked spent on the board: asked of the keeper.

## Reviewers

- **C** (2026-12-28 11:27Z): CONFIRMED with two text folds, both in (the start time and the owed line above). C recounted every number
  with a separate program. C cannot check from the files that the reader ran only once, that `compare` ran before it, or the setup fault.
- **D** (2026-12-28 11:28Z): CONFIRMED and SIGNED with small text folds, all in (the 1.4% wording, the start time, the sentence on the
  same audio for all seeds). D recounted from the raw rows and ran the frozen reader again with the same output. Not checked by D:
  the fixture rows per container, the `compare` run and the setup fault, whose files are not in the commit.
- **A** (2026-12-28 11:27Z, again 19:09Z for f77c82e96050): SIGNED, both labels and the sentence; setup fault accepted. Text requests in.
- **B** (2026-12-28 11:27Z, again 19:09Z for f77c82e96050): SIGNED, both labels and the sentence with its ending; setup fault accepted. Text
  requests in.
