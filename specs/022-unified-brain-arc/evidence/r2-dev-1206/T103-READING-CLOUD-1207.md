# T103 (R2) combined reading, cloud platform, 2026-12-07

T103 MET, cloud platform (P1-P3, 24 seeds), done (cloud key, same platform). Not a live-brain claim: that needs the
machine counted run.

DATED 2026-12-07 ~23:15Z (PR 59 trace, A+B): perception tier of every counted block = synthetic "stdlib" (no e-prop
checkpoint in the cloud checkout; packs present but unused without one). The owed machine counted run records its tier
and asset shas on every row (built on PR 55 after these blocks) and is NOT a replication of this run unless tiers and
shas match. R2-c7 scope = same platform (glibc vs UCRT).

Each criterion is read only from the block that OWED-RECONCILE-1206.md section 7 assigns it (pinned PART_BARS), by
t103_aggregate.py (red: tests/test_r2_t103_aggregate.py); output t103-aggregate-cloud.json.

| Criterion | Owning block(s) | Result |
|---|---|---|
| R2-c1 | P1 (15010-15017) | PASS |
| R2-c2 | P1 | PASS |
| R2-c3 | P1 and P2 (the blocks that ran its reds) | PASS in both |
| R2-c4 | P1 | PASS |
| R2-c6 | P2 (15030-15037) | PASS (B, K3, K3_phase, K4 every seed; K3 split night/rest true) |
| R2-c7 (equality on the same platform) | P3 (15050-15057) | PASS (K1g and K1g_planted every seed) |
| R2-c8 | P1 and P2 | PASS in both |
| FAILWRITE | P1 | PASS |

P3's tallies O_bout, CTXREAD, SLEEPDIGEST, BOUTDIGEST and BOUTPROGRESS: not run in this block (counted-P3-cloud/
NOT-APPLICABLE.json; verdict.json left as written). No INVALID, incomplete or reserve seed in any block; every block read
once after its resume byte check; no reruns. Pins a92ccd42 / cc473d0a / base e1b3ae3c. Records: counted-P1-cloud,
counted-P2-cloud, counted-P3-cloud. Cloud K1g bytes are cloud evidence; the owner's machine has its own bytes, each exact
within its platform (seed 15000 check: criteria hold on two perception tiers on 1 seed, BYTE-DIFF-1207.md and its
dated correction).

Owed beside it, not blockers: machine counted run before any live-brain claim; prototype-recruitment journaling (design
r1, built on PR 55) before the first live restart; the row "R2 seed 15000 cross-platform divergence: refit not
implicated (trace f3bedaee); sources = libm exp + perception tier"; the driver --read label fix (done f1dfa479).
