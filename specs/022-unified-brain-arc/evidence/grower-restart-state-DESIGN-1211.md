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
