# R2/T103 seed 15000 on a Windows machine (2026-12-07)

- Code: PR 55 `a92ccd42` (clean; src/snn_data_lake/instruments/replay_hydration.py blob cc473d0a), base
  `e1b3ae3c` (clean, no native/), both detached worktrees with core.autocrlf=false.
- Platform key: win32 | native 4e4763cb616e (the f37dd1bf build; native/ and pyproject.toml are
  byte-identical between f37dd1bf and a92ccd42) | blas scipy-openblas 0.3.33.112.0. CPython 3.14.6
  free-threaded. The base tree's src never imports the _native extension; no pyd was placed there.
- Commands (from the a92ccd42 root, PYTHONPATH=src):
  `python specs/022-unified-brain-arc/evidence/r2-dev-1206/r2_resumable_campaign.py <OUT> --seeds 15000 --base-src <e1b3ae3c>/src`
  then the same with `--read`. Both exit 0. Job r2 604.1 s, job base 41.3 s.
- Read: verdict PASS (R2-c1..c4, c6..c8, FAILWRITE PASS; all reds and planted arms true). The reader
  prints its label as "R2 dev campaign (cloud platform): PASS"; the string is the script's fixed text,
  and this run was on the Windows machine above, not the cloud.
- Run under HEAVY-RUN.lock (05:33:29 to 05:44:16 local). Nothing touched the live brain or the lake.
