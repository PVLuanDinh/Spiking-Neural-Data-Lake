VERDICT: CONFIRM (0 blocking). Reviewer B, riw.py sha256 30852e1aac03 against REVIEW-B-RIW-r1-a3-harness.md. Read-only.

1. Blocking item 1, resolved. LEAK is now built on the IDENTITY map rather than on POOL, so the pool's gain cannot
   enter it, and no pool is built for selfcheck.
   One advisory remains. At (700, 256), IDENTITY loses input, so RS(LEAK) - RS(INPUT-ONLY) equals the leak gain minus
   that loss. The error is conservative, so a fire is still valid, but a single amp may not fire in that cell. Fix:
   either score the stub as RS(LEAK) - RS(IDENTITY), or calibrate amp per cell on seed 9599 and record each value.
2. VOID, resolved. `record_rates` is switched on only for the scoring pass.
3. Asserts, resolved. No `assert` statement is left in riw.py. The split check has an explicit twin, the norm pin is
   an explicit check, and the default-identity check raises explicitly.
4. Provenance, resolved. The output now records the sha256 of riw.py, conf_rs5.py, agn.py and the prereg, plus
   crc32(R).
5. Pilot means, resolved. Selfcheck no longer runs POOL and writes no arm RS, only the stub gains.
6. Sampling error of c, resolved. A dev run now records a second draw of c (`s_cfit2`).
