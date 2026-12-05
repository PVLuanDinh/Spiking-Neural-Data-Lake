# DESIGN ARBITRATION r3 -- AT MOST ONE OWNER-MODE GOAL-STREAM WRITER PER LAKE ACROSS PROCESSES

Worktree lanes/arb-build-1123, branch claude/arb-owner-lock-1123, base 679990d3. Design only; r1 and r2 are untouched. r3 folds
REVIEW1 (B1-B4, C1-C9, N1-N5, round 1) and CONFIRM1-design-opus.md (N-A, N-B, O-1, O-2, round 2), each checked against the code
(the FOLD TABLE at the end records every verdict). Sources: DESIGN-G9-LIVE-HOME.r7 sections 2, 5, 6B, 8; growth/growth_loop.py (CanonicalGrowthAdapter.read_retention);
growth/goal_handle.py (GoalHandle); engine/brain.py (_r2_boot, _g9_build_store, lend_goal_handle, close, _closed);
engine/learn_daemon.py (_lock_one, _acquire_singleton); substrate/home.py; substrate/binlog.py; growth/learning_progress.py
(GoalStore._bin, catch_up).

## 0. THE DECISION IN TWELVE LINES

1. Reuse the OS-level byte lock of learn_daemon._lock_one; drop the commissioned O_EXCL + PID file. DISCLOSED DEPARTURE.
2. `lock_one(path)` moves VERBATIM to substrate/binlog.py (own commit); learn_daemon imports it; _lock_one is deleted.
3. The in-process registry (acquire / release / token) lives BESIDE lock_one in substrate/binlog.py: one home for the OS lock
   and its in-process sharing. goal_handle.py gets only a callable; its docstring "Nothing here names a lake path" stays true.
4. The lock file is <store lake path>.owner.lock, empty, never written. Path comes from the store actually opened (section 2).
5. Taken in Brain.lend_goal_handle under self._r2_lock, before the handle is returned and before the caller's events(); retried on
   each lend while this Brain holds no token; never acquired once the Brain is closed.
6. Released in Brain.close() under self._r2_lock, inside a finally that wraps the whole close body; or by the OS on exit/crash.
7. writer_ok is a PER-BRAIN flag: set only by that Brain's own successful lend, cleared only by that Brain's release; it never
   acquires and never reads the registry.
8. The loser still gets a handle: events() works; both write doors raise RuntimeError("G9_OWNER_LOCK_HELD: ...").
9. Two Brains in one process share one OS handle per path (refcounted, one idempotent token per Brain). Q3 holds; disclosed.
10. No boot, construction or lend refusal (Q4). _r2_boot changes by one recorded path only.
11. Reds (a)-(g) are real tests (all REQUIRED); the ablation control is an eighth. Commit plan: reds, verbatim move, mechanism, docs.
12. substrate/home.py is untouched; no module added or removed; no REGIONS change.

## 1. P2 FORK: OS LOCK VERSUS O_EXCL + PID (unchanged ruling, sharpened)

Ruling: the OS lock. learn_daemon._lock_one is the tree's one exclusive-lock primitive (msvcrt.locking LK_NBLCK on nt, fcntl.flock
LOCK_EX|LOCK_NB elsewhere) and its docstring states the needed property: "The OS releases it on exit OR crash, so there are no
stale PID files to reap." O_EXCL + PID needs a reap step with two owned hazards (PID reuse locks the lake out forever; two losers
both reap and both create). The commissioned "crash/leak analysis" is section 6.
WHAT IS LOST, stated for the owner (review answer 9): (i) attribution: no PID anywhere, so the refusal cannot name the holder and
no tool in this tree reports the holder; writing a PID into the file would break the fixed-byte rule (section 2) unless the lock moved
to an offset beyond the text; (ii) FORK is FAIL-OPEN (section 8); (iii) on Windows the release after close or kill can lag
(section 6); (iv) network shares are unreliable for both designs.
WHAT MOVES: only lock_one (body byte-for-byte). It goes to substrate/binlog.py (already imports os; lowest file-level module; engine
must not import growth for a file lock; home.py is in T2's write set). The daemon keeps its two locks (gettempdir machine lock,
home()/learn_daemon.lock), still calls tempfile.gettempdir() and home() inside _acquire_singleton, so learn_daemon.main()'s AST
check (g) (asserts the CALL names "gettempdir" and "home" in _acquire_singleton) stays true; the review grep found _lock_one,
_acquire_singleton, _LOCK_FH, msvcrt and fcntl only in engine/learn_daemon.py. The daemon locks are NOT merged with this one.
C5 DECISION: lock_one is NOT changed (no seek(0)). The locked byte is the file position, which "a+" puts at EOF, so every opener
locks the same byte only while the file stays zero bytes. The REGISTRY enforces that: after lock_one returns it checks
os.fstat(fh.fileno()).st_size == 0; if not it unlocks, closes and refuses as G9_OWNER_LOCK_HELD with reason "lock file is not empty"
(fail-closed, read-only). Nothing in the tree writes the file (review grep). DISCLOSED: the daemon's two locks inherit the same latent
hazard (an operator writing into learn_daemon.lock makes openers lock different bytes); not fixed here, so no behaviour change to
lock_one and no extra commit.

