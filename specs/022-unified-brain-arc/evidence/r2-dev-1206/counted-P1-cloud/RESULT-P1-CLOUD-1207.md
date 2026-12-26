# R2/T103 counted block P1, seeds 15010-15017, platform: cloud

Verdict: PASS. P1's lines R2-c1, R2-c2, R2-c3, R2-c4, R2-c8 and FAILWRITE all PASS on all 8 seeds; no INVALID or
incomplete seed, no halt, no reserve seed used; every red and planted kind fires. R2-c6 and R2-c7 are not P1's lines.
Read ONCE, after all 16 jobs had rows and after the resume byte check.

Pins: tree a92ccd42 (unchanged, clean worktree), instrument blob cc473d0a, base e1b3ae3c, R2_CONFIRMATORY_GO=P1.
Platform: cloud (Linux x86_64, Python 3.14.6, numpy 2.5.5, OpenBLAS 0.3.34, 4 CPUs); every row carries this key, and it
is the authority. The --read label in verdict.json says "dev, cloud platform": hard-coded in the pinned driver (A+B ruling
11:47Z: label fix after P3); the part is P1 (verdict.json "part").

Rules (A+B 11:30Z): partial seed reruns whole, completed seed never rerun, nothing read until all seeds finished, resume
byte check before the read (15010 base re-run, byte identical; resume-check.out), every rerun listed: none (no job was
killed or rerun in the counted launch; job times 32-727 s).
Disclosure: a first launch at 11:47Z was voided after about one minute, before any row, because python -I loaded the
instrument from a working checkout with uncommitted brain.py edits (stamp ff89c35d); its logs are in voided-launch-1147/
and nothing from it was read.

Rows: 16, sha256 be0dc32f846b740bf7a8b9acb2601dd8d4564fb0ea079906cf56ca29262524a5, gzipped in the project files folder at r2/counted-P1-cloud/rows.jsonl.gz.
Every replay and restore claim here is a same-platform claim (cloud). A live-restart claim may not lean on this block
alone: only on blocks run on the owner's machine or on "15000 check: criteria platform-invariant on 1 seed".

## Reviewer checks folded (A and B confirmed P1, 2026-12-07 12:16Z)

Criteria coverage (A1). R2-c6 and R2-c7 belong to P2 and P3 by design, not to P1: OWED-RECONCILE-1206.md section 7
(pre-data, 2026-12-06) assigns P1 "R2-c1..c4, R2-c8, FAILWRITE", P2 "R2-c6" and P3 "R2-c7", and the pinned instrument
encodes the same split in `PART_BARS` (replay_hydration.py at a92ccd42; a part's verdict joins only its own lines, which
is why verdict.json prints "not P1's verdict" for c6 and c7). Dev runs judge every line at once; counted parts do not.
P2 (15030-15037) and P3 (15050-15057) carry c6 and c7.

Voided 11:47Z launch (A2, B). Why: the stamp on its driver_start rows read tree ff89c35d instead of the pinned a92ccd42,
because python -I ignored PYTHONPATH and loaded the package from a working checkout holding uncommitted brain.py edits.
The void was decided on that stamp alone, about one minute after launch, and the drivers were killed then. No row existed
(rows.jsonl was never created) and none was opened, read, compared or reused. Same seeds, nothing re-drawn: P1 re-ran
15010-15017 from scratch in a fresh OUT. What was looked at beyond confirming the void: the driver_start log lines (stamp
fields only) and the count of running drivers; the driver output files were listed, not read. Logs are kept in
voided-launch-1147/ only as disclosure.
