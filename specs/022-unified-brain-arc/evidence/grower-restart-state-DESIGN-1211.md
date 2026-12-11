# Grower restart state: what a flag-off restart loses, design r0 (2026-12-11, PR 23 owner; for A and B)

Basis: G5 finding (PR 69 61199982a, build record "Owed items before switch-on" section 3). The brain-level R2-c7
restart red (K1g, dev seed 15000) fails on the base with the flag off and with it on: the restored arm's next refit
holds 5 units against the twin's 4. 19 engine fields are not in `growth_state_bytes`, and with all 19 copied from
the twin, flag-on is byte-equal. A and B rate this HIGH (relay 12:29Z): restart != live is a P4b and replay
defect. This row's bar: the brain-level R2-c7 red goes green with the flag off and on.

## 1. Which of the 19 fields the next refit needs (dev, engine level, PR 23 59967b1fc)

Probe `grower-restart-state/restart_probe.py.txt`, run on the GAP4 step 11 slot harness: a tmp ledger, the standing
slot, the reading held UNSOLVED. Live engine A is killed just after the save at tick T. Engine B is rebuilt from a
copy of A's ledger, A's journal (`restore_transitions`) and A's blob (`restore_growth_state`). Both are then driven
through the same next 60 percepts, and their next refits (W, b, beta, unit ids) are compared byte for byte. For each
field, leave-one-out: all 19 are copied from A except that one.

| kill at T | restart = twin with none copied | all 19 copied | fields whose omission breaks equality |
|---|---|---|---|
| 60 | no | yes | `_prev` |
| 100 | no (2 vs 3 units) | yes | `_prev` |
| 160 | no (3 vs 2 units) | yes | `_appended`, `_pending`, `_prev` |
| 260 | no | yes | `_appended`, `_prev` |

Copying just the needed fields gives equality at every T. The other 16 are not read by the next refit at these
points.

## 2. Cause, per field (code read)

