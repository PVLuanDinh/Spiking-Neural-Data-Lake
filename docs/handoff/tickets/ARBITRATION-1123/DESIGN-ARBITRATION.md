# DESIGN ARBITRATION -- AT MOST ONE OWNER-MODE GOAL-STREAM WRITER PER LAKE ACROSS PROCESSES

Worktree lanes/arb-build-1123, branch claude/arb-owner-lock-1123, base 679990d3. Design only, no code run.
Sources read: DESIGN-G9-LIVE-HOME.r7 sections 2, 5, 6B, 8; growth/growth_loop.py (CanonicalGrowthAdapter.read_retention);
growth/goal_handle.py (GoalHandle); engine/brain.py (_r2_boot, _g9_build_store, lend_goal_handle, close);
engine/learn_daemon.py (_lock_one, _acquire_singleton); substrate/home.py (home, knowledge_path);
substrate/binlog.py (imports only). Not read in full: growth/learning_progress.py (GoalStore internals).

## 0. THE DECISION IN TEN LINES

1. Reuse the OS-level lock of learn_daemon._lock_one. Do NOT build the O_EXCL + PID file. DISCLOSED DEPARTURE from the
   commissioned wording (section 5 of the G9LIVE design: "O_EXCL, PID-recorded").
2. The primitive moves (verbatim) to substrate/binlog.py as lock_one(path); learn_daemon imports it; _lock_one is deleted.
3. A thin per-process registry plus the owner-lock wiring lives in growth/goal_handle.py (no new module, no REGIONS change).
4. The lock file is <lake path>.owner.lock beside the lake (e.g. brain_lake.bin.owner.lock). It is never written: zero bytes.
5. The lock is taken in Brain.lend_goal_handle (every call retries while not held), released in Brain.close() or by the OS.
6. The loser still gets a handle. Its events() works; its two write doors raise RuntimeError("G9_OWNER_LOCK_HELD: ...").
7. Two Brains in one process share one OS handle per lock path through the registry (refcounted). Q3 holds; disclosed.
8. No gate at boot and none at construction (Q4): the boot fold and every read are unchanged.
9. Reds are four real two-process tests plus a lock-neutered control; blast radius on existing tests is small (section 5).
10. Three commits plus a docs commit; substrate/home.py is NOT touched.

## 1. P2 FORK: OS LOCK VERSUS O_EXCL + PID

Ruling: the OS lock. Reasons from the code, not taste.
- learn_daemon._lock_one already is the tree's one exclusive-lock primitive (msvcrt.locking LK_NBLCK on nt, fcntl.flock
  LOCK_EX|LOCK_NB elsewhere). Its docstring states the property this row needs: "The OS releases it on exit OR crash, so
  there are no stale PID files to reap." P2 says exactly one lock primitive survives for this job.
- O_EXCL + PID recorded is the opposite family. After a crash the file survives, so the next process must decide whether
  the recorded PID is alive: a reaping step with two failure modes this design would own and have to red-test:
  PID reuse (a dead owner's PID now names an unrelated live process: the lake is locked out forever), and the reap race
  (two losers both see a dead PID, both delete, both create). The crash analysis the commission asked for becomes a
  permanent hazard instead of a non-issue. A stale-file-is-harmless lock removes the whole class.
- The commissioning's phrase "its own red and crash/leak analysis" is honoured: the analysis is section 6 (crash: the OS
  frees it; leak: a Brain that is never closed holds the lock until its process exits, which is the correct fail-closed side).
WHAT MOVES: lock_one (body byte-for-byte equal to _lock_one) goes to substrate/binlog.py. Why binlog.py and not
goal_handle.py: engine/learn_daemon must not import from growth/ for a file lock, and binlog.py already imports os and is the
tree's lowest file-level module. Why not home.py: it is in the later T2 write set (task item 10). learn_daemon._acquire_singleton
keeps its two paths (gettempdir machine lock, home()/learn_daemon.lock) and still calls home() and tempfile.gettempdir(), so the
AST self-check (g) in learn_daemon.main() (it asserts the CALL names "gettempdir" and "home" inside _acquire_singleton) stays true.
The daemon's two locks are NOT merged with the new one: they arbitrate daemons, the new one arbitrates goal-stream writers.
Departure to state to the owner plainly: the commissioned mechanism was "O_EXCL owner lock under home(), PID-recorded"; the
shipped mechanism is an OS byte lock on a beside-the-lake empty file, with no PID anywhere.

