# R2/T103 counted block P2, seeds 15030-15037, platform: cloud

Verdict: PASS. P2's lines (PART_BARS: R2-c3, R2-c6, R2-c8) all PASS on all 8 seeds; no INVALID or incomplete seed, no
halt, no reserve seed used; every red and planted kind fires. R2-c6 holds on every seed for B, K3, K3_phase and K4, and
its K3 split (c6_k3_split night and rest) is true on every seed, so no K3 difference needed reading by half. The other
lines print "not P2's verdict" by design (OWED-RECONCILE-1206.md section 7; PART_BARS). Read ONCE, after all 16 jobs had
rows and after the resume byte check.

Pins: tree a92ccd42 (unchanged, clean worktree), instrument blob cc473d0a, base e1b3ae3c (base arms run beside, compared
only to their own twins), R2_CONFIRMATORY_GO=P2. Platform: cloud (Linux x86_64, Python 3.14.6, numpy 2.5.5, OpenBLAS
0.3.34, 4 CPUs); each row's platform key is the authority; the hard-coded --read label "dev, cloud platform" is the
pinned driver's (part = P2 in verdict.json).

Rules: partial seed reruns whole, completed seed never rerun, nothing read until all seeds finished, resume byte check
before the read (15030 base re-run, byte identical; resume-check.out), reruns listed: none (one launch, no job killed;
job times 41-747 s). Rows: 16, sha256 9d490e603e38f53dddda8f2f1a2afa161adae164ee85e5ab774ce2b1e98fb7d3, at r2/counted-P2-cloud/rows.jsonl.gz in the project files folder.
Same-platform claim (cloud) only; a live-restart claim may not lean on this block alone.