## 2. WHERE THE LOCK IS TAKEN AND RELEASED, AND WHAT IT LOCKS

FILE (C8): the path the store actually opened. In _r2_boot, right after `self._g9_store = self._g9_build_store()`, record, ONLY AFTER a successful _g9_build_store (a refused boot leaves the store None and records nothing),
`self._g9_lock_path = self._g9_store._bin.path + ".owner.lock"` (GoalStore keeps _bin = _log(path, dedup=False); BinLog.path is the
string handed to BinLog; catch_up already reads self._bin.path). This is a private read across classes at ONE site, commented as a
coupling; no GoalStore edit. lend reads it with getattr(self, "_g9_lock_path", None) (absent means no lock attempted; lend already refuses by name when the store is absent; _r2_boot has one call site, Brain.__init__, so the path is never reset under a live token). Not a second knowledge_path() call, so a NORD_HOME change after boot cannot lock a different file. The
registry key is os.path.normcase(os.path.realpath(path)) (junction and symlink spellings collapse; hardlinks do not: N3, section 8).
TAKEN: Brain.lend_goal_handle, inside "with lock", so before the handle is returned and before the caller's events():
  lend (token) -> handle.events() (catch_up, a fresh fold) -> absent-check -> record_event.
Acquiring at the door instead is wrong (stale read, B2). RETRY: while this Brain holds no token, every lend calls acquire again, so a
loser can win after the holder closes (red (e)). The handle stays cached (brain.lend_goal_handle() is handle holds).
B4 RULE (beside the retry rule): once self._closed is True, lend_goal_handle never acquires; it still returns the cached handle, whose
writer_ok is False (reads work, doors refuse). Without this, a lend after close would take the OS lock and the second close() would
return early at the _closed guard, leaking the lake's writer slot for the process life.
B2 SEMANTICS (pinned): writer_ok() = "this Brain holds a token": the callable reads ONE attribute of its own Brain (`self._g9_lock_token
is not None`), set by that Brain's own successful lend inside _r2_lock, cleared by that Brain's release inside _r2_lock. It never
acquires and never reads the registry or any per-path state. Failure cases this closes: (i) retry-at-the-door: lend fails, events()
absent, holder writes and closes, the door acquires, appends = two rows; (ii) per-path state: Brain B1 lend failed, holder wrote and
closed, sibling Brain B2 acquired the path, B1's door sees "held" and appends = two rows.
B1 ORDERING (pinned): close() releases UNDER self._r2_lock: take the lock, set this Brain's token to None, then registry.release(token).
The doors' writer_ok() check and append already run under the same lock (GoalHandle doors do "with self._lock"), so close cannot free
the OS lock between a door's check and its append (the interleave: A.T1 inside the append, A.T2 closes and frees the lock, B acquires,
folds before A's frame lands, appends = two rows). Cost, disclosed: close waits for an in-flight read_retention on another thread, so an atexit close() BLOCKS behind a daemon thread parked while holding _r2_lock (the lock is released only after that read returns). release_owner NEVER raises (N-B): an unlock OSError is recorded, the handle is still closed and the key still deleted, so close's finally cannot raise.
C2 (finally): the existing close body (everything after the `self._closed = True` line) is renamed to a private _close_steps(); close()
becomes: the guard, set _closed, then `try: self._close_steps() finally: <release under _r2_lock>`. This is the smallest diff to a
function already far past the 800-line ceiling (N4) and releases even when an earlier bare call (_flush_growth, _flush_prototypes,
_flush_circadian, _flush_coverage, _flush_interaction_learner) raises. Non-persist Brains have no _r2_lock/token: the finally is a no-op
for them (getattr guards).
REGISTRY (C3), in substrate/binlog.py, module-level names acquire_owner(path) and release_owner(token), NOT GoalHandle attributes (the
vars(GoalHandle) / dir(type(handle)) three-name pins stay at three):
  - one module threading.Lock (_HELD_MUTEX) held across the dict lookup AND the lock_one call, so two threads never both miss;
  - _HELD = {key: [fh, refcount]}, read or written only under the mutex (free-threaded build: never outside it);
  - acquire returns a NEW token object per call, or None; a Brain holds at most one (lend does not re-acquire while it holds one);
  - the size-0 check (C5) and, on any failure, a recorded reason string, happen inside the mutex;
  - release(token): NEVER RAISES; a no-op for None or an already-released token (token.released set under the mutex); else refcount -= 1; at 0:
    on nt msvcrt.locking(fd, LK_UNLCK, 1) then fh.close(), on posix fcntl.flock(LOCK_UN) then close, then delete the key, all under the mutex (C4);
    an OSError from the unlock is caught and recorded (the close and the delete still run).