## 2. WHERE THE LOCK IS TAKEN AND RELEASED, AND WHAT IT LOCKS

FILE: knowledge-lake path + ".owner.lock", derived from the SAME path the owner store was built over, not re-resolved
(_g9_build_store calls knowledge_path(); record that path next to _g9_store in _r2_boot, so a NORD_HOME change between boot
and first lend cannot lock a different file). It sits in home() beside the lake, like the existing learn_daemon.lock. It is
empty and never durable state (P4b): its content carries no information, only the OS lock on its first byte does.
TAKEN: inside Brain.lend_goal_handle, under self._r2_lock, BEFORE the handle is returned. Not at owner-store construction
and not in _r2_boot: _r2_boot builds the store for EVERY persist Brain (tests, chat sessions), and Q3/Q4 forbid a new gate
there. Lend is the one site that precedes the meter branch's absent-check, which gives the ordering this row needs:
  lend (lock) -> handle.events() (catch_up, a fresh fold) -> absent-check -> record_event.
Acquiring at the write door instead would be wrong: a process could read "absent", lose the CPU, have the holder write and
close, then acquire and write a duplicate. Acquire-before-read closes that stale-read window.
RETRY: lend_goal_handle re-attempts acquisition on every call while this Brain does not hold the lock, so a process that lost
once can win after the holder closes, on its next meter read (the meter branch calls lend() per read). The handle object stays
cached (the existing assertion brain.lend_goal_handle() is handle holds). Writability is read at each door through a callable.
RELEASED: (1) Brain.close(), as its last durable step (after the flushes, so every write stays under the lock), through a
try/except like its neighbours; the registry refcount drops and the last release closes the OS handle. (2) Process exit or
crash: the OS drops the byte lock; the empty file stays and is harmless.
GOALHANDLE CHANGE: GoalHandle.__init__(ledger, lock, writer_ok) gains a REQUIRED third argument, a zero-arg callable. Both
write doors call it under the lock and raise the named refusal when it returns False; events() ignores it. The three-public-name
pin in tests/test_g9live_handle.py stays at three. The two direct constructions (goal_handle.main selfcheck, tests/
test_g9live_handle.py line ~148) pass lambda: True. Required, not defaulted: a default would be a dormant unguarded path (P3).

## 3. WHAT THE LOSER GETS