- `_appended` and `_pending`. These are BY CURRENT DESIGN of one-grower T5 (e0478c561, 2026-12-05, `_fold_pending`,
  grower.py ~580): "PENDING, restored exactly (mark 0: only rows buffered after the restart are certainly
  post-birth)". `_appended` restarts from 0 in every process. A pending candidate's verdict slice (`n_post =
  min(_appended - mark, len(buffer))`) therefore differs after a restart: it is shorter, or it reaches the
  MIN_VERDICT_SLICE floor at a different sleep. The commit then judges or prunes at another sleep than the twin
  does, which is the 5-against-4 unit count.
- `_prev`. This is BY DESIGN of hydration: `restore_transitions` restores "nothing the live chronology owns
  (`_prev`, `_prev_cat`, `observed`, `live_n`, `live_correct`)". A restart is a session boundary and no pair is formed
  across it. My engine-level twin does not cut the session, so `_prev` shows up there. The R2 brain-level twin
  already models the session boundary (that rule is on a92ccd42, where R2-c7 passed), so `_prev` is a probe artifact,
  not this row's defect. A+B may disagree; it is listed as Q3.
- `_sleep_n` differs at restart at T=100 (the fold takes the highest sleep with a row; live counts every sleep), but
  the next refit did not read it there. It is listed because the commit's due check (`p["sleep"] < now`) and the sleep
  ids both read it.
- The rest: `_prev_cat`, `live_n`, `live_correct`, `live_persist`, `transitions_buffered`, `observed` (live
  instruments and chronology); `last_admission`, `last_commit`, `refit_records`, `baselines` (partly carried),
  `_heldout_n`, `_zero_rows`, `_sign_solve_s`, `_pruned` (per-refit reports); `_unit_labels` (rebuilt from the
  ledger's birth rows by `restore_percept`; it differs at restart, but the next refit did not read it in this probe,
  and that is OWED a code read). None of these is read by a refit decision in this probe.

## 3. Proposed fix (one rule for both T5 fields)

- **F1, `_appended` from the journal.** At construction, after hydration, set `_appended = transition_origin["total"]`:
  the pairs the journal has formed over all sessions, the same count live `observe` reaches, since neither forms a
  pair across a restart or after a refused write. Live `observe` then advances it as today. Red: after a restart,
  `_appended` equals the twin's.
- **F2, the pending mark carried on the birth row.** `admit_percept` writes `birth_mark = _appended` beside
  `birth_sleep`. This is a new optional birth-row field; A and B rule on it, and it is not a LABEL field.
  `_fold_pending` restores `mark = birth_mark`, and falls back to 0 only for rows without it (pre-row births,
  disclosed). Red: kill between a birth and its verdict; the restart's commit judges the same slice at the same sleep
  as the twin.
- **F3, `_sleep_n`.** Carried in the blob as `sleep_n` (a new optional member); restore takes the max of it and the
  ledger fold. Q2: needed, or leave it to the fold?
- No change to the 16 report and instrument fields. They stay per-process and are named in the record. If any red or
  reader needs one, that reader carries it.
- A blob or ledger written before the fix reads as today (mark 0, `_appended` from the journal), disclosed. This
  matches the T5 fallback.

## 4. Reds (intents; own commit before the build)

- RS1: the probe's four kill points (T 60/100/160/260) as reds. With only the fix (nothing copied by hand), the
  restart's next refit equals the session-cut twin's (W, b, beta, ids), flag off. On the full-history branch (PR 69),
  the same red with the flag on.
- RS2: kill between a birth and its verdict sleep. Same verdict and same slice as the twin.
- RS3: an old ledger (birth rows without `birth_mark`) restores with mark 0 and counts `pending_mark_fallback`.
- RS4: the brain-level R2-c7 red (K1g, dev seed 15000) is green with the flag off on PR 23, and with the flag on
  after the PR 69 merge. That red is in the R2 instrument (PR 55), so its run is cited by sha.
- Mutant: drop `birth_mark` from the fold; RS1 at T=160 and RS2 fail.

## 5. A's question: did a signed result rely on the brain-level R2-c7 red passing?

Dated line, 2026-12-11. R2/T103 was signed MET on the cloud platform (P1 15010-17, P2 15030-37, P3 15050-57) at
pinned tree a92ccd42, where R2-c7's reds were ruled to fire on every seed and R2-c7 passed. a92ccd42 has no one-grower
T5: no `commit_percept`, no `_pending`, `_sleep_n` or `_appended` in growth/. It is not an ancestor of PR 23. So that
sign stands for the tree it was read on: the cause found here did not exist there. It does NOT carry to the PR 23
grower, or to any tree with T5, until RS4 is green. Any claim that carries T103 to the landing or the live grower
waits on this row. A and B re-check the sign only if they read that differently. The T103 reading's owner (PR 55)
should add this as a dated pointer there.

Dated line, 2026-12-11 ~14:20Z (A, with RS4 signed as a dev cloud reading, sec 12): RS4 is green on the cloud
platform at e686a8020. Carrying the T103 sign to the landing branch or to live still needs the same RS4 run on
the MACHINE tier (win32) at the landing head. RS4 with the full_history flag ON runs after PR 69 and gates the
full-history switch-on.

Dated line, 2026-12-11 (B): the RS4 instrument blob 7b8f5def predates A12.6. It used K1g_POS (half-rotation)
and has no K1g_PERM arm. It still fired here, so the dev reading stands. Any COUNTED R2 run at a PR 23 pin must
use the A12.6 instrument.

## 6. Not this row's cause: tests/test_ng_snn_decide.py restore round trip

That test fails for another reason: one-grower T4 (10bd17fc0, 2026-12-05). A format-4 blob without `beta_signed` on
a signed engine is refused (neurogenesis_engine.py ~1785). The fixture plants an unsigned fitted model into a
default (signed) engine. With `dst._signed = False` the same blob restores True. That is a fixture/T4 question,
routed to BATTERY-OWED, and not one of the 19 fields.

## 7. Questions for A+B

- Q1: F2's new optional birth-row field `birth_mark` (vs carrying the marks in the blob, which loses births after the
  last save).
- Q2: F3, carry `sleep_n` in the blob, or leave it to the ledger fold?
- Q3: `_prev`: is a restart a session boundary for R2-c7 (today's hydration rule; the bar is then the session-cut
  twin), or must the restart pair across it (a change to hydration's rule)?
- Q4: the 16 report and instrument fields stay per-process and named. Accept?

## 8. A+B round 1 (relay 2026-12-11 12:46Z): r1

A and B confirmed r0 for r1 with the changes below. Each answer cites PR 23 dd86af095.

### 8.1 `_prev` (Q3): shown, not assumed

- Rule as it stands: `restore_transitions` restores "nothing the live chronology owns (`_prev`, `_prev_cat`,
  `observed`, `live_n`, `live_correct`)" (neurogenesis_engine.py ~825), so a restart is a session boundary: hydration
  forms no pair across sessions, and the first percept after a restart pairs with nothing. The hydration rule is NOT
  changed.
- Red **RS0**: the session-cut twin is the live engine with `_prev = None` set at the kill point (exactly what a new
  session does). With F1+F2 built and nothing copied by hand, the restarted engine's next refit equals that twin's at
  every RS1 kill point. If RS0 fails with F1+F2 in, `_prev` is restored too and the result comes back to A+B.
- R2-c7 definition line (to be written into the R2-c7 text; PR 55 owner, pointer sent): "R2-c7's twin is the
  uninterrupted run with a session boundary at the kill point: a restart starts a new session, and no
  transition pair is formed across it (today's hydration rule)."

### 8.2 F1: every `_appended` increment and its journal row

- `_appended` is written in exactly two places: `= 0` at construction (~677) and `+= 1` in `observe` (~785). The
  increment runs only when `_prev is not None`, after the transition sink returned True for this percept. A refused
  write raises before the append and sets `_prev = None` (~776-779), so the next percept pairs with nothing. Each
  increment is one percept event that has a predecessor in the same session with no refused write between them.
- Hydration's `total` (`hydrate_transitions`, ~293 and ~407) counts exactly those pairs: each admitted pair is one
  percept event with an eligible predecessor in the same session, a refusal breaking the chain at the gap in `pseq`
  "exactly as" live (~765). Refused, skipped and other-session events form no pair in either path.
- F1 (unchanged): at construction, after hydration, `_appended = transition_origin["total"]`.
- Red **RS5**: a journal with refused writes (sink returns False on chosen percepts), a gap in `pseq`, and two
  session boundaries. After every restart, `_appended` equals the live twin's count, with no drift of even one.

### 8.3 F2: `birth_mark`, a one-way door (Q1)

- New optional birth-row field `birth_mark` = `_appended` at admission (F1's global count). It is written only by
  builds at or after this row. OLDER BUILDS REFUSE IT: a percept birth row with an unknown field is refused at restore
  by those builds (to be confirmed in the build; if an older build would silently ignore it, that is disclosed and
  the door is recorded as one-way by policy).
- Legacy rows (`birth_sleep` present, `birth_mark` absent) are derived by an exact rule, never guessed as 0: their
  mark is the number of journal pairs admitted before the birth row in lake order. In the live brain the ledger is
  `Ledger._over_owner_store` on the one lake (brain.py ~1964), so births and percept events share one order. If the
  order is not available (no shared lake, or an unreadable position), the restore REFUSES by name
  (`PENDING_MARK_UNDERIVABLE`) instead of guessing. A refusal closes growth fail-safe; it does not boot ungrown
  quietly.
- Red **RS3** (replaces r0's RS3): a legacy-row fixture. Derived marks equal the live marks, and an underivable row
  refuses by name.
- Restart report: whether Luan's lake holds legacy T5 birth rows (birth_sleep without birth_mark) is checked and named
  before the live restart. Not checked yet: the lake is on Luan's machine.

### 8.4 `sleep_n` (Q2): it feeds decisions; fold vs live

- Reads: `commit_percept` due set `p["sleep"] < now` (grower.py ~287-289, a DECISION); `_sleep_id(now)` names the
  sleep's rows (~290, ~365, row content); the pending birth `"sleep"` (~238); and the stuck-filling age report (~1397,
  report only).
- The fold (`_fold_pending`, ~600-607) gives the highest sleep with a row. Live counts every sleep, including sleeps
  that write none. So the fold CANNOT equal the live count exactly. A sleep with no row leaves no trace, and the
  blob would lose sleeps after the last save.
- Why the decision still agrees: after a restart the engine is not awake (`_awake = False`, ~675). The first
  `observe` sets it, and the next tick starts a sleep with `now = fold + 1`, which is greater than every pending
  `birth_sleep`. The live twin's due set at its next sleep is the same, because every pending birth_sleep is at most
  the fold. Edge: a refit on the first tick with no `observe` after a restart. There, `now = fold`, and the newest
  pending is not due while live's might be.
- Proposal (Q2' to A+B): the bar is equal DECISIONS, not an equal count. Red **RS6**: the due set at every refit
  after a restart equals the twin's, including the no-observe first-tick edge. If the edge differs, the fix is that a
  restart counts its first tick as a new sleep (`_awake = True` at construction when a fold ran). That is one line,
  and it needs A+B's ruling because it moves sleep numbering. Sleep-id VALUES in rows differ from the twin's but
  stay unique, increasing, and never reused. That is disclosed: the ids are labels, not decision inputs.

### 8.5 The 16 per-process fields, one cite each

| field | read by (outside its own writes) | feeds a decision after restart? |
|---|---|---|
| `_prev_cat` | `observe` only, for `live_persist` (~809) | no: instrument |
| `live_n`, `live_correct`, `live_persist` | `state()` (~1912-1914); metacognitive_monitor ~1139-1141 (per-tick deltas, and the monitor restarts with them); memory_diagnostic, sleep_plasticity_ab (instruments) | no: per-process instruments |
| `transitions_buffered` | slot's count C (grower.py ~1006, a decision) | restored by hydration (~821): fold-derived, not per-process |
| `_unit_labels` | admit (grower.py ~226, label rows); unit_label_gate ~811 | rebuilt by `restore_percept` from birth rows (fold-derived). It DIFFERS at restart in the probe: OWED in the build as red RS7 (restored labels equal live labels), fixed if not |
| `last_admission` | `_refit_once` record (~1196), `state()` | no: per-refit report |
| `last_commit` | none | no |
| `refit_records` | `starvation_reading` (grower.py ~791-798, report "SEEN"/"NOT SEEN"); online_readout ~301 (a test harness sum) | no: report |
| `observed` | memory_diagnostic | no: instrument |
| `baselines` | blob floors (~1556) | partly blob-carried (the last matched floors); no refit decision |
| `_heldout_n` | `state()`, sleep_pruner_census | no: instrument |
| `_zero_rows`, `_sign_solve_s` | refit record (~1393-1394) | no: report |
| `_pruned` | the yield snapshot (~953), readout_staleness (instrument) | no: per-refit report |

### 8.6 Census red (Q4, A)

`ENGINE_STATE` in neurogenesis_engine.py maps EVERY instance attribute of `NeurogenesisSelfImprove` (after
construction, after a refit and after a restore) to one of `blob`, `fold` (ledger or journal) or `process` (with a
one-line reason). Red **RS8** fails on any attribute that is not in the map, and on any `blob` entry that a blob
round trip does not reproduce. A new field cannot go missing silently again.

### 8.7 Standing items

- The T103 line in section 5 stands. A pointer goes to PR 55 (coordinator).
- test_ng_snn_decide goes to BATTERY-OWED as its own T4 format-4 cause.

### 8.8 Reds (r1 set; intents commit before the build)

RS0 (`_prev` as a session boundary), RS1 (four kill points, flag off; flag on after the PR 69 merge), RS2 (kill
between a birth and its verdict), RS3 (legacy rows derived or refused by name), RS4 (the brain-level R2-c7, cited by
sha), RS5 (`_appended` with refused writes, gaps and sessions), RS6 (due set, incl. the first-tick edge), RS7
(`_unit_labels`), RS8 (census), and the mutant (drop `birth_mark` from the fold; RS1 at T=160 and RS2 fail).

## 9. A+B confirm r1 for build (relay 2026-12-11 12:48Z); build choices and reds' intents

The claim reads "the restart equals an uninterrupted run with a session boundary at the kill point". It never reads
"equals live".

### 9.1 `sleep_n`: exact, by B's journaled sleep marker (Q2' condition 3)

- Every consumer of `_sleep_n` (condition 1):
  - commit due set `p["sleep"] < now` (grower.py ~287-289);
  - `_sleep_id(now)` in the commit's rows (`sleep_save`, prepared mask, commit: ~290, ~365);
  - the pending `"sleep"` and the birth row's `birth_sleep` (~189, ~238);
  - the fold's max (~600, ~741);
  - the stuck-filling age report (neurogenesis_engine.py ~1397).
- The fold can't match. A sleep that writes no row leaves no trace in the ledger, and percept events don't record
  which ticks were sleeps, so the journal can't derive it either. Example: kill mid-sleep k when the last row came
  from sleep j < k, with a pending candidate born at j. The twin's next refit with no observe has the candidate due
  (j < k). The fold's restart has now = j, so it is not due.
- Path taken: B's journaled sleep marker. When a ledger is bound, `tick()` writes a `percept_sleep` row
  (`{"kind": "percept_sleep", "sleep_n": n, "tick": t}`) through `record_event` BEFORE it advances `_sleep_n`. If the
  write fails, the tick raises before the increment and the sleep is retried on the next tick, so live and ledger
  never disagree. The fold restores `_sleep_n = max(markers, sleep_save rows, birth_sleep)`. That is exact for every
  sleep written by this build onwards, mid-sleep kills included. Older ledgers fall back to today's fold, disclosed.
- Live sleep numbering is UNCHANGED. The first-tick edge is fixed on the fold side by the marker. No amendment, no
  fingerprint re-pin, no movement of earlier sleep ids.
- Older builds: `record_event` folds pass an unknown kind through untouched. An older build AGREES with a
  `percept_sleep` row (ignores it); it does not refuse it.
- Scale line: one small ledger row per sleep, per bound engine.

### 9.2 F2 legacy rule, revised from r1 (stated exactly)

r1 proposed deriving a legacy mark from lake order. In the build, the ledger API exposes rows without lake
positions, and the percept journal is read through hydration, not interleaved with them. So the derivation would
need a new reader. Revised rule, still exact and not a guess:
- A legacy PENDING row (`birth_sleep`, no `birth_mark`) keeps today's T5 rule: "only rows buffered after the restart
  are certainly post-birth". Under F1's global count that rule is `mark = _appended at restore`, i.e. the journal
  total. That is exactly today's behaviour, now stated in the global count.
- Rows WITH `birth_mark` restore that mark. The equality claim covers only units born with `birth_mark` (this build
  on). Legacy pending units are named in `last_restore["legacy_pending"]` and in the restart report.
- Older builds AGREE with (ignore) the extra `birth_mark` field. They read the row with their own rule (mark 0 in
  their own count). That is recorded, so the door is one-way by policy, not by refusal.
- A+B: is this revision acceptable in place of lake-order derivation or refusal? If not, the build goes to refusal
  by name.

### 9.3 `_unit_labels` (RS7), measured

The restored labels equal the live ones in unit ids and values. The one difference is representation: `position`
is a tuple live and a list after the ledger's JSON round trip. No fix is needed. RS7 compares with sequences
normalized, and a value change fails it.

### 9.4 Reds (tests/test_grower_restart_state.py)

- RS0: `_prev`, as a session boundary. Restart equals the session-cut twin at every RS1 kill point, with nothing copied
  by hand.
- RS1: kill points T 60/100/160/260. The next refit (W, b, beta, ids) equals the session-cut twin's, flag off.
- RS2: kill between a birth and its verdict sleep gives the same verdict and slice as the twin.
- RS3: a legacy pending row (birth_mark absent) restores with mark = the journal total at restore, and is named in
  `last_restore["legacy_pending"]`.
- RS5: `_appended` equals the twin's after restarts with refused writes, a pseq gap and two session boundaries.
- RS6: due set and sleep-id equality. Sleeps that write no row are planted at every phase: mid-sleep, just before
  and just after a sleep boundary, and just before and just after a due refit. Kill at each, then the restart's due
  set at every later refit and the sleep ids in its later rows equal the twin's. Mutant: no marker gives a failure
  at the mid-sleep phase.
- RS7: `_unit_labels` equal modulo sequence type.
- RS8: census. `ENGINE_STATE` classifies all 75 attributes seen after construction, refit and restore. The red fails
  on any that is missing, and on a `blob` entry a round trip does not reproduce.
- RS4: the brain-level R2-c7 (K1g, dev seed 15000), flag off, run with the PR 55 instrument and cited by sha (after
  the build).
- Mutant: drop `birth_mark` from the fold; RS1 at T=160 and RS2 fail.

## 10. Build (PR 23, this commit): what was built, what moved, one open finding

### 10.1 Built as sec 9 states

- F1: `restore_transitions` sets `_appended = out["total"]` (the journal's admitted pairs) after the
  hydration fold. A legacy PENDING unit named in `last_restore["legacy_pending"]` takes that total as its
  mark, so both boot orders agree (Brain restores the blob BEFORE hydration, brain.py ~1976 vs ~8682).
- F2: `admit_percept` writes `birth_mark = _appended` on each birth row; `_fold_pending(ledger, births,
  ids, mark_now)` restores it, or `mark_now` for a legacy row, and returns the legacy list.
- Sleep marker: `tick()` writes `{"kind": "percept_sleep", "sleep_n": n + 1, "tick": ticks + 1}` through
  `unit_ledger.record_event` BEFORE `ticks` and `_sleep_n` advance (a refused write raises with nothing
  changed). The fold reads markers beside sleep_save rows and birth sleeps.
- `ENGINE_STATE` (neurogenesis_engine.py): all 75 attributes, blob 13 / fold 14 / process 48.

### 10.2 Moved by the build (found by the related suites, fixed here)

1. A consumer of `_appended` that sec 8.2 missed (it listed the writes, not every read): the slot's
   restart-mode opening rule (grower.py ~1037) read `_appended` as "rows since this process started". Under
   F1 the global count made a lost-tail restart open one extra time (test_gap4_step11_resync lost-tail red,
   12 vs 11). Fix: `r = _appended - transition_origin["total"]` (0 when no hydration ran), the per-process
   count it always meant. No new attribute.
2. A CLOSED process (`growth_refused` set) writes no marker: "a refused restart writes nothing (no repair
   row)" (test_one_grower_admission, two reds) and "growth stays closed after a failed commit" (T5) hold as
   written. No refit reads a closed process's sleeps; the next good restart numbers on from the markers it
   has (disclosed: a closed process's sleeps are not counted).
3. Tests updated to the new rule, none loosened:
   - test_one_grower_t5_commit pending-restore red: expected mark 0 (T5's old rule) -> the live marks
     (birth_mark), and `_sleep_n >=` tightened to `==` live.
   - test_grower_refit_estop_yield `_digest`: the blob crc drops `ledger_watermark` (a row count the tick's
     own marker advances, refit or not), and the digest now compares every non-marker ROW (stronger than the
     old row count) plus the invariant "one marker per sleep".
   - test_gap4_episode_boundary (2 reds): `inspect.getsource(_refit)` -> `_refit_once`. This broke at the
     yield build 59967b1fc (the refit body moved), not here; it was missed then. Disclosed.

### 10.3 OPEN FINDING (strict xfail AWAKE_EDGE): a kill just before a sleep boundary

RS6 phase "just_before_sleep_boundary": kill after an `observe` and before the tick that begins the next
sleep. The twin is awake, so its next tick begins sleep k+1; the restart starts asleep (`_awake` is session
state), so a first tick with no observe stays in sleep k. Measured: due SETS equal at every later refit, but
`now` and every later sleep id run one behind (180: 165 vs 166). All other phases equal, mutant (no marker)
fails mid-sleep as designed.

Options for A+B:
- (a) Count landed percepts on the marker. The engine keeps a global count of journaled percept events
  (hydration total of percept events + each observe whose sink returned True); the marker carries it;
  restore sets `_awake = journal events > last marker's count`. Exact wherever the event landed. Edge: live
  sets `_awake = True` BEFORE the sink, so a refused write still wakes live; to keep it exact, move
  `_awake = True` after the sink succeeds (a refused observation then begins no sleep: a live change, small).
