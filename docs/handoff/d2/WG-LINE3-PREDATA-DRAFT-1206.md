# Owed line 3: W1 vs TUNED on the brain's own mixed input, pre-data draft r1 (2026-12-06)

This is a draft only, and nothing runs. It cannot run until three things exist: Luan's yes to the machine-side step
in section 2, the live front end in section 1, and T131's adopted reader for the memory part in section 6. Nothing
live changes, and TUNED stays as it is. This is owed line 3 of row (b) (C+D 02:16Z), with D's 03:28Z lines: the read
uses the live front end, and it includes heavy drive.

r1 folds C+D round 1 (03:33Z), taking the stricter form where they differ:
- the live brain is not stopped;
- isolation reds;
- the heavy arm's clip disclosure and a report-only busiest block;
- pool runs on Luan's machine, with no upload of the derived array;
- the stream's repeat period reported;
- D's wording for the ask.

## 1. What "the brain's own input" means here

**The stream.** The input is the sequence of 64-wide vectors that the live brain's `_drive_reservoir`
(`engine/brain.py:2817`) hands to `reservoir.percept` on its wake ticks. That is the brain's own mix of percept
tiers, after its input map. No fixture, no pack and no CI1 map is substituted.

**The front end, in order:**
1. the encoder the live lake holds (`ci_in_input_map.json`, `ci_in.encoder.v1`), which a persisted brain adopts at
   boot (`Brain._restore_input_map`);
2. the encoder widening adopts, if line 5 lands first;
3. no input map, if the lake holds none. In that case the read records it and says so.

**Why a recording.** The lake holds no percept events (D3 read (ii), Dec 5), so the stream is recorded from a
running copy of the brain.

## 2. The machine-side step (Luan's machine; read-only on the live lake)

### 2.1 Taking the copy without stopping the brain (C+D r1)

1. `before = lake_snapshot(live)` (`substrate/home.py:606`). This costs about 6.4 s on the 3.3 GB lake, per G6's
   measurement.
2. The live NORD_HOME is copied to a scratch folder while the daemon keeps running.
3. `after = lake_snapshot(live)`. The copy is **accepted only if `after == before`**, meaning nothing was written
   during the copy. Otherwise it is discarded and retried.
4. **The copy is verified before use.** It is opened read-only, the journal prefix digest is checked against the
   live stamp's, and a torn tail (a partial last record) is dropped and disclosed.
5. **If no quiet window ever comes,** this becomes an ask for a short stop window at a time of Luan's choosing. The
   record states which way the copy was taken.

### 2.2 Recording session on the copy, with isolation reds (D r1)

The copy boots with `make_brain(seed=<live seed>, persist=True)`, NORD_HOME pointed at the scratch copy. Then 22,400
wake ticks run with the brain's own clock and percept sources.

**Reds, each a stop:**
1. **Live lake untouched:** `live_lake_untouched(live, before)` holds after the whole session.
2. **Nothing written outside the scratch folder:** every other path the brain writes (models/, logs, any second NORD
   path) is stamped before and after, and must be unchanged.
3. **No outward integration:** the copy boots with every outward integration off (chat channels, bots, anything that
   can send or answer), and the boot log shows each one disabled.
4. **Same pool as the live brain:** the live seed is recorded, and the copy's pool `params_fingerprint()` equals the
   live reservoir record's binding (red F).
5. **The recording is exact:** the recorded vector is the exact array `_drive_reservoir` hands to `percept` after
   the input map. This is checked on the first 100 ticks against a second, unwrapped copy.

The record also holds whether the copy adopted an input map (and its `weights_sha256`), and the brain's tick count.

### 2.3 Where things run and what leaves

- **Pool runs happen on Luan's machine.** The derived percept array is **not uploaded**: it is private, being
  percepts derived from chat.
- Only the reader output and hashes leave the machine: the array's sha256, the reds' outcomes and the boot facts.
- **Cost:**
  - Recording: 22,400 wake ticks. That took 37 ms per tick on a throwaway brain in the cloud (about 14 minutes),
    and up to 240 ms per tick under daemon load (about 90 minutes). The live-lake copy may be nearer the second.
  - Pool reads: about 2 minutes per seed, so roughly 30 minutes for 62 seeds on 4 workers.
  - No HEAVY-RUN.lock unless the board thread rules otherwise.

### 2.4 The ask to Luan (D's wording, N filled in)

"Copy the live lake to a scratch folder while the brain keeps running (the copy is accepted only if nothing was
written during it), boot the copy with all outside connections off for one recording session of about 15 to 90
minutes, and run the pool read there (about 30 minutes); the real lake is checked untouched and nothing private
leaves your machine."

