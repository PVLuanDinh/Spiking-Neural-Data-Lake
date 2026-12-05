# Battery owed: F32 posed reservoir fork (claude/f32-posed-fork-1205, stacked on landing c4e693c0)

Owner 2026-12-05 08:18Z: build now, one final battery at the end. See also the landing branch's
docs/handoff/BATTERY-OWED-steps-6-8.md.

| part | commit | ran at build | owed |
|---|---|---|---|
| carried-vs-reset probe (rule, then result) | a292a585, 92af39d4 | the probe itself (controls C1-C4 held) | none (research script) |
| posed episodes read a reset fork of THE reservoir | c3160c94 | test_g9_posed_actor, test_taught_problems_home, test_g9live_handle, test_g9_growth_adapter (70 passed); both new reds fail on base | full battery; run_selfchecks (brain.py boot order changed: reservoir built before _r2_boot when persisting); test_grower five-arm T0; replay_hydration instrument |
