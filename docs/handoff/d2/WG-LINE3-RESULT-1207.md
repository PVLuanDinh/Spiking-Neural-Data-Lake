# Owed line 3 result: W1 vs TUNED on the brain's own mixed input (2026-12-07, SIGNED by C+D; line 3 cleared for this stream)

**Result: W1 0.8125 USABLE at N 256 and N 2,048, under live drive and under heavy drive, on this recorded stream.**
- **What the stream is (amendment 1).** It is the wake input of the f37dd1bf brain, booted on a copy of today's lake
  with a fresh reservoir. It is NOT the live brain's own input: the live daemon runs 9986ca48, which drives no
  reservoir.
- **What was read.** Stability only (drift, trend, late saturation, runaway). No memory number was read on this
  stream (section 6).
- **Recorded stream, one recording.** 22,400 ticks; 15,418 distinct vectors. A 1,600-tick window first recurs at
  tick 7,160, with period 256.

The steps ran on Luan's machine under the frozen text WG-LINE3-PREDATA-DRAFT-1206.md with amendment 1 (sections 8,
8.1, 8.2). Seeds were 49988-50049 (62, board sha b2d843df), read once. Files are in `wg_line3_run/`:
- `wg_line3_read.out` (sha256 b4b713098ce8), the reader's full output;
- `record.json` (43196fd1e963), step 1's facts with local paths masked and no percept values;
- `RUN-NOTE-1206.md` (bcba08a64f33), the machine session's note. (Hash labels corrected at C's fold; the first
  version had them swapped.)

`percepts.npy` (sha256 8b3a822bc755...) and the rows stay on Luan's machine.

## Step 1: recording

- **Code.** f37dd1bf, clean. `_native` is `_native.cp314t-win_amd64.pyd`, sha256 4e4763cb616e. Python 3.14.6,
  free-threaded; numpy 2.5.1. Corpus cache shas are in record.json.
- **Volume.** 22,400 percepts in 45,332 brain ticks, 8,369 s wall. The 1,000-tick projection was 9,792 s, under the
  180-min cap. Not short.
- **Reds and guards.**
  - Reds "1-5 held", with red 4 in its amended form: no record in the lake, and fresh `make_reservoir(0)` equals
    the boot pool of `make_brain(seed=0)`.
  - Boot: `_r2_fault` None; every lake, time-cell, place and latch refusal count 0; reservoir and circadian
    "absent".
  - Daemon lock checked free at start and end. Live stamp did not move. 0 loopback events, 5 temp writes, the
    paths listed.
- **Live lake.** The live brain_lake.bin sha256 is unchanged after both steps.

## Step 2: pool read

- **Code.** HEAD 6826615e, `core.autocrlf=false`, clean. The pool code imports this checkout's own src. Its
  `_native` is the same 4e4763cb616e file: `native/` and `pyproject.toml` are identical to f37dd1bf.
- **Run.** 62 seeds on 4 workers, all exit 0. The reader exited 0 against ORDER and PINNED.

### Verdict lines

All lines are owed read 4's: drift 0.02, trend 0.02, late saturation 0.05, runaway more than 5% of seeds at any
probe.

| drive | N | drift W1-TUNED | trend W1-TUNED | sat14 W1-TUNED | runaway (probes 1/7/14) | verdict |
|---|---|---|---|---|---|---|
| live | 256 | +0.0005 | +0.0003 | +0.0000 | 0/0/0 | USABLE |
| live | 2,048 | -0.0014 | -0.0009 | +0.0020 | 0/0/0 | USABLE |
| heavy | 256 | -0.0021 | -0.0042 | +0.0000 | 0/0/0 | USABLE |
| heavy | 2,048 | -0.0013 | -0.0016 | -0.0024 | 0/0/0 | USABLE |

**The heavy arm counts.** TUNED's late saturation under heavy drive is 0.137 at 256 and 0.139 at 2,048, above the
0.05 NOT HEAVY line. 12% of heavy inputs sit at the clip of 1, so x3 partly binarises the input (disclosed).

## Report only

- **TUNED's own drift above 0.02** (its own line):
  - live drive: 21 of 62 seeds at 256, 8 at 2,048;
  - heavy drive: 11 at 256, 9 at 2,048.

  Seed lists are in the reader output. TUNED's median drift is about 0.012 on both drives at both widths.
