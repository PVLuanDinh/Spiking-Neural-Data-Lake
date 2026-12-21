# R2/T103 dev campaign re-run after F1/F2, seeds 15000-15007: reading "dev, cloud platform, re-run after F1/F2"

Verdict: PASS. Every criterion R2-c1, c2, c3, c4, c6, c7, c8 and FAILWRITE passes on all 8 seeds; no INVALID or
incomplete seed; no halt; every red and every planted kind fires (red_fires_on_no_seed empty). R2-c7 (exact equality)
passes on every seed including the new K1g_planted line (res_K1gP equal to twin_K1gP, 3 planted recruits, no fault, no
refusals) and the rebuilt REORDER and MISSING off arms (guard_on_ok, guard_on_refused, guard_off_flagged all true, learner
and K1g). Files: verdict.json, per_seed.json, driver logs beside this file; rows.jsonl (16 rows, sha256 f847a073b8bf85ec6a993e77c09fcb296dec967bc4632a819e975fe826f8dfcb) gzipped in
the project files folder at r2/dev-1207-cloud-2/rows.jsonl.gz (too large for git).

Pins: instrument blob cc473d0a (replay_hydration.py at 606261db); every one of the 16 rows is stamped tree a92ccd42,
which is 606261db plus the section 8 record text only (docs; same instrument and code). Base e1b3ae3c. Platform key
cloud (Linux x86_64, Python 3.14.6, numpy 2.5.5, OpenBLAS 0.3.34, 4 CPUs). Scope as in verdict.json.

Restarts (disclosed, condition 5): the drivers were started 10:17Z at tree 606261db; the cloud box was reclaimed twice
while the session sat idle (about 10:22Z and 10:44Z), killing every job before any row was written, so nothing partial
was recorded and no kill counts as an R2 restart. Relaunched 10:39Z and 10:53Z from zero rows (tree a92ccd42); the third
launch ran to completion with the session kept active. Job times: r2 657-962 s, base 36-100 s.

Resume byte check (condition 2): every launch started from zero rows, so the driver's built-in check never ran during
the campaign. After all 16 rows existed, one driver was started on 15000,15001: it re-ran the cheapest completed job
(15000, base) and found its row bytes identical (resume_check byte_identical true in driver-log.jsonl; resume-check.out).
This check ran after the read, not before it (disclosed).

The first cloud dev run (RESULT-DEV-CLOUD-1207.md, NOT MET halted) stays on record as read; both are dev readings on
the same 8 dev seeds. Counted seeds 15010-15067 still wait on the reviewers (Q2: machine dev run before counted seeds).
