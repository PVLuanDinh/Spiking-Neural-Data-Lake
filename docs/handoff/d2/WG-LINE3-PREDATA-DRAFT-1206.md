# Owed line 3: W1 vs TUNED on the brain's own mixed input, pre-data draft d0 (2026-12-06)

This is a draft only, and nothing runs. It cannot run until three inputs exist: Luan's yes to the machine-side
step in section 2, the live front end in section 1, and T131's adopted reader for the memory part in section 5.
Nothing live changes and TUNED stays as it is. This is owed line 3 of row (b) (C+D 02:16Z), with D's 03:28Z lines:
the read must use the live front end, and it must include heavy drive.

## 1. What "the brain's own input" means here

**The stream.** The input is the sequence of 64-wide vectors that the live brain's `_drive_reservoir` receives on
its wake ticks. That is the brain's own mix of percept tiers (vision pack, audio pack, chat-driven percepts, and
whatever else the wake tick routes), after its input map. No fixture, no pack and no CI1 map is substituted.

**The front end, in order of preference:**
1. **The encoder the live lake holds** (`ci_in_input_map.json`, schema `ci_in.encoder.v1`, the frozen e-prop
   encoder, RESULT-CI-IN-PROJ-1202). A persisted brain adopts it at boot (`Brain._restore_input_map`).
2. **The encoder widening adopts**, if line 5 lands first. Then this read is cut at that N and encoder.
3. **If the live lake holds no input map,** the live brain feeds its percepts as they are (input map None). The read
   then records exactly that, and says so.

**Why recording is needed.** The lake holds no percept events (D3 read (ii), Dec 5: "lake holds no percept events").
So the stream cannot be read out of the lake; it has to be recorded from a running copy of the brain.

## 2. What it needs from Luan's machine (read-only, on a copy; for one ask to Luan)

1. **A copy of the live lake directory** (NORD_HOME), taken while the daemon is stopped or from its last flushed
   state. It is copied to a scratch folder on Luan's machine and never pushed: it holds private conversation records.
   The real lake is never opened for writing.
2. **One recording session on the copy:** `make_brain(seed=<live seed>, persist=True)` with NORD_HOME pointed at the
   copy. Then T wake ticks are run with the brain's own clock and percept sources, and every vector passed to
   `_drive_reservoir` is recorded.
   - T = 22,400 wake ticks or the first 22,400 reservoir percepts, whichever comes first. This matches owed read 4's
     length.
   - The recording hook is the same one `e1_run.wake_percepts` uses: it wraps `reservoir.percept` and records
     without altering the input.
   - Two things are recorded as found and disclosed: whether the copy's boot adopted an input map (and its
     `weights_sha256`), and the brain's tick count.
3. **What leaves the machine:** only the recorded 64-wide percept array (`.npy`), its sha256 and the boot facts in
   item 2. These are numbers derived from the brain's percepts, not conversation text.
   - Recommended: the array stays on Luan's machine, and the pool runs (section 3, under 2 GB, minutes) run there
     too, so that nothing derived from private records is uploaded.
   - Alternative, for Luan to choose: upload the array to the cloud as a draft artefact.
4. **No HEAVY-RUN.lock is needed** for the recording (minutes, one process), unless the board thread rules
   otherwise. The pool runs take about 2 minutes per seed.

The single ask to Luan would be: "Copy the live lake to a scratch folder and run one recording session on the copy
(about N minutes). The real lake is untouched and nothing private is pushed. May the pool read run on your machine
too?"

## 3. Design (the same instrument as owed read 4)

- **Arms, all fed the same recorded stream:** TUNED and W1 0.8125 at N 256 (live width). Also at N 2,048 if widening
  has not landed; if it has, at the width widening adopts instead.
- **Two drive conditions:**
  - **Live:** the recorded stream at the pool's own gain.
  - **Heavy (D's light-drive line):** the same stream with every input scaled by 3 before the pool's encoder
    (`percept(3 x u)`, clipped at 1 to match the encoder's input range), the x3 level D3's E2 named. Owed read 4's
    audio drove only about 14% firing with essentially no saturation, so its late-saturation line could hardly fail.
    The heavy condition is where it can.
  - Before data, a red checks that the heavy condition actually loads the pool: TUNED's seed-median block saturated
    share under heavy drive must be at least 0.05. If it is not, the heavy condition is reported as "NOT HEAVY"
    and is not counted as covering heavy drive.
- **Blocks, probes and lines:** owed read 4's design exactly. That means 14 equal blocks, probes on a deep copy
  after blocks 1, 7 and 14, D's paired statistics (drift, trend, late saturation), row (b)'s absolute runaway rule at
  each probe, TUNED's own drift on its own line, and the probe red. The verdict is given per width and per drive
  condition.
- **Input description (reported, not judged):** distinct vectors after the front end (VOID below a tenth of the
  ticks), block non-stationarity, and the share of each percept tier in the stream if the brain exposes it per tick.
  If the brain's mix repeats as the throwaway brain's did (225 distinct of 4,800), the read is VOID and says so.
- **Seeds:** 62 fresh seeds from the board, as in reads 2 and 4. Seeds vary the pool, not the input. The stream is
  one recording, disclosed.

## 4. Frozen lines

The lines are owed read 4's, unchanged: drift 0.02, trend 0.02, late saturation 0.05, runaway more than 5% of seeds
at any probe. They are set before any seed, apply to both drive conditions, and are never revised after the rows.

## 5. Memory part under T131's adopted reader (gated)

- D asked for this read under the reader T131 adopts. T131's confirmatory result names E.S1 (the event-code
  readout) as the only candidate, and its width ladder is running. Nothing is adopted yet.
- This part is a **named slot**. Once T131 adopts a reader by a signed line, a report-only memory read of W1 vs
  TUNED on the recorded stream is added through that reader. That reader's own task comes from its adoption text,
  and its targets are set before data in a dated amendment.
- Until adoption, no memory number is read on this stream. Wake MC through E1's ridge reads input pass-through, not
  memory (join 5a), so it is not used.

## 6. What a result does and does not license

- A pass clears owed line 3 for the recorded live mix at the stated length and widths.
- It does not clear line 1 (posed problems), line 5 (widening adopted), line 6 (re-opened rows and migration) or
  1b.
- Running the recording on a copy of the lake, and any pool run on Luan's machine, are Luan's yes.
- Changing TUNED is always Luan's decision.

## 7. Open for C+D

- (a) Whether the heavy condition is x3 input scaling, or a second recorded stream from a busier brain state.
- (b) Whether pool runs stay on Luan's machine (recommended) or the derived array may be uploaded.
- (c) Length: 22,400 ticks (owed read 4) or longer, since the recording costs minutes.
