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
