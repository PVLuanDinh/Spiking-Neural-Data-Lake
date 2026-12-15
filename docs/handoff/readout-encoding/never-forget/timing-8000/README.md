# Timing check, seed 8000 (exposed dev seed), 2026-12-11. Reads no bar.

Restricted run: all 9 arms, P1 = ac1d only, P2 = c1d, ii.xor, i.S1C0, both label conditions. 3 processes on the cloud
box (4 cores). The reader refuses these rows (`restricted`). Per-arm wall is in the logs: OFF arms 12-19 s, backstop-ON
arms 49-68 s. The fresh stage (22 teach-to-stable runs) takes about 11 s per arm.

Estimate for one full seed (P1 set about 2, so 40 pairs + 2 shams per arm): OFF arms about 1 min each, backstop-ON
arms about 5-6 min each. That is about 27 min per seed on one process; 24 seeds about 11 h on one process, about 3-4 h
at 4 processes. Cloud figures; the PC is expected to be faster.

Build sanity seen while checking the rows (dev seed, no bar, disclosed):
- ANCHOR-DEF loses ac1d on shared labels through the driver.
- The backstop refuses events (ANCHOR-DEF-BS: 1,141 of 1,280 on c1d shared).
- **No P2 reached STABLE in any of these pairs, including ANCHOR-NONE.** The incumbent does not solve c1d, ii.xor or
  i.S1C0. So bar (ii)'s opportunities come only from P2s that ANCHOR-NONE learns after P1. On seeds like 8000 that is
  ac1d <-> i.S0C0, so at most about 2 per condition per seed.