- lend_goal_handle returns normally (no construction-time or lend-time refusal): Q4, and "reads must keep working".
- handle.events() works: it is the read-only fold, so the meter's absent-check and the consumed check work in the loser.
- handle.record_event / record_sleep_save raise RuntimeError("G9_OWNER_LOCK_HELD: another process holds the goal-stream
  writer for <lake>; this Brain is read-only for goals"). A plain RuntimeError, like G9_OWNER_STORE_TORN: read_retention lets it
  propagate unchanged (its comment already says so), so it is not a LedgerError and never reads as G9_RETENTION_FINAL_CONSUMED.
- Compare G9_NO_GOAL_HANDLE: that is the branch where lend is absent (a hand-forged binding); it raises LedgerError after the
  absent-check. The new name is a sibling refusal at the write door, same fail-closed shape: nothing appended, nothing read.
- DISCLOSED, inherited from the torn-frame comment in read_retention: JointMaskSearch's judge sets _judged before its old-task
  loop, so the refused loser's judgment is spent (a retry raises SelectionLeak). Fail-closed, not a safe-retry promise.
- Dormancy of the refusal path: its live caller is every record_event call of a losing process (the meter branch).

## 4. TWO BRAINS IN ONE PROCESS (Q3: NO CONSTRUCTION-TIME REFUSAL)

Fact the design depends on: an OS byte lock conflicts between two handles even inside ONE process, on Windows (msvcrt.locking
is per open file object) and with flock (per open file description). A naive second Brain.lend would therefore LOSE to the first
Brain of its own process, and every in-process multi-Brain test would break. So the registry in goal_handle.py:
  _HELD = {normcase(abspath(lock_path)): [fh, refcount]}, guarded by one module-level threading.Lock.
  acquire(path): if present, refcount += 1 and return a token; else lock_one(path); None means held elsewhere (named refusal at
  the door); else register with refcount 1. release(token): refcount -= 1; at 0 close fh and delete the key.
Result: two Brains of one process both write, as today; Q3 keeps its "disclose only" status. WHAT STAYS DISCLOSED: two writers
inside one process are not arbitrated (the existing GoalStore single-writer class comment and the owner's per-instance _r2_lock
govern). The path key is a spelling: two spellings of one file (8.3 names, a junction, a symlinked home) could acquire twice
across the registry and then conflict at the OS level, which the OS refuses, so the failure is loser-side (fail-closed), not
silent; not verified in code.

## 5. EXISTING TESTS THAT COULD BE HIT

The lock is touched only by Brain.lend_goal_handle and Brain.close. Callers of lend_goal_handle in tests: tests/test_g9live_handle.py
(brain.lend_goal_handle, lines ~44, 99, 167), tests/test_g9live_meter.py (lines ~136, 169; the stub-handle tests assign
adapter._engine_binding["owner"].lend_goal_handle themselves and never reach the lock), and read_retention reached through the
E2b pins tests/test_canonical_adapter_ready.py and tests/test_fcc_e2b_pieces.py (they bind an owner; whether _bound_adapter's owner
is a real Brain or a stub was not verified). Subprocess users: grep over tests/ finds ~50 files with subprocess or multiprocessing, but
among files that name lend_goal_handle, owner=True, _g9_store, read_retention or G9_NO_GOAL_HANDLE only tests/test_g9_growth_adapter.py
spawns children (G9 RESTART at ~line 133, A3 RESTART at ~line 408, two more near 494 and 529). Those children build a persist Brain,
call b.close() in a finally, and their own comment shows adapter.attempt: they do not call read_retention with a meter in the
child as read, so they likely never lend; if one does, close() releases before the next child (section 6c). The restart/persistence
tests (test_brain_growth_restart, test_p4b_restart_restore, test_restart_circadian, test_growing_learner_restart, test_r2_replay_hydration
and others) never lend, so the lock is never taken there: no effect. This lazy placement is the main reason to lock at lend rather than boot.
Leak risk inside one pytest process: a test that lends and never closes keeps its registry entry and an open handle on a tmp_path file
for the process lifetime (a different home is a different lock path, so no cross-test conflict; on Windows an open handle may block
tmp_path directory cleanup, which pytest tolerates). Mitigate: the new tests close their Brains in finally.

## 6. THE IN-PROCESS SECOND-BinLog TESTS STAY GREEN, AND WHY

tests/test_g9live_owner_store.py (test_a_foreign_row_between_two_owner_uses_is_folded_once, the cursor pin
test_the_owner_store_refolds_from_a_cursor_not_from_byte_zero, and the torn-frame tests) build GoalStore(path, owner=True) directly
and append foreign frames through a second BinLog from _log. The lock sits one layer up, at Brain.lend_goal_handle and the GoalHandle
doors; GoalStore, catch_up, and BinLog are not changed by this row (no BinLog constructor added, matching the section 2 ban). Those tests
never create a Brain, a handle, or a lock file, so they cannot see the change. The commit that adds the lock must show this by leaving
tests/test_g9live_owner_store.py unedited and green.

## 7. REDS (P8) AND THE CONTROL

New file: tests/test_g9live_owner_lock.py (tmp_path homes via NORD_HOME, children spawned like tests/test_g9_growth_adapter.py:
sys.executable -B -X gil=0 -X utf8 -c, NORD_PERSIST=1, a 60 s bounded wait). Parent coordinates with FILES in tmp_path, no sleeps:
each child writes <name>.ready after its read and before its write, then polls (bounded 30 s) for the peer's .ready; results go to
<name>.result. The forced interleave runs the REAL read path: the child binds an owner and calls adapter.read_retention(pid, meter=
frozen) with a thin proxy around the lent handle whose record_event writes ready, waits for the peer's ready, then delegates. Reads
and the absent-check are untouched real code; only the barrier is added. If building an adapter in a child proves too heavy, the
fallback is the same three calls the meter branch makes (lend, events, record_event) with the same proxy (state it in the commit).
(a) test_two_processes_cannot_both_spend_the_final_read: two children, same NORD_HOME, same problem id and winner. Assert: the lake,
    folded by a plain GoalStore in the parent, has exactly ONE retention_final row for the key. RED on base: both pass the absent-check,
    both append, two rows (the duplicate this row exists for).
(b) test_the_losing_process_is_refused_by_name: from (a)'s results, exactly one child ends G9_OWNER_LOCK_HELD (RuntimeError, not
    LedgerError), the other ended normally; companion in the loser: handle.events() returns the winner's row after the winner closes.
    RED on base: no such name exists; both succeed.
