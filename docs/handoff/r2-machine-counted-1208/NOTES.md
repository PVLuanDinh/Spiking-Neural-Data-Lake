# R2 / T103 machine counted run, win32, real tier eprop-snn (2026-12-08)
Tree cd5745e11 (a92ccd42 + instrument 7b8f5def). Run 07:38-08:29 Chicago under HEAVY-RUN.lock, 4 drivers per block.
Reads: P1 PASS. P2 RED. P3 NOT MET. Aggregate refused to run (P3 has an INVALID seed), as designed.
- P2 RED = R2-c3: on seed 15043 the O_cursor neuter changed nothing (attribution empty, O_rw empty too), so the red did not fire on that seed. The other 7 seeds fired. P2 red_fires_on_no_seed is empty.
- P3 NOT MET: seed 15061 R2-c7 positive_control false, so the seed is INVALID; the other 7 are clean (c7 ok).
Disclosure: every verdict.json stamp says "platform": "cloud" although the host is Windows 11 (driver stamp labels it cloud; system field reads Windows-11). Models were read from the main checkout models dir; asset shas match preflight.
rows.jsonl (162 MB per block) is kept out of git.