## 3. Design (the same instrument as owed read 4)

**Arms, on the same recorded stream:** TUNED and W1 0.8125 at N 256 (the live width). If widening has not landed,
also at N 2,048; if it has, at the width widening adopts instead.

**Drive conditions:**
- **Live:** the recorded stream at the pool's own gain.
- **Heavy (pre-registered heavy arm):** every input is scaled by 3 and clipped at 1 (`percept(min(3 u, 1))`), the x3
  level D3's E2 named.
  - **NOT HEAVY red, before data:** TUNED's seed-median block saturated share under heavy drive must be at least
    0.05. If it is not, the condition is reported as "NOT HEAVY" and does not cover heavy drive.
  - **Disclosed:** the clip at 1 makes x3 partly binarise the input (any input above 1/3 becomes 1).
- **Report only (C):** the busiest natural 1,600-tick block of the recording, chosen by the mean input norm and run
  through both arms. It cannot decide anything. D doubts that a copy with no user has a busy block; it is reported
  anyway.

**Blocks, probes and lines:** owed read 4's design exactly. That means 14 equal blocks, probes on a deep copy after
blocks 1, 7 and 14, D's paired statistics, row (b)'s absolute runaway rule at each probe, TUNED's own drift on its
own line, the probe red ("block-2 summary identical") and the apply red where a map is applied. The verdict is given
per width and per drive condition.

**Input description (reported):**
- distinct vectors after the front end (VOID below a tenth of the ticks);
- block non-stationarity;
- the tier mix if the brain exposes it;
- **the stream's repeat period** (C+D r1): the first tick at which a 1,600-tick window recurs exactly, shown beside
  the verdict.

**Length:** 22,400 ticks is the confirmatory length. Anything longer is report only.

**Seeds:** 62 fresh seeds from the board. Seeds vary the pool, not the input. The stream is one recording,
disclosed.

## 4. Frozen lines

The lines are owed read 4's, unchanged: drift 0.02, trend 0.02, late saturation 0.05, runaway more than 5% of seeds
at any probe. They apply to both drive conditions, are set before any seed, and are never revised after the rows.

## 5. What a result does and does not license

- A pass clears owed line 3 for the recorded live mix at 22,400 ticks and the stated widths. The heavy arm counts
  only if it was not NOT HEAVY.
- It does not clear line 1, line 5, line 6 or 1b.
- Copying the lake, the recording session and the pool runs on Luan's machine are Luan's yes.
- Changing TUNED is always Luan's decision.

## 6. Memory part under T131's adopted reader (gated)