N1: open() failures (unwritable home) inside lock_one raise OSError: acquire catches OSError and returns None with the reason, so the
Brain is read-only with "G9_OWNER_LOCK_HELD: cannot open the lock file (<error>)"; lend never raises for a lock reason (Q4, reads work).
GOALHANDLE: GoalHandle.__init__(ledger, lock, writer_ok) gains a REQUIRED third argument (zero-arg callable); both write doors call it
under the lock and raise the named refusal when it is False; events() ignores it. All three construction sites change (review grep,
complete): Brain.lend_goal_handle (passes its own flag reader), goal_handle.main() (passes lambda: True), tests/test_g9live_handle.py
test_every_door_and_the_read_take_the_owner_lock (passes lambda: True).

## 3. WHAT THE LOSER GETS

- lend returns normally (no refusal at construction, boot or lend: Q3, Q4); handle.events() works, so the absent-check and the CONSUMED
  check work in the loser.
- record_event and record_sleep_save raise RuntimeError("G9_OWNER_LOCK_HELD: another process holds the goal-stream writer for <lake>;
  this Brain is read-only for goals" + the reason when it is a lock-file reason). A plain RuntimeError like G9_OWNER_STORE_TORN:
  read_retention lets it propagate unchanged, so it is never a LedgerError and never reads as G9_RETENTION_FINAL_CONSUMED.
- Compare G9_NO_GOAL_HANDLE: that branch is "lend absent" (a hand-forged binding), a LedgerError after the absent-check; the new name is
  a sibling refusal at the write door with the same fail-closed shape: nothing appended, nothing read.
- DISCLOSED (inherited from the torn-frame comment): JointMaskSearch's judge sets _judged before its old-task loop, so a refused
  loser's judgment is spent (a retry raises SelectionLeak). Fail-closed, not a safe-retry promise.

## 4. TWO BRAINS IN ONE PROCESS (Q3)

An OS byte lock conflicts between two handles in one process (msvcrt per open file object; flock per open file description), so a naive
second lend would lose to its own process. The registry shares one OS handle per key: a second acquire in the process bumps the
refcount and returns its own token; both Brains are writable, as today. Disclosed: two writers inside one process are not arbitrated
(GoalStore single-writer class comment; each Brain's own _r2_lock). Two spellings of one file that realpath does not collapse acquire
twice in the registry and then conflict at the OS, which refuses the second: loser-side, fail-closed.

## 5. EXISTING TESTS THAT COULD BE HIT (C9 corrected)

The lock is touched only by Brain.lend_goal_handle and Brain.close.
- tests/test_g9live_handle.py (lend at ~44, 99, 167; the GoalHandle construction near line 148) and tests/test_g9live_meter.py (~136,
  ~169; its stub-handle tests assign lend_goal_handle themselves and never reach the lock): edited or touched as stated in section 2.
- tests/test_canonical_adapter_ready.py: its _bound_adapter owner is a types.SimpleNamespace with no lend_goal_handle (review): takes
  the no-handle branch, untouched.
- tests/test_fcc_e2b_pieces.py: _owner is a real make_brain(persist=True) in a throwaway home, closed in finally.
  test_two_concurrent_metered_reads_under_one_key_consume_exactly_once reaches lend from several threads of ONE Brain: stays green
  because acquisition runs under _r2_lock and a Brain holds one token (C3b).
- tests/test_g9_growth_adapter.py: REFUTED in r1 ("their children never lend"). The child of test_final_retention_is_refused_in_a_fresh_process
  (~line 460) builds a real CanonicalGrowthAdapter and calls ad.read_retention('ii.twin', meter=m) twice, so it reaches lend and takes the
  lock. It stays green because the parent calls brain.close() before spawning (release happened) and the child's absent-check raises
  G9_RETENTION_FINAL_CONSUMED before any door. That green now DEPENDS on release-in-close working, including when a flush raises (C2) and
  on no re-acquire after close (B4). The A3/G9 RESTART children (~133, ~408) build a persist Brain and close in finally; they were read
  only to their first lines and are not known to lend.
- Restart/persistence tests (test_brain_growth_restart, test_p4b_restart_restore, test_restart_circadian, test_growing_learner_restart,
  test_r2_replay_hydration, others): never lend, never lock.
- N2: a lent-and-never-closed Brain keeps an open handle on <lake>.owner.lock; throwaway_home (ignore_cleanup_errors) would record the home
  in _LEFTOVER_HOMES, which test_no_g9_test_leaves_its_home_behind asserts on. Every lend-reaching fixture read closes in finally
  (g9live_support._live_brain, the _owner helpers), and the new tests must keep that discipline.
Useful for the reds: that child is a working template for a real adapter in a child (the lake must first be prepared by the parent:
bind 'ii.xor' and 'ii.twin', close, then spawn).

## 6. CRASH AND LEAK ANALYSIS (the commissioned analysis)

- Crash/kill: the OS drops the byte lock with the process. The empty file stays and is harmless (no reap). On Windows the drop after
  TerminateProcess or after close is documented as possibly delayed (C4): tests (c), (d), (e) take the next lender's acquisition with a
  bounded poll (10 s at 50 ms) after close(), or after Popen.kill() then Popen.wait(), never a single attempt.
- Leak: a Brain never closed holds the lock until its process exits (fail-closed side). A close that raises early still releases (finally).
  A lend after close never acquires (B4). Release is idempotent per token, so a double close or double release cannot drop a sibling's hold.
- Handle inheritance: Python opens files non-inheritable (PEP 446); the tests' subprocess.run children do not inherit the holder's handle.
  Platform knowledge, not run.

## 7. REDS (P8) AND THE CONTROL

New file tests/test_g9live_owner_lock.py. Throwaway homes via NORD_HOME, a parent-prepared lake (bind 'ii.xor' and 'ii.twin', close the
parent), children spawned like the child of test_final_retention_is_refused_in_a_fresh_process (sys.executable -B -X gil=0 -X utf8 -c,
NORD_PERSIST=1, a bounded wait, SNDL_R2_CHILD_DEADLINE_NS). Coordination is FILES, no sleeps. C6: children BOOT SEQUENTIALLY: child 1
boots (a persist Brain boots BinLog), writes <name>.booted, and child 2 starts only after that file exists, because two simultaneous
BinLog constructions on one lake are the _repair_torn_tail window (C1) and could show one row on base (a false green) or a TORN refusal.
After both booted: each child runs the real adapter.read_retention(pid, meter=frozen) with a proxy around the lent handle whose
record_event writes <name>.ready, polls (bounded 30 s) for the peer's .ready, then delegates. So both lends and both absent-checks precede
both writes; the first lend wins; the holder cannot release before its write. Results go to <name>.result.
(a) test_two_processes_cannot_both_spend_the_final_read. Parent folds the lake with a plain GoalStore. EXACT counts (C6): on base exactly 2
    retention_final rows for the key; on the mechanism exactly 1 row AND exactly one child refused by name. RED on base: two rows.
(b) test_the_losing_process_is_refused_by_name. From (a): exactly one child ends G9_OWNER_LOCK_HELD (RuntimeError, not LedgerError), the
    other accepted. Companion: the loser's handle.events() shows the winner's row once the winner has written. RED on base: no such name.
(c) test_the_lock_is_released_on_close. A parent Brain lends and holds; a child lends and its record_event is refused (RED on base: it
    succeeds); the parent closes; a second child polls (C4) and writes successfully (green on base: the leak guard).
(d) test_the_lock_is_released_when_the_holder_is_killed. A child lends and signals <name>.held; a sibling child is refused while it lives
    (RED on base); parent Popen.kill() and wait(); a new lender, polling, acquires and writes (leak guard); the empty .owner.lock file still exists.
(e) test_the_same_losing_brain_acquires_after_the_holder_closes (B3, the retry). ONE child Brain: its first record_event is refused
    G9_OWNER_LOCK_HELD (holder is the parent Brain); the parent then closes (file signal); the SAME child Brain calls lend again, polling,
    and writes under a different key or winner; that write succeeds. RED on base for the first half (no refusal); RED under the "no retry"
    mutant for the second half. This is what proves "retries on every lend while not held".
(f) test_a_loser_brain_stays_refused_when_a_sibling_brain_acquires (B2(ii)), in ONE process, no child: the test takes its foreign-holder handle through a TEST-LOCAL
    helper in tests/test_g9live_owner_lock.py (msvcrt.locking LK_NBLCK on nt, fcntl.flock elsewhere, on a file opened "a+", plus its own unlock), which
    exists on base (N-A option (i)); commit 1 therefore names NO binlog.lock_one, acquire_owner or release_owner anywhere (checked in section 10), and the helper
    is reused by (g). The raw handle is the stand-in foreign holder; Brain B1 lends and its door refuses; the raw handle is released through the helper (unlock then close) and the test POLLS (10 s at 50 ms, C4) until a sibling can lock the path (a close without
    unlock lags on nt); sibling Brain B2 in the same process lends and acquires; B1's door STILL refuses (per-Brain flag), and B2's writes. RED on base for the stated reason (the door WRITES: base has no refusal at all; the helper exists, so it is not an import error). Mutant: flag read from the registry per path turns B1's door green and the test red. Both Brains close in finally.
(g) test_close_waits_for_an_in_flight_door (B1, REQUIRED in commit 3; built in-process): (1) a proxy on that Brain's owner store append_event blocks on a
    threading.Barrier AFTER writer_ok has passed; (2) thread 2 calls brain.close(); (3) the test asserts the test-local raw-holder helper still CANNOT lock the
    path while the door is parked; (4) the test releases the barrier and asserts the raw holder then acquires (poll, C4). Mutant "release without taking
    _r2_lock" turns step 3 red. It cannot sit in commit 1 as red-on-base for the lock reason alone; it lands in commit 3 with the mechanism and its red is
    the mutant (declared, not "red on base"); on base the step-3 assertion holds trivially because no lock exists, so (g) is a mutant-red, not a base-red.
CONTROL (not the method): test_the_control_with_the_os_lock_neutered_shows_the_duplicate: test (a) again with the children replacing
snn_data_lake.substrate.binlog.lock_one by a stub that calls the REAL lock_one on a per-child UNIQUE path (<lock path>.<pid>.ctl) and returns that real handle
(N-B, the cleaner ablation: the registry, its size-0 check and the LK_UNLCK in release_owner all run for real; only the cross-process arbitration is removed,
because the two children now lock different files). C7: the registry, being in binlog.py, looks lock_one up as a module global at call time, so the patch bites;
the target name is asserted, and each child asserts its stub WAS CALLED (a counter) so an inert patch reds the control itself. It must show exactly 2 rows: the registry
and barrier intact, only the OS arbitration removed (an ablation, not the method itself).
Release mutants the builder runs once, recorded in the commit message: skipping the registry release in close turns (c) and (e) red;
skipping the retry in lend turns (e) red; skipping the B4 closed check is pinned by a small in-process test
test_lend_after_close_never_acquires (red on a mutant, green on the design); skipping the finally turns a flush-raises test red
(test_close_releases_even_when_a_flush_raises, in-process, monkeypatching _flush_growth to raise).
Neither (c) nor (d) is red on base for its release half; each is red on base for its held half (declared).

## 8. WHAT THIS ROW DOES NOT CLOSE (PLAIN LIST, C1 REWORDED)

- BinLog tail truncation (C1, ONE file): GoalStore(knowledge_path(), owner=True) goes through home._log, which constructs BinLog; _log also
  rebuilds a BinLog whenever the cached instance is stale (every foreign append), and BinLog.__init__ calls _repair_torn_tail, whose scan,
  getsize, truncate(valid) sequence is a check-then-act window: a COMPLETE frame another process appends in that window is truncated away.
  Every persist Brain boot and every stale rebuild in ANY process (the loser's own boot and episode writes included) can erase a holder's
  durable retention_final row; a later lender could then find the key absent and consume again (two consumptions). Pre-existing, disclosed by
  the commission section 2, not widened here. This row is closed against a second handle writer's APPEND, NOT against a second process's
  BinLog construction or stale-cache rebuild. (r1's "episode, state and fact streams, and the goal stream for non-owner constructors" mis-scoped
  this and "non-owner" is dropped.)
- Writers that never lend: any Ledger(path) or GoalStore(path) built directly (sleep_mask_apply, feed_readout, tools), and Brain._g9_apply_source /
  the reconciler writing other kinds through _g9_store, take no lock; the review grep found no other retention_final writer in src.
- Two Brains in one process (Q3): both write.
- A same-key duplicate through any door that does not go through the handle; T2 must route its doors through the owner (T2's design).
- A loser's spent judgment (section 3) and a loser that only retries at its next lend.
- N3: a hardlinked lake under two homes has two different .owner.lock files: no arbitration (home.require_isolated_home covers this only under test).
- FORK (review answer 3), FAIL-OPEN, no longer "not verified": a POSIX forked child shares the open file description, so the flock stays held while
  the child lives even after the parent closes, and the child inherits a copy of the registry and the per-Brain flag, so BOTH processes believe
  they may write. DECLINED mitigation: os.register_at_fork clearing the registry and flags in the child (the daemon does not fork a Brain; ponytail).
  The disclosure is the fix.
- Network shares: flock/msvcrt may not arbitrate; not verified.
- The seek(0) hazard of the daemon's own locks (section 1). For THIS lock the consequence is: once the lock file is non-empty (an operator or a tool wrote
  into it), every later lender in every process is read-only (the size-0 check refuses), so the goal writer slot is lost until the file is emptied.

## 9. P3 AND REGISTRATION

Live callers: binlog.lock_one (learn_daemon._acquire_singleton and binlog.acquire_owner); acquire_owner (Brain.lend_goal_handle);
release_owner (Brain.close's finally); writer_ok (both GoalHandle doors); the named refusal (every loser's door); _close_steps (close). No module
is added or removed: binlog, goal_handle and learn_daemon are already in snn_data_lake/__init__.py, so run_selfchecks, REGIONS, and the pins in
tests/test_g8_move_gate.py and tests/test_grower.py do not move. (If a module is added after all, REGIONS and those two pins move and the commit says so.)
Self-checks (O-2, corrected): substrate/binlog.py DOES define main() (line ~621, with an if __name__ == "__main__" guard) and run_selfchecks.py lists
"substrate.binlog" (line ~460), so the battery runs it. The registry need not join it (its module globals are merely defined there, harmless); the registry's checks
live in the new test file. The BUILDER must confirm that binlog.main and its self-check pass unchanged after commit 2 and after commit 3 (a gate line in each commit message).
goal_handle/learn_daemon facts: learn_daemon does not import binlog today (grep), so commit 2 adds one engine -> substrate import; no gate polices it; goal_handle.main() passes lambda: True and
adds a line that the doors refuse by name when writer_ok is False. N5: the registry assertions (two tokens on one path share one OS handle; release of one
leaves the other held; a non-holder's flag stays False; double release is a no-op) are in test (f) and a small registry unit test in the new file.
substrate/home.py and the five brainstem files are untouched. Import direction: engine -> substrate and growth -> substrate only; msvcrt and fcntl are stdlib
(review: no import-direction, manifest, dormancy or p6 gate reds; no test pins binlog's function inventory).

## 10. COMMIT PLAN (one change per commit, reds first)

1. tests/test_g9live_owner_lock.py: tests (a) through (f), the test-local raw-holder helper, all red on base for the stated reasons (the lock-held halves; (f) because
   the door writes). Commit 1 names NO binlog.lock_one, acquire_owner or release_owner (the control, the registry unit tests, (g)'s mutant and the lend-after-close
   and flush-raises tests need the mechanism and land in commit 3); test-only commit. Check by grep before committing: none of those three names occurs in the file.
2. Verbatim move, behaviour-preserving: substrate/binlog.py gains lock_one (body byte-for-byte equal to _lock_one); engine/learn_daemon.py imports it and
   _lock_one is deleted, call sites renamed. Files: substrate/binlog.py, engine/learn_daemon.py. Gate: learn_daemon.main() self-check (g),
   tests/test_learn_daemon_telemetry_home.py, and the commit-1 reds unchanged.
3. The mechanism, one change: substrate/binlog.py (acquire_owner, release_owner, mutex, size-0 check, unlock, reasons); growth/goal_handle.py
   (writer_ok third argument, both doors, named refusal, main() line); engine/brain.py (record _g9_lock_path in _r2_boot, per-Brain token, lend acquires
   or retries and never after _closed, close split into _close_steps with the finally release under _r2_lock); tests/test_g9live_handle.py (the one
   construction passes lambda: True; one writer_ok refusal case); tests/test_g9live_owner_lock.py (the ablation control, (g) REQUIRED, the lend-after-close, the
   flush-raises and registry unit tests; binlog.main confirmed passing). Commit-1 reds go green; tests/test_g9live_owner_store.py unedited and green (it builds GoalStore directly, so
   no Brain, handle or lock exists there: RED 7 and the cursor pin cannot see the change; the row adds no BinLog constructor).
   If a reviewer prefers, split brain.py wiring from the registry (registry + its unit tests first, wiring second); the row's reds need both.
4. Docs: DESIGN-G9-LIVE-HOME.r7 section 5 line "O_EXCL, PID-recorded" and section 8 step 9 corrected to the OS lock with the disclosed departure; the
   two-writers residual restated as "closed against a second handle writer's APPEND; NOT closed against a second process's BinLog construction or stale-cache
   rebuild, which can truncate the holder's frame" (C1) -- never "closed for handle writers".

## OPEN QUESTIONS FOR THE OWNER (ONLY REAL ONES)

1. Confirm the departure: OS byte lock, no PID anywhere (so no holder attribution, and fork is fail-open), instead of the commissioned O_EXCL + PID file.
2. Accept that a refused loser stays read-only until its next lend, and that its judgment is spent (a lend-time refusal would break reads, which Q4 forbids).

## CLAIMS NOT VERIFIED IN CODE

- All platform semantics (msvcrt per-handle conflict and LK_NBLCK, release latency after close/TerminateProcess, flock per open file description, PEP 446
  inheritance, fork sharing): platform knowledge, not run (running is forbidden).
- That a child can run the real adapter with a parent-prepared lake within the pool time budget (template exists: test_final_retention_is_refused_in_a_fresh_process).
- That binlog.main passes after commits 2 and 3 (it exists; the builder confirms); whether any test pins binlog's function inventory (the review says none).
- LK_UNLCK on a never-locked region on Windows, and fstat st_size of NUL (the ablation no longer depends on either).
- All paths of _flush_prototypes (so the finally is required regardless); that a persist Brain's boot appends to the lake (affects how often the C1 window opens).
- That the test_g9_growth_adapter restart children never lend (read to their first lines only).
- That realpath on a Windows junction collapses as intended in these tests.

## FOLD TABLE (finding | verdict | where)

| Finding | Verdict | Where |
|---|---|---|
| B1 release under _r2_lock in close | FOLDED (claim verified: Brain.close takes no lock) | section 2 B1 ORDERING; red (g); commit 3 |
| B2 writer_ok per-Brain flag | FOLDED | section 2 B2 SEMANTICS; red (f); section 0 line 7 |
| B3 retry has no red | FOLDED | red (e); section 7 mutants |
| B4 lend after close re-acquires | FOLDED (verified: close returns early on _closed) | section 2 B4 RULE; test_lend_after_close_never_acquires |
| C1 truncation scope, commit-4 overclaim | FOLDED | section 8 first bullet; commit 4 wording; "non-owner" dropped |
| C2 release in finally | FOLDED | section 2 C2; test_close_releases_even_when_a_flush_raises |
| C3 mutex across lock_one, idempotent tokens | FOLDED | section 2 REGISTRY |
| C4 LK_UNLCK before close; bounded polls | FOLDED (unlock in release_owner, not lock_one) | section 2 REGISTRY; section 6; reds (c)(d)(e) |
| C5 seek(0) vs size-0 assert | FOLDED as size-0 assert in the registry; seek(0) DECLINED (no change to lock_one, no extra commit; daemon hazard disclosed) | section 1 C5 DECISION; section 8 last bullet |
| C6 sequential boots, exact counts | FOLDED | section 7 preamble, (a) |
| C7 patch target and inert-patch guard | FOLDED (registry in binlog.py looks lock_one up as a module global; counter assertion) | section 7 CONTROL |
| C8 path from the opened store; realpath key | FOLDED (claim verified: GoalStore._bin = _log(path), BinLog.path, catch_up reads _bin.path); private read at one site, no GoalStore edit | section 2 FILE |
| C9 test_g9_growth_adapter child does lend | FOLDED (REFUTED my r1 text; verified: the child of test_final_retention_is_refused_in_a_fresh_process calls read_retention with a meter) | section 5 |
| N1 open() OSError | FOLDED (acquire catches, loser is read-only with a reason; lend never raises) | section 2 N1; section 3 |
| N2 Windows tmp-home cleanup | FOLDED as test discipline (close in finally) | section 5 N2 |
| N3 hardlinked lake | FOLDED | section 8 |
| N4 brain.py ceiling | DECLINED to restructure; close() split into _close_steps keeps the diff small | section 2 C2 |
| N5 selfcheck covers per-Brain flag | FOLDED (test (f) and a registry unit test; goal_handle.main() line) | section 9 |
| Answer 5 P2 note: registry placement | DECIDED: registry beside lock_one in substrate/binlog.py; goal_handle docstring stays true | section 0 line 3; section 2 REGISTRY |
| Answer 3: fork fail-open | FOLDED as fail-OPEN disclosure; register_at_fork mitigation DECLINED | section 8 FORK |
| Answer 9: departure attribution loss | FOLDED into owner question 1 and section 1 | section 1; open questions |
| ROUND 2 (CONFIRM1) | | |
| N-A (f) red for the wrong reason on base | FOLDED, option (i): a test-local raw-lock helper that exists on base; commit 1 names no binlog.lock_one / acquire_owner / release_owner (verified: only (f) did) | section 7 (f); section 10 commit 1 |
| N-B devnull stub vs LK_UNLCK | FOLDED: the cleaner ablation (a REAL lock_one handle on a per-child unique path) AND release_owner never raises (unlock OSError recorded, close and key delete still run) | section 7 CONTROL; section 2 B1 ORDERING and REGISTRY |
| O-1 red (g) optional | FOLDED: REQUIRED in commit 3, built in-process as the reviewer describes; honest label: a mutant-red, not a base-red | section 7 (g); section 10 commit 3 |
| O-2 binlog has a main() | FOLDED (verified: substrate/binlog.py main ~621 and run_selfchecks lists substrate.binlog ~460; r2 text was wrong); builder confirms it passes after commits 2 and 3 | section 9; section 10 |
| B1 note: atexit close blocks behind a parked daemon thread | FOLDED | section 2 B1 ORDERING |
| C4 note: poll in (f)'s raw-holder release | FOLDED | section 7 (f) |
| C5 note: "goal writer slot lost until the file is emptied" | FOLDED | section 8 last bullet |
| C8 note: record _g9_lock_path after a successful build, read with getattr | FOLDED (verified: _r2_boot has one call site, Brain.__init__) | section 2 FILE |
| Answer 9 wording nit ("no OS tool lists lockers") | FOLDED | section 1 |
| Answer 5 note: learn_daemon gains an engine -> substrate import | FOLDED (verified: learn_daemon imports no binlog today; no gate polices it) | section 9 |
