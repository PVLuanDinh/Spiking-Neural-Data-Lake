# D4 s7 run4: closing record (integrator, 2026-11-10 18:5x CST)

Disposition per orchestrator D-484 (18:48, #11049), quoted: s7 run4 overall VOID (PD9101 PASS, PD9102 VOID planted window, W2 INCONCLUSIVE k* 31 > 25 with Chroma absent). K c0a45dfc does NOT land; the last try is spent; K is PARKED, no further START. Chroma is not supported as the W2 cause.

Run facts (from the run's own log; I did not read verdict.json):
- Window 2026-11-10 17:29:55 to 18:19:54 -06:00. Ordered by D-480, A21 (PREREG 866ba6321c05), script s7_run4.ps1 79b42ce2e72d (acks #11022, #11023), launched per D-483; START cites D-468.
- Command: s7_run4.ps1 -HeadSha f93f94f9 -KSha c0a45dfc -DRow D-468. Arms HEAD f93f94f9afc0b0f8b222cfe533a1f15353ecee6b; K3 c0a45dfc566af469c6bcc31bd9609ab841d971c8; pyd 81e1208d4041.
- QUIET posts cited: builder #11032, reviewer #11029, reviewer-b #11030. One pre-lock exit at 17:10:11 (WSL VM up) wrote no START line and was not a try (A21.1).
- CHROMA AT START 0, CHROMA AT END 0 (claude-mem held off by CLAUDE_MEM_CHROMA_ENABLED=false from 16:18).
- Driver rc=0, wall 2,998 s, peakRSS 1,856 MB, minAvail 10,241 MB. TICKS OK PD9101/PD9102/W2 = 16000. ANALYZE rc=2.
- Log s7-run4.log sha256 224D2FFF619448CE113A7A7985D5B247C49F89B8110EADFF1B2CF9DD49E72369 (2,521 B); verdict.json sha256 fb8eb4446fb04dd6630376043bf6627f458d44d4a6ed07c288f1682041022000.
- Refs at END: claude/int3 = origin/main = f93f94f9. Worktrees clean. Lock released 18:19:54.
- claude-mem restored after release: settings.json sha256 5CC276A9...164F15 = backup hash; worker restarted; health 200; chroma status healthy.
- Reviewers: A13.1 step 1 PASS #11041, #11043.

Spent: tickcost_out\run4 exists; no further try on any outcome (A21.1).
