# D4 s7 run2: closing record (integrator, 2026-11-10 10:5x CST)

Disposition per orchestrator D-470 (10:54, #10885), quoted: s7 run2 = overall VOID; PD9101 PASS, PD9102 PASS, W2 INCONCLUSIVE-BY-INSTRUMENT (k* 29 > 25). A7.6 applies as frozen: K c0a45dfc NOT landed in ARC7. No K ff, no compose gate on K3, no push. No third try is ruled; that choice is with the owner.

Run facts (from the run's own log; I did not interpret verdict.json):
- Window: 2026-11-10 09:36:16 to 10:29:32 -06:00, D-468, owner go via orchestrator #10868.
- Command: s7_run2.ps1 -HeadSha f93f94f9 -KSha c0a45dfc -DRow D-468. Script sha256 9247070d6804d5f92fb5e23cce3e340262d892c3fc98517cb389cba055611555; PREREG 5f828767d069; heavylock.ps1 352c147391fd.
- HEAD arm f93f94f9afc0b0f8b222cfe533a1f15353ecee6b; D4 arm K3 c0a45dfc566af469c6bcc31bd9609ab841d971c8; pyd 81e1208d4041.
- Driver rc=0, wall 3,195 s, peakRSS 1,856 MB, minAvail 10,493 MB. TICKS OK: PD9101, PD9102, W2 = 16000.
- Log s7-run2.log sha256 FD3986C38DAF4E4B1C13E03E8EF6E61A9B336F742B6074C751F178F0BFF268FE.
- verdict.json sha256 22950d5409444e8b9b3a96f82ae92b3a98bdbef79375107c5950d29f3c1d0e24 (analyzer rc=2).
- Refs at END: claude/int3 = origin/main = f93f94f9. Lock released 10:29:32.
- Reviewers: A13.1 step 1 PASS, #10879 (reviewer-b), #10880 (reviewer).

Spent try: tickcost_out\run2 exists (A15.4). Nothing re-runs on the same pins without a new ruling.