- **Busiest block.** Block 0 (seed 49988, one seed shown). Rates 0.22-0.25; every arm falls quiet within 4 ticks of
  zero input.
- **The repeat.** The stream holds an exactly repeating segment, period 256, from tick 7,160 at the latest, so the
  input is not 22,400 independent ticks. The distinct count (15,418, above the 2,240 VOID line) shows the segment
  does not cover the whole stream. Its extent cannot be read from the reader output, and the array stays on the
  machine. A one-number check there could give the count of ticks inside the repeat.

## Disclosures

1. **Not the live brain's input** (amendment 1, above). The f37dd1bf brain booted with no input-map record (input
   map None) and a fresh reservoir, so the stream is that build's input path without a map. Its percept sources
   include the Gutenberg corpus and cmudict caches (shas in record.json). Re-record from the live brain once it
   runs a D14 build.
2. **One recording.** Seeds vary the pool, not the input.
3. **Stability only.** No memory read, and the T131 slot is still gated.
4. **Vacuous machine guard.** The machine session's own step-2 start guard tested a top-level `_r2_fault` key that
   the record does not have, so that one guard was vacuous. The real `boot._r2_fault` is None, and the recorder's
   own red on it held. The reds and short guards were real.
5. **Hook coverage.** The recorder's audit hook sees Python events only; native code is not seen.
6. **Leftover disk.** The first failed step-1 attempt left about 7 GB in d3-work-1206 on Luan's machine. Deleting it
   is left to Luan.

## What this clears and what stays owed

- **Clears** owed line 3, for this stream only (the f37dd1bf brain on today's lake copy), at 22,400 ticks, at N 256
  and N 2,048, for live and heavy drive.
- **Still owed before any TUNED recommendation:**
  - line 1 (posed read on REACHES ANSWERS problems);
  - line 5 (widening adopted first);
  - line 6 (re-opened rows and params_crc migration; design row only);
  - 1b (train split, about 800k ticks, on Luan's machine);
  - Luan's yes.
- **Changing TUNED** is Luan's decision.

## Claim sentence (SIGNED by C and D 04:16Z at 7fd311d4, with D's repeat amendment folded)

"On one 22,400-tick recording of the wake input of the main build f37dd1bf, booted on a copy of today's lake with no
input-map record and a fresh reservoir (not the live brain, which drives no reservoir; one recording; 31% of ticks
repeat an earlier vector (6,982 of 22,400), and 12.5% of all ticks lie in an exactly repeating 256-tick loop;
other lags were not measured; its percept sources include the corpus and cmudict caches), a pool at
w 0.8125 is as stable as TUNED at N 256 and N 2,048. That holds under the recorded drive and under x3 drive clipped
at 1 (heavy confirmed: TUNED saturates 0.14). No W1-TUNED difference in drift, trend or saturation exceeds 0.005,
and no seed of either arm runs away at any probe (62 seeds). 'As stable as TUNED' is not 'stable': TUNED itself
drifts more than 0.02 on 21 of 62 seeds at N 256 under recorded drive (8 at N 2,048; 11 and 9 under heavy drive).
Stability only: no memory was read on this stream."

**Repeat check (report only, C+D).** The script is `repeat_check.py`, copied into wg_line3_run/ when the numbers come
back. It runs on Luan's machine against percepts.npy, checked against record.json's sha, and prints numbers only:
- D: the share of ticks t >= 256 with u[t] == u[t-256] exactly, and the longest such run;
- C: the ticks inside runs of 256 or more, with and without the first copy, and the distinct count of the first
  7,160 ticks.

**Repeat check result** (run on Luan's machine 04:15Z with `python -I` on d3-work-1206b; sha ok; script
aaa322f13640; output in `wg_line3_run/repeat_check.out`):
- **D's numbers.** 13.4% of ticks t >= 256 equal u[t-256] exactly (2,974 ticks). The longest run is 1,713 ticks,
  starting at tick 7,160.
- **C's numbers.**
  - 2 runs last 256 ticks or more. Together they hold 2,289 repeat ticks, or 2,801 ticks with the first copy
    included: 12.5% of the stream.
  - The first 7,160 ticks are all distinct (7,160).
  - The whole stream has 15,418 distinct vectors, so 6,982 ticks repeat an earlier vector. The 256-tick loop
    accounts for about 2,800 of them. The rest repeat at other lags, which this check does not measure.

 unverified. The guess is the brain's idle or corpus cycle on a lake copy with no user.
