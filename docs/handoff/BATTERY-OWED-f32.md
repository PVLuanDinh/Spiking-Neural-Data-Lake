# Battery owed: F32 posed reservoir fork (claude/f32-posed-fork-1205, stacked on landing c4e693c0)

Owner 2026-12-05 08:18Z: build now, one final battery at the end. See also the landing branch's
docs/handoff/BATTERY-OWED-steps-6-8.md.

| part | commit | ran at build | owed |
|---|---|---|---|
| carried-vs-reset probe (rule, then result) | a292a585, 92af39d4 | the probe itself (controls C1-C4 held) | none (research script) |
| posed episodes read a reset fork of THE reservoir | c3160c94 | test_g9_posed_actor, test_taught_problems_home, test_g9live_handle, test_g9_growth_adapter (70 passed); both new reds fail on base | full battery; run_selfchecks (brain.py boot order changed: reservoir built before _r2_boot when persisting); test_grower five-arm T0; replay_hydration instrument |
| a fork zeroes the percept count | 55969ac4 | the same four files (70 passed); the new fingerprint assertion fails with the src change stashed | full battery |
| addendum 1 rule, then result (dev seeds 9060-9070) | 4878ffcd, dc3d7394 | the probe itself (controls C1-C5 held) | none (research script); addendum 2 in the probe header corrects dc3d7394's subject line |
| the posed door's own factory pool retired | 760d40c8 | the same four files (71 passed); posed_problem self-check OK; the pool-construction counter and its control | full battery; run_selfchecks; every caller below re-run |

## Posed-door retirement: callers outside this branch (recorded as reported, not re-verified here)

- `tests/test_engine_generation.py::test_posed_door_smoke_save_and_fresh_process_restore_test_only` (G5 thread,
  PR 40, head bcce4645). TEST-ONLY (reviewers A+B, 2026-12-05). Calls `CanonicalGrowthAdapter.for_brain` through
  `tests/test_g9_growth_adapter.py`'s `_bind` / `_batch` on exposed seed 9900, then checks a posed actor's save
  and fresh-process restore through `instruments/engine_generation.py`. No number kept, no pilot, no registered
  seed, no claim. EXPIRES at one-grower T6 or 2026-12-31, whichever is first (the test fails itself after that
  date). Retirement deletes this test; it needs no port.
| multi-problem port design note | (this commit) | the four doc gates (p4c, citation, doc command, null scale) | none (docs only) |
| join probe record | d748b263 | the four doc gates | none (docs only) |

Owed when stacked on PR 23: `PosedActor.retired` must pass `self.reader.reservoir_of` to the staged actor (trial merge red, fixed in scratch, 52 passed).
| carrier item 3, same-width leg: the carrier names structure, not running pool state | (this commit) | the four posed files (72 passed); the new test failed before the src change | full battery; run_selfchecks; the width leg waits for the readout widening law; the resume is counted in the carrier but not yet journaled as a lake row or shown in the boot report |
- Fold D+C on b27f2764 (posed fork refuses a non window-0 carried or lesioned pool, G9_POSED_POOL_FORM; percept count zeroed at the event reset). Ran: two reds failed first, then the posed and g9 group files. Owed: full battery, run_selfchecks.
- Fold C+D on b27f2764 (re-read owed record with old and new digests in the carrier, one boot stderr line per resumed actor; v1 refused, scan recorded in posed_problem.py). Ran: red first, then the posed and g9 group files. Owed: full battery, run_selfchecks, a real-restart red for the boot line (untested), the lake row for a resume, the code that clears the mark (PR 23's retention read).
- Carrier item 1 (a saved posed carrier restore refuses is refused by name and alone; carrier kept, G9_ACTOR_REFUSED at the door). Ran: red failed on db699cc2, then the eight posed and g9 group files (exit 0). Owed: full battery, run_selfchecks, a real-restart red, the C+D folds (context validation, displaced context saved, persisted counts), re-solve.
- Fold C+D on 22351a0f (refused actor: chat context validated against birth records or withdrawn; displaced context, skip counts and ids in a ledger beside the carrier). Ran: two reds failed on 22351a0f, then the posed and g9 group files plus R2 replay hydration. Owed: full battery, run_selfchecks, a real-restart (new process) red, re-solve, the older-build read of a ledger checkpoint.
- Restart condition 1 (reviewer D): new-process red for a resumed actor (state + boot line). Ran: the test alone (passes; test-only commit). Owed: full battery.
- Second fold C+D on b86631ef (any restore failure refuses one carrier; refused unit ids held from birth records and refused at live admission; this boot's ledger written even when no event replays; a carrier back after a refusal is named; rollback refusals reported; door-contract comment at the event reset). Ran: three reds failed on b86631ef, then the posed and g9 group files plus R2 replay hydration. Owed: full battery, run_selfchecks, a red for the mid-session rollback line (untested), a file damage that reaches a plain error (the red injects one), re-solve.
- Reviewer C's catch rule on 0bad1774 (MemoryError and OSError re-raised; two or more carriers all failing with a non-posed error close the latch and write no ledger; D's sentence on a code fault followed by missed events). Ran: red failed on 0bad1774, three restore tests pass. Owed: full battery, the group files (run with item 2), a red for refusals through a rollback, the malformed-ledger row (owed, dated 2026-12-05: closes the whole latch, names the ledger, rewrites no carrier), re-solve.