- (b) Define the session boundary to include `_awake = False` (a restart starts asleep; the twin cut sets
  both). One line in the definition, no code; sleep ids then run one behind only after this kind of kill.
- Recommended: (a) if exact sleep ids matter for R2-c7 replay; (b) otherwise. Until ruled, the red stays a
  strict xfail naming this section.

### 10.4 Owed after the build

RS4 (brain-level R2-c7, dev seed 15000, flag off, PR 55 instrument, cited by sha); the legacy-row check on
Luan's lake before the live restart (sec 8.3); Y7 re-run.

## 11. Dated amendment 2026-12-11 (A+B joint rule, relay 13:53Z): AWAKE_EDGE settled by evidence, path (a)

### 11.1 Step 1: sleep-id census (red `test_sleep_id_census_every_reader_is_named`)

Every src file that reads `_sleep_n` or forms a sleep id (`_sleep_id(`, `percept-sleep-`):
- growth/grower.py: commit due set `p["sleep"] < now` (~290); `sid = _sleep_id(now)` (~353) goes into
  `prepare(sid, ticks, ...)`, and from there into the sleep_save rows (`sleep_id`, `sleep_n`, `mask_digest`)
  and the commit row; the pending birth sleep and birth row `birth_sleep` (~190, ~241); the fold (~609).
