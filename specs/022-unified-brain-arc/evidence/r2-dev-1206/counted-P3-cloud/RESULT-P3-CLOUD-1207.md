# R2/T103 counted block P3, seeds 15050-15057, platform: cloud

Verdict: PASS. P3's one line, R2-c7 (equality on the same platform), PASSES on all 8 seeds: on every seed c7 ok, K1g
(res_K1g equals twin_K1g), K1g_planted (res_K1gP equals twin_K1gP with planted recruits), positive control, every K1g
planted kind on/off and every K1g red true; no seed INVALID (no still K1g_POS), none incomplete, no halt, no reserve
used; no K1g red fires on no seed (red_fires_on_no_seed empty). Read ONCE, after all 8 jobs had rows and after the resume
byte check.

Reading verdict.json: P3 runs only the K1g roles (24 arms per seed, no base arms, OWED-RECONCILE-1206.md section 7). Its
"reds" (O_bout false) and "planted" (CTXREAD, SLEEPDIGEST, BOUTDIGEST, BOUTPROGRESS false) entries are R2-c3's tallies over
arms P3 does not run; R2-c3 is not P3's line (PART_BARS "P3": R2-c7 only) and the K1g reds are checked separately inside
c7. They are not results.

Pins: tree a92ccd42 (unchanged, clean worktree), instrument blob cc473d0a, R2_CONFIRMATORY_GO=P3, no base. Platform:
cloud (Linux x86_64, Python 3.14.6, numpy 2.5.5, OpenBLAS 0.3.34, 4 CPUs); each row's platform key is the authority; the
hard-coded --read label "dev, cloud platform" is the pinned driver's (part = P3 in verdict.json).
Cloud K1g bytes are cloud evidence; the owner's machine has its own bytes, each exact within its platform (seed 15000
check: K1g family diverges across platforms after the session-2 refit, criteria unchanged; BYTE-DIFF-1207.md).

Rules: partial seed reruns whole, completed seed never rerun, nothing read until all seeds finished, resume byte check
before the read (15050 r2 re-run, byte identical; resume-check.out), reruns listed: none (one launch, no job killed; job
times 171-199 s). Rows: 8, sha256 d9aaa0e1452324a4efab46dc62f65a9dd18c004fa042e6304817f30de1cd7061, at r2/counted-P3-cloud/rows.jsonl.gz in the project files folder.
Same-platform claim (cloud) only; a live-restart claim may not lean on this block alone.