(c) test_the_lock_is_released_on_close: parent Brain lends and holds; child lends and its record_event is refused (RED on base: it
    succeeds); parent closes; a second child lends and writes successfully (green on base; this half is the leak guard).
(d) test_the_lock_is_released_when_the_holder_is_killed: child lends and signals <name>.held; parent asserts a sibling child is
    refused while it lives (RED on base), then Popen.kill() (TerminateProcess/SIGKILL: no atexit, no close), then a new lender acquires
    and writes (leak guard), and the empty .owner.lock file still exists (no reaping needed).
CONTROL that is not the method: test_the_control_with_the_lock_neutered_shows_the_duplicate: test (a) again with the children patching
snn_data_lake.substrate.binlog.lock_one to return an open os.devnull handle (so the registry still runs but the OS arbitration is
gone). It must show two rows again, which proves the barrier and the duplicate are real and that only the OS lock removed them.
Release-leak mutants (run once by the builder, recorded in the commit message): skipping the registry release in Brain.close turns
(c)'s final half red; skipping the retry in lend turns a "loser wins after holder closes" check red.
Neither (c) nor (d) is red on base for its release half; each is red on base for its held half, which is declared above.

## 8. WHAT THIS ROW DOES NOT CLOSE (PLAIN LIST)

- BinLog tail truncation by a second process's construction (BinLog.__init__ -> _repair_torn_tail) on the episode, state and fact
  streams (and on the goal stream for any non-owner constructor). The lock does not stop a foreign constructor; it only stops a second
  OWNER-MODE goal writer.
- Non-owner writers of the goal stream: any Ledger(path) or GoalStore(path) built directly on a lake (sleep_mask_apply, feed_readout,
  tools) never takes the lock.
- Two Brains in one process (Q3): both write; the registry intentionally shares one handle.
- A process that never calls lend_goal_handle holds no lock and is not arbitrated; so the arbitration covers the handle's two doors, not
  every path that could ever append goal rows.