- growth/neurogenesis_engine.py: `tick()` (marker, advance) and the stuck-filling age report (~1509).
- engine/brain.py ~4425: telemetry `"sleeps"` for /api/state (report only).
Against the three tests the rule names:
- A DIGEST: YES. `joint_mask_search.mask_digest` is a sha256 over {sleep_id, tick, kept, pruned, synapses}
  (sleep_mask_apply.prepare). That digest is on the sleep_save, prepared and commit rows, R2's redo imports
  it, and unit_label_gate's saved-unit clause resolves the exact committed (sleep_id, mask_digest) pair (red
  `test_sleep_id_enters_the_mask_digest_and_the_committed_pair`).
- An RNG or seed key: no. The refit seed keys on the batch cursor, not the sleep number.
- A row compared across histories: yes, the sleep_save and commit rows (above) and the T5 pending `sleep`.
So step 2's first condition fails and (b) is out. The twin-boundary/fresh-boot red was not needed and was
not built.

### 11.2 Step 3: path (a), built

- `_percepts` (new, ENGINE_STATE fold): the count of LANDED percepts in every session. Hydration sets it to
  the number of `percept` events in the journal, and each observe whose write lands adds one.
- The marker row carries `"percepts": _percepts` at the sleep's start.
- Restore: `_awake = journal percepts > the last marker's percepts`, or `> 0` when no marker exists yet.
  `_awake` moves from process to fold in ENGINE_STATE.