- This is a named slot. Once T131 adopts a reader by a signed line (E.S1's ladder is still running), a report-only
  memory read of W1 vs TUNED on the recorded stream is added through that reader. Its targets are set in a dated
  amendment before data.
- Until then, no memory number is read on this stream. Wake MC through E1's ridge reads input pass-through, so it is
  not used.

## 7. Build (2026-12-06, after Luan's yes at 16:46Z; for C+D build review, no seed yet)

Luan approved the section 2.4 ask as worded. The steps 6-8 machine thread runs it, together with its drift check on
the same copy. Three files, all under docs/handoff/d2/:

- `wg_line3_record.py` (sha256 f59c05b2a65a...): the recorder, sections 2.1-2.2.
- `wg_line3.py` (f3e1efe84368...): the pool read, section 3. It reuses owed read 4's `run_arm`, `pools`, `input_stats`
  and probe red unchanged.
- `wg_line3_read.py` (770eeab875f9...): the reader, section 4. It is owed read 4's reader per drive condition, plus
  the NOT HEAVY red. ORDER and PINNED stay empty, so it refuses, until the freeze commit names the 62-seed board
  block.

**Commands on Luan's machine.** Run them from a checkout of this branch, with the interpreter the live brain uses.
WORK and OUT must lie outside the live lake and outside any git worktree.
1. `python -I docs/handoff/d2/wg_line3_record.py <LIVE_NORD_HOME> <WORK>`
   - It prints `record.json`, which holds no percept values.
   - `WORK/copy` is the verified copy and is never booted, so the drift check may read it afterwards. The brain boots
     `WORK/boot`.
2. For each worker: `python -I docs/handoff/d2/wg_line3.py <WORK> <OUT> <seed> ...`
3. `python -I docs/handoff/d2/wg_line3_read.py <OUT>`
   - Only its printed output, plus `record.json` minus nothing private, leaves the machine.
   - `percepts.npy` and the rows stay on the machine.

**Where the build differs from section 2, each stricter or forced:**
- **Copy check.** The copy is accepted when the two live stamps are equal and every file's (size, digest) in the copy
  equals the stamp's. That makes it byte-identical, so no torn tail can come from the copy. The lake's own open still
  drops a torn tail left by the daemon, and the record says so. If 5 tries find no quiet window, the run stops: the
  fallback stop window is a separate stop and restart of the live brain, a separate yes from Luan (D, r2).
- **Red 3.** Every outward connection is refused at the socket layer for the whole process, and any attempt is a
  stop. This is stricter than reading the boot log.
- **Red 5.** On the first 100 percepts, the recorded vectors are replayed into a deep copy of the boot pool. Its
  fingerprint must equal the live pool's after each percept. A second unwrapped boot would not reproduce the
  stream, because the brain's own clock and sources are not repeatable across boots.
- **Red 4.** The lake's reservoir record must restore (`_reservoir_restore_note is None`), its whole binding must
  equal the copy's pool, and `params_fingerprint()` must equal the record's `params_crc`. The seed is the record's
  own.
- **Live-home guard.** `SNDL_LIVE_HOME_GUARD` is armed, and NORD_HOME passes `assert_not_live_home` against the
  given live home.

**Reds seen firing in the cloud** (on a throwaway lake, not Luan's):
- red 1, a stray file written into the "live" folder mid-run;
- red 3, a connect attempt on the first tick;
- red 5, the pool fed a vector differing by 1e-3 at percept 5 ("replayed tick 5 differs");
- no quiet window, a stamp changing on every try;
- a copy retried once after one changed stamp, then accepted.

The reader's selfcheck passes three cases: flat, NOT HEAVY, and heavy-only drift.

**Cost, corrected.**
- About half the brain's ticks are wake ticks (measured: 493 percepts in 1,000 ticks, 42 ms per tick, on a
  throwaway brain). So 22,400 percepts take about 45,000 ticks: about 32 minutes at cloud speed, and up to about 3 h
  at the 240 ms per tick seen under daemon load. That is longer than the 90 minutes named in the ask. The tick cap is
  89,600; a short recording is refused by the pool read.
- The pool read takes 139 s per seed in one process (cloud, fixture stream), so about 40 minutes for 62 seeds on 4
  workers.

### 7.1 C+D build review folds (17:02Z) and Luan's length yes (17:08Z)

C and D confirmed c92de56b with changes, all folded before step 1.
- **C1, code provenance.** record.json `code` holds:
  - `snn_data_lake.__file__`;
  - the git commit and dirty state of its tree;
  - the Python version, the implementation and whether the GIL is off;
  - the numpy version;
  - the sha256 of the brain's two corpus caches.

  The pool rows carry the record, and the reader prints `code`.
- **C2, the daemon stays off.** The daemon's machine-wide OS lock is taken and released at the start and again
  before red 1; the record names both checks. A held lock stops the run, and the stop names which check fired.
- **D2 and D3, audit hook.** A `sys.addaudithook` stops the process at once (exit 3, `os._exit`) on:
  - any write-mode open, rename, replace, link, remove, rmdir, mkdir, truncate, chmod or utime under LIVE;
  - any write outside WORK. The system temp folder and `os.devnull` are allowed; temp writes are counted.

  The end snapshot of LIVE is kept as a second check. If it moved, the stop names it as not from this process.
  The hook is installed after the copy and the imports, so it covers the brain's whole session. The copy phase
  only reads LIVE, and red 1 re-checks that. torch's import runs `ldconfig` as a child process, so torch is
  imported before the hook. Bytecode writing is off.
- **D4, network and child processes.** The hook stops on:
  - any non-loopback name lookup (`socket.getaddrinfo`, `gethostbyname`);
  - any connect, `sendto` or `sendmsg`;
  - any child process (`subprocess.Popen`, `os.system`, exec, spawn, `posix_spawn`, fork, startfile).

  Loopback events are counted, not stopped. Wording: "refused at the Python audit layer" (C); a C extension's own
  sockets are not seen.
- **D1, wall cap.** `--cap-min` defaults to 180, per Luan's 17:08Z yes to about 3 hours. The first 1,000 ticks are
  timed, and a projection past the cap stops the run there. At the cap the run stops cleanly and is marked short.
  A short run writes no percepts.npy, and the pool read refuses it.
- **D5.** WORK/copy is snapshotted before the boot and checked unchanged at the end.
- **D6.** The reader refuses if owed read 4's source label is not found to replace.
- **D7.** Free disk must exceed 3 x the lake + 1 GiB before copying.
- **C low.** No `.git` may exist in any parent of WORK or OUT.
- **Found while folding: the brain fetches a corpus from the web.** `corpus_stream` fetches Pride and Prejudice from
  gutenberg.org when `<temp>/sndl_corpus.txt` is absent. The hook stopped the cloud smoke on that lookup. The
  recorder therefore refuses before boot if either corpus cache is absent, so the copy uses the same text as the
  live brain. Each cache's sha is recorded.

**Reds seen firing in the cloud at the fold**, on a throwaway lake:
- a write under LIVE (the file is never created);
- a write outside WORK;
- a name lookup, by host name and by numeric IP;
- a child process;
- the daemon lock held by another process;
- replay differing at percept 5;
- wall cap reached, with the run marked short;
- the projection stop at 1,000 ticks (36 min > a 1 min cap);
- a corpus cache absent.

A clean smoke ends with reds "1-5 held", temp_writes 5 and loopback 0.

### 7.2 Freeze (2026-12-06)

- **Seeds** 49988-50049 (62, board SEEDS.md sha256 b2d843df3ef1..., owner D3) are written as the reader's ORDER.
- **PINNED** is the runner hashes at fold commit 8c58b534: wg_line3 47ba77069124, wg_line3_record 28d8b234bfa1, and
  owed read 4's files unchanged.
- **The text above is frozen.** No line is revised after any row.
- **Step 1, the recording,** may run once C+D confirm the folds.
- **Step 2, the pool read,** runs on these seeds only, after step 1's record.json holds reds "1-5 held" and short
  false.

### 7.3 Re-pin of the recorder only (D r3, C lows; 17:13Z)

The pool runner, the reader logic, ORDER and every other pin stand as frozen at f1a0b005. Only
`wg_line3_record` is re-pinned, to ee2d1f8cd96c.
- **Loopback lookups.** A lookup counts as loopback only for the exact names "localhost" and
  "localhost.localdomain", or an address where `ipaddress` reports `is_loopback`. Any other lookup stops the run.
- **Connect and send stop, loopback included.** Any connect, `sendto` or `sendmsg` stops the run. The cloud smoke
  showed 0 loopback events from the brain, so no port is allowed.
- **Bind.** Any `socket.bind` to a non-loopback address stops the run (an inbound listener). A loopback bind is
  counted.
- **Guarded temp files (C).** A write to the daemon's lock or to either corpus cache stops the run. The only
  exception is the recorder's own lock check.
- **The record lists:**
  - the distinct temp paths written;
  - which daemon lock was checked (only the "default" instance's);
  - that the hook sees Python-level events only;
  - that the brain's own percept sources include the corpus and cmudict caches, with their shas.

**Seen firing in the cloud:**
- a lookup of "localhost.example.com";
- a bind to 0.0.0.0;
- a connect to 127.0.0.1;
- an append to the corpus cache.

A clean smoke still ends with reds "1-5 held".

## 8. Amendment 1, pre-data (2026-12-06 ~22:00Z): the live brain has no reservoir

**What was found.** Nothing ran: step 1 failed before boot, and WORK was never created. The facts below were read
on Luan's machine, read-only.
- **The daemon's code.** The live daemon runs from the main checkout through .venv-lake, at 9986ca48 (Nov 2), with
  30 dirty files. That code predates D14 (70f7c2cd, Nov 29): its brain.py has no `_drive_reservoir`, no
  `make_reservoir` and no `RESERVOIR_STATE`.
- **The lake.** The lake copy holds no `reservoir_pool.json` record.
- **The consequence.** Section 1's stream, "what the live brain's `_drive_reservoir` hands to `percept`", does not
  exist on today's live brain. Line 3 as framed cannot run.

**The change.**
- **The brain that records** is origin/main f37dd1bf, the nearest build with the D14 reservoir. It runs from a clean
  worktree at that commit with its own built `_native`. A bare src folder fails: `_native` exists only in a built
  tree. That src goes first on the import path through the new required `--src` argument (`python -I` stays).
- **Reds on the code** (new). The recorder stops unless:
  - the imported package lies under `--src`;
  - the tree's commit is exactly f37dd1bf2081191170876d7bf447956bb0616224;
  - the tree has no tracked changes. Untracked build output is allowed.
- **Red 4, relaxed.**
  - When the lake holds a reservoir record, red 4 is unchanged.
  - When it holds none, as now: the boot note must read "absent: fresh pool ..." and the boot pool must equal
    `make_reservoir(0)`, binding and fingerprint. 0 is the daemon's seed: `make_brain(seed=0)` in learn_daemon.py at
    both commits.
  - The record states which form of red 4 held.
- **Unchanged.** Reds 1-3 and 5, the audit hook, the 180-minute cap, the corpus-cache refusal, the pool read, the
  reader, ORDER, and the other pins. Only `wg_line3_record` is re-pinned, to 6abc7b44f774. f37dd1bf has no input map (CI-IN
  is not on main), so `input_map_sha256` reads null.

**What a result is now.**
- It is: the f37dd1bf brain's mixed wake input when booted on a copy of today's lake with a fresh reservoir.
- It is NOT the live brain's own input. The live brain runs 9986ca48 and drives no reservoir.
- A pass clears line 3 for that stream only. Once the live brain runs a D14 build, the stream can be re-recorded
  from it under section 2 as frozen.
- This is disclosed beside every verdict line.
- Booting newer code on a lake written by older code is part of the run. Any boot refusal or migration error is a
  stop, reported as is.

**Seen in the cloud** (on a throwaway empty lake; origin/main worktree with `_native` copied from this branch's
build, since native/ is identical between the two commits):
- **A clean run:** reds "1-5 held"; red4 "amended: no record in the lake; factory pool at seed 0, fresh state";
  code f37dd1bf, dirty false.
- **The code red fired:** with --src pointing at this branch, "not f37dd1bf clean".
- **The amended red 4 fired:** with the factory pool built at another seed, "boot pool != factory pool at the live
  seed".

**Machine steps (no live change).**
1. `git worktree add --detach <WT> f37dd1bf` from the main checkout, after fetching origin. Build `_native` into
   `<WT>/src` (`maturin develop -m native/sndl-python/Cargo.toml`, or an editable install into a scratch venv). Never touch the main checkout's own
   tree or .venv-lake's install.
2. `python -I <branch>\docs\handoff\d2\wg_line3_record.py D:\AI-project\lanes\lake-copy-1206\g10-copy <WORK> --src <WT>\src`
   - Use a free-threaded interpreter whose packages satisfy f37dd1bf.
3. The pool read and the reader are unchanged.

### 8.1 Amendment 1 folds (C+D confirmed aede39d3, 21:59Z); recorder re-pinned to 7dde3479f094

- **Boot state (C).** record.json `boot` holds:
  - `_r2_fault`;
  - the input map's record, or "fresh: none" (null on f37dd1bf);
  - every `state()` key naming restore, refusal, fault, growth or r2, which covers the growth gate and the lake,
    time-cell and place refusals.

  A `_r2_fault` that is not None stops the run.
- **Native pin (C+D).** `code` holds the imported `_native` file's path relative to --src and its sha256.
- **Seed (C).** The record states `reservoir_seed` and `brain_seed`, and red 4's line reads "fresh
  make_reservoir(0) equals the boot pool of make_brain(seed=0), the daemon's seed".
- **Dirty check (D).** Plain `git status --porcelain`: any untracked file that is not ignored refuses the run. The
  gitignored `_native` build stays allowed; in the cloud worktree it showed 0 status lines.

**Seen in the cloud:**
- `_r2_fault` set to pending is a stop;
- an untracked file in the worktree reads as dirty and stops the run;
- a clean run on an empty lake ends with reds "1-5 held".

### 8.2 Step 2 imports its own src (22:07Z); wg_line3 re-pinned to 5f7edbb6140a

Under `python -I`, step 2 imported the interpreter's installed package. On Luan's machine that package is the
9986ca48 main checkout. Step 2's pools come through `wg_longwake.pools` → `wg_measure` / `wg_wide`, which import
`engine.brain.make_reservoir`, `reservoir.recurrent_pool` and `carried_state_campaign.TUNED`, and through
`d2_sweep` / `e1_run` they import `neuronal_avalanches` and `criticality_regulator`. 9986ca48 has no
`make_reservoir`. PINNED hashes this checkout's files, so stale imported code would not show in the pins.

**The fix.**
- `wg_line3.py` puts its own checkout's `src` first on the import path. That is the folder PINNED hashes.
- It refuses unless `snn_data_lake` imports from there.
- Each input row records the imported `_native`'s path and sha256 (`pool_code`), and the reader prints it.
- `native/` and `pyproject.toml` are byte-identical between this branch and f37dd1bf, so the f37dd1bf build's
  `_native` may be copied into this worktree's `src/snn_data_lake/`.
- The machine uses a fresh worktree with `core.autocrlf=false`, so its files match the pins byte for byte.

The pool read now: the reader's PINNED wg_line3 is 5f7edbb6140a. ORDER and the other pins are unchanged. The cloud smoke on a
fixture stream ran end to end with `pool_code` recorded.