- A same-size seq/batch/unit duplicate through any non-handle door: the T2 precondition is met only for writers that go through the
  handle; T2 must still route its doors through the owner (T2's own design).
- A loser's spent judgment (section 3) and a loser that never retries after the holder exits (it retries on the next lend).
- Non-local filesystems: flock/msvcrt on a network share may not arbitrate; not verified.
- A forked child inheriting the lock fd (flock is per open file description): not verified; the daemon does not fork a Brain.

## 9. P3 AND REGISTRATION

Every new function has a live caller: binlog.lock_one (learn_daemon._acquire_singleton and goal_handle acquire); goal_handle.acquire
and release (Brain.lend_goal_handle, Brain.close); the writer_ok callable (both GoalHandle doors); the named refusal (the loser's
doors). No new module is added or removed, so run_selfchecks, snn_data_lake/__init__.py REGIONS, tests/test_g8_move_gate.py and
tests/test_grower.py pins do NOT move (binlog, goal_handle and learn_daemon are already listed in __init__.py). If the builder decides
to add a module after all, those two test pins and REGIONS move and that must be said in the commit. goal_handle.main() grows a
self-check line for the registry (two acquires of one path share, a third path does not) so the module's own selfcheck still covers it.
substrate/home.py: untouched. Brain.close is not in the brainstem envelope; none of the five brainstem files is touched.

## 10. COMMIT PLAN (one change per commit, reds first)

1. tests/test_g9live_owner_lock.py only (the four reds plus the neutered control as a skipped-until-step-3 control is NOT allowed: the
   control file lands in commit 3 with the mechanism, since it needs lock_one to patch). Commit 1 holds (a), (b), (c), (d); all red on
   base, reason as in section 7. Test-only.
2. Behaviour-preserving move: substrate/binlog.py gains lock_one (the _lock_one body); engine/learn_daemon.py imports it, _lock_one deleted,
   _acquire_singleton call sites renamed. Files: substrate/binlog.py, engine/learn_daemon.py. Gate: learn_daemon self-check (g) and
   tests/test_learn_daemon_telemetry_home.py green, and the reds of commit 1 unchanged.
3. The mechanism: growth/goal_handle.py (registry, acquire, release, GoalHandle writer_ok, named refusal, selfcheck line), engine/brain.py
   (record the lake path in _r2_boot, lend_goal_handle acquires and retries, close releases), tests/test_g9live_handle.py (the one direct
   GoalHandle construction passes lambda: True; add the writer_ok refusal case), tests/test_g9live_owner_lock.py (add the neutered
   control). Commit 1's reds go green; tests/test_g9live_owner_store.py unedited and green. Brain.py line count: check the 800-line soft
   ceiling note (brain.py is already far past it; add, do not restructure).
4. Docs: DESIGN-G9-LIVE-HOME.r7 section 5 line "O_EXCL, PID-recorded" and section 8 step 9 corrected to the OS lock with the disclosed
   departure; the residual "two unarmed processes ... spend the one-shot read twice" restated as closed for handle writers only.

## OPEN QUESTIONS FOR THE OWNER (REAL ONES)

1. Confirm the departure: OS byte lock with no PID file, instead of the commissioned O_EXCL + PID (section 1). Recommendation: confirm.
2. Is "the loser stays read-only until its next lend, and its judgment is spent" acceptable, or should a refused loser also raise at lend
   (a refusal at lend would break reads in the loser, which Q4 forbids)? Recommendation: keep as designed.

## CLAIMS NOT VERIFIED IN CODE

- GoalStore internals (learning_progress.py): that the owner store exposes its lake path; I assume the path is recorded beside _g9_store
  (GoalStore keeps self._bin = _log(path, dedup=False); no public path attribute was confirmed).
- That msvcrt.locking on a fresh empty "a+" file locks byte 0 (position) deterministically for every opener; true for learn_daemon's empty
  files, assumed here because the lock file is never written.
- Same-process OS-handle conflict on Windows and flock (stated from platform knowledge and the task text, not run; running is forbidden).
- Whether tests/test_canonical_adapter_ready._bound_adapter builds a real persist Brain or a stub owner; whether a child in
  tests/test_g9_growth_adapter.py ever lends (read from the first 25 lines of two children only).
- That a child can build a CanonicalGrowthAdapter with retention sets cheaply enough for a bounded test; the fallback is stated.
- That test_learn_daemon_telemetry_home.py and the other learn_daemon test files reference nothing of _lock_one (a grep for _lock_one and
  _acquire_singleton outside learn_daemon.py returned no test hits).
- Brain.close has no early-return path after _closed that would skip a final release placed at its end (I read its start and middle).
- Windows TerminateProcess releasing msvcrt byte locks promptly (OS behaviour, standard, not run).