- Live moves (named): `observe` sets `_awake = True` only AFTER the write lands (and after the width
  check). Before this change, (1) a REFUSED write still woke the engine, so the next tick began a sleep with
  no landed percept, and (2) a malformed-width observation woke it before raising ValueError. Neither wakes
  now (red `test_a_refused_write_wakes_nothing`). The normal path (write lands) is unchanged.
- A ledger written before markers (no marker, or a marker without `percepts`) restores awake iff any percept
  landed (no marker) or asleep (a marker without the field). Disclosed: a legacy lake's first restart may
  begin its first sleep one early. Ids stay unique and increasing, and nothing is reused.
- Granularity: the claim is per observe. A kill inside `observe` after the write landed restores awake,
  which equals the twin with that observe complete.
- Fingerprints: the blob is unchanged (no new blob member; the Gram S1 blob crc red re-run passes). Lake
  bytes change only by the marker's extra field; no marker row has reached any lake (5877aab61 is not
  landed). No cloud-held fingerprint pins `observe` or the marker. Machine-pinned K1g bytes are re-read by
  RS4, not re-pinned blind.
- Reds: RS6 `just_before_sleep_boundary` is now a plain red (the strict xfail is removed). New reds cover
  the marker carrying the landed count with restore reading it, the no-marker case, and refused or
  malformed writes waking nothing.

