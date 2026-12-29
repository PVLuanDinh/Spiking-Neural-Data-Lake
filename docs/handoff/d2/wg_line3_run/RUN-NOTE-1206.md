# D3 line 3 run note (2026-12-06, Windows)

- Step 1 recorder: PR 49 recorder 7dde3479f094, src worktree at f37dd1bf (git_dirty false), _native 4e4763cb616e,
  source = official G10 copy of the live home (daemon not running; live stamp did not move). 22,400 percepts,
  45,332 brain ticks, 8,369 s wall (cap 180 min). reds "1-5 held", short false, boot._r2_fault None.
  percepts_sha256 8b3a822bc755... percepts.npy stays on the machine.
- Step 2: worktree git rev-parse HEAD = 6826615edef6a9027d90c90758d6da149791c1a2 (core.autocrlf=false,
  porcelain clean). wg_line3 5f7edbb6140a, reader 2cbd63b25e38, no --src.
- _native reuse: `git diff --stat f37dd1bf 6826615e -- native/ pyproject.toml` printed empty; same
  4e4763cb616e pyd copied in (the checkout hook's 918dabe93a8c pyd moved aside).
- 62 seeds 49988-50049 over 4 workers (interleaved), all exit 0, empty stderr; reader exit 0.
- Both runs held HEAVY-RUN.lock taken properly (audit: 16:32:56-18:54:52 and 18:55:13-20:04:06 local).
- Live brain_lake.bin sha256 after both runs: 695d01cfd0f3... unchanged; mtime 2026-10-15.
- Disclosure: my step-2 start guard tested a top-level `_r2_fault` key, which the record does not have, so
  that one guard was vacuous. The real field `boot._r2_fault` is "None" (no fault); reds/short guards were real.