### 11.3 Dated line (A): episode_boundary breakage at the yield build

2026-12-11: `tests/test_gap4_episode_boundary.py` (two reds that read `inspect.getsource(_refit)`) broke at
the yield build 59967b1fc. That build moved the refit body into `_refit_once`, and the break was missed in
that build's review (only the yield and Gram files were run). Found by this row's related-suite run and
fixed at 5877aab61 by pointing both reds at `_refit_once`. Their assertions are unchanged.

### 11.4 First boot on an existing lake, and the restart list (A+B, relay 14:07Z)

- What the first boot after the upgrade does: the live lake holds percept events and sleep rows but no
  `percept_sleep` marker. The restore therefore sets `_awake = True` (any percept landed), whatever state
  the lake shut down in. `_sleep_n` restores to the fold over sleep_save rows and birth sleeps (no
  markers). The first `tick()`, with or without an observe, begins sleep fold + 1 and writes the lake's
  first marker. Every sleep id after that is above every id the lake holds, so none is reused. A candidate
  pending at shutdown (birth sleep <= fold) is due at that first sleep, as it would be after any wake.
  Red: `test_first_boot_on_a_legacy_lake_restores_awake_and_numbers_on`.
- Before the restart (owed, on Luan's machine, lake COPY): boot the build on a copy of brain_lake.bin and
  read `_awake`, `_sleep_n` and the fold's max sleep id before the first tick. Then read the first marker
  row after it (expected: awake True, sleep_n = fold, first marker sleep_n = fold + 1).
  `last_restore["legacy_pending"]` names every legacy PENDING unit (sec 9.2).
- Restart-list lines (live changes from this row):
  1. LEGACY-LAKE FIRST BOOT: the first boot restores awake and begins sleep fold + 1 on its first tick (above).
     Every later boot restores `_awake` from the markers.
  2. "A refused or malformed observe no longer wakes the engine" (sec 11.2). Only a landed percept begins
     the next sleep.
  3. Each sleep writes one `percept_sleep` row to the lake (scale: one small row per sleep). Each percept
     birth row carries `birth_mark`. Older builds ignore both.

## 12. RS4 read (2026-12-11 ~14:20Z): brain-level R2-c7, dev seed 15000, flag off: PASS

- Tree: pin of e686a8020 (the sec 11 build) with the PR 55 instrument blob 7b8f5def overlaid (the machine
  counted run's instrument). Driver: PR 55 r2_resumable_campaign.py, `--seeds 15000 --job r2`, cloud
  platform, stdlib perception tier. One job, 552 s.
- `c7_seed`: ok True. K1g True, K1g_planted True, chrono clean and scored, arms complete, positive control
  True. Reds CROSS, O_buf, DUP, REORDER, HELDOUT, MISSING, INSTRUMENT, VOCAB and WIDTH all fire. Every
  planted percept red is refused with the guard on and flagged with the guard off.
- Signed by A+B as a dev cloud reading (relay 14:19Z). B recomputed it from rows.jsonl: restore equals twin exactly
  (4/4 and 5/5 units); the 5-vs-4 bug is closed at brain level. Record lines in sec 5 (machine tier, A12.6).
- Rows: /mnt/project-files/g3/rs4-15000/ (rows.jsonl, driver-log.jsonl, driver.out). Dev seed, cloud
  platform: a reading of this build, not a counted run, and nothing about the machine tier.
- Lake-copy read tool (sec 11.4, owed on the machine): `tests/restart_state_lake_copy_read.py COPY_HOME LIVE_HOME`
  refuses when the copy is the live home or shares its brain_lake.bin. It boots the build on the copy, prints the
  restored state, ticks once and prints PASS/FAIL per expectation. Exercised in the cloud on a home built with
  markers dropped (45 percepts, legacy lake): all six PASS (awake, sleep_n 40 = fold, first tick sleep 41, one
  marker 41). The live-home refusal fired as designed.
- Y7 re-run: done in the cloud (yield design dated line, red `test_Y7_blob_round_trip_after_the_restart_state_row`).
