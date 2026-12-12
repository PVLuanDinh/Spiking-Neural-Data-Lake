# Local-only branches pushed to GitHub, 2026-12-05 (uncertified drafts, never main)

Luan, 08:47Z: "I approve of pushing all branches to github as well"; 08:53Z: "They can upload anything to github as long
as it doesn't get merged to main unless reviewed through review and debate rounds". Pushed with --no-verify, names
unchanged, no PRs opened. 214 local branches were neither on origin nor merged into main; 212 pushed, verified on origin
at the local head. Not pushed: claude/f32-posed-fork-1205 and scratch/landing-x-pr14 (steps 6-8 thread pushes its own).
Local `main` is 1 commit ahead of origin/main (9986ca48) and was NOT pushed.

Scan per branch vs its merge-base with origin/main: binary files added, files > 5 MB, credential patterns.
Result: no file > 5 MB, no credential hit. The only binary is tools/wiring_manifest.nir (the engine wiring manifest,
tracked on the landing branch) in 13 branches. The board and memory repo are not in this git repository.

Owner column = the worktree that has the branch checked out (empty = no worktree; the branch is history).

| branch | head | last commit | commits over main | worktree |
|---|---|---|---|---|
| claude/f32-posed-fork-1205 | 29115874 | 2026-12-05 | 112 | lanes/f32-1205 |
| claude/ci0-build-1203 | 46b9d5b4 | 2026-12-04 | 52 | lanes/ci0-build-1203 |
| scratch/landing-x-pr14 | 1064ee87 | 2026-12-04 | 179 | lanes/land-x-pr14 |
| arc7-close-pre-rebase-1130 | c3715257 | 2026-11-30 | 3 |  |
| claude/compose-parked-1129 | 9f96e701 | 2026-11-29 | 84 | lanes/compose-1129 |
| claude/gap4-steps-2-3-1129 | 490de9a3 | 2026-11-29 | 66 | lanes/int3-land-1123 |
| claude/n6-episode-write-fault-1123 | 1d691061 | 2026-11-24 | 61 | lanes/n6-episode-fault-1123 |
| claude/r2-m1-dispositions-1123 | 9b2d39e2 | 2026-11-24 | 56 | lanes/r2-m1-1123 |
| claude/gap7-commits-5-6-1124 | 8a68875b | 2026-11-24 | 27 | lanes/gap7-build-1119 |
| claude/arb-e2-residual-1123 | d1db34cf | 2026-11-23 | 58 | lanes/arb-e2-1123 |
| claude/arb-owner-lock-1123 | e8f6d53e | 2026-11-23 | 57 | lanes/arb-build-1123 |
| claude/sleep-fault-report-1123 | 5f5b2ccf | 2026-11-23 | 53 | lanes/sleepfault-1123 |
| claude/comments-fix-1123 | 39b4a3bc | 2026-11-23 | 52 | lanes/comments-fix-1123 |
| claude/int3 | 679990d3 | 2026-11-23 | 51 | lanes/sndl-int3-1101 |
| claude/fcc-e2-1116 | ed70255c | 2026-11-18 | 7 | lanes/fcc-e2-1116 |
| claude/fcc-e5-1116 | 8c7fc313 | 2026-11-16 | 3 | lanes/fcc-e5-1116 |
| claude/fcc-e6-1116 | f29d0fee | 2026-11-16 | 1 | lanes/fcc-e6-1116 |
| claude/d14-build | e0958ec3 | 2026-11-11 | 17 | lanes/d14-build-1110 |
| claude/g1c-new-build | 926ff318 | 2026-11-10 | 9 | lanes/g1c-new-build-1110 |
| claude/arc7-k-rereplay-1110 | c0a45dfc | 2026-11-10 | 5 | lanes/integ-k-rereplay-1110 |
| claude/b2-d8-1106 | 08319c45 | 2026-11-07 | 9 | lanes/b2-d8-1106 |
| claude/d3-1106 | 98bafdae | 2026-11-07 | 7 | lanes/d3-1106 |
| claude/b2-d7-1106 | abe6b89e | 2026-11-07 | 7 | lanes/b2-d7-1106 |
| claude/arc7-d10rev-1107 | 271db979 | 2026-11-07 | 24 | lanes/integ-d10r-1107 |
| claude/arc7-d6-r2-1107 | 3eaeb1d2 | 2026-11-07 | 23 | lanes/integ-d6-1107 |
| claude/arc7-k-r2-1107 | ccea047b | 2026-11-07 | 21 | lanes/integ-k-1107 |
| claude/arc7-unit1-1107 | e43cce2c | 2026-11-07 | 19 | lanes/integ-u1-1107 |
| claude/arc7-unit1-v3-1107 | 105e382e | 2026-11-07 | 18 |  |
| claude/arc7-unit1-amend-1107 | 17b25c24 | 2026-11-07 | 17 |  |
| claude/arc7-d9r2-1107 | 53895374 | 2026-11-07 | 16 | lanes/integ-d9-1107 |
| claude/b1-d4-on53-1107 | d66b23b0 | 2026-11-07 | 14 | lanes/b1-kfp-1107 |
| claude/b1-d6-int8-1106 | 1bcdea83 | 2026-11-07 | 12 | lanes/b1-d6-int8-1106 |
| claude/arc7-d9-1107 | 41db7e91 | 2026-11-07 | 12 |  |
| claude/b2-d9-1106 | 5a30c212 | 2026-11-07 | 11 | lanes/b2-d9-1106 |
| claude/arc7-d7c1-1107 | 7940301a | 2026-11-07 | 11 |  |
| claude/b1-d11-recflag-1106 | 886274a4 | 2026-11-06 | 9 | lanes/b1-d11-recflag-1106 |
| claude/arc7-compose-d10 | 53022b35 | 2026-11-06 | 9 | lanes/int3-compose-d10 |
| claude/b3-alif-rr-1106 | 70c5a5ee | 2026-11-06 | 8 | lanes/sndl-b3-alif-1106 |
| claude/b2-delays-1106 | 3dc5eaf8 | 2026-11-06 | 8 | lanes/b2-delays-1106 |
| claude/b2-d10-1106 | d2d2ae16 | 2026-11-06 | 8 | lanes/b2-d10-1106 |
| claude/b2-dormrb-1106 | c3f9ccdb | 2026-11-06 | 7 | lanes/b2-dormrb-1106 |
| claude/b1-d5pre-1106 | 7c656421 | 2026-11-06 | 7 | lanes/b1-d5pre-1106 |
| claude/d2-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/d2-1106 |
| claude/d13-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/d13-1106 |
| claude/d12-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/d12-1106 |
| claude/b2-braincog02b-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/b2-braincog02b-1106 |
| claude/b1-d5-trace-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/b1-d5-trace-1106 |
| claude/b1-d1-slots-1106 | 2f5a9c22 | 2026-11-06 | 6 | lanes/b1-d1-slots-1106 |
| claude/e2port-1106 | a9ef6a7b | 2026-11-06 | 5 | lanes/e2port-1106 |
| claude/routes-skill-prefixes-1106 | 0a9bc178 | 2026-11-06 | 10 | lanes/routes-s18-1106 |
| claude/b1-d4-dynamics-1106 | 641fc38b | 2026-11-06 | 10 | lanes/b1-d4-dynamics-1106 |
| claude/arc7-compose-1 | b9ddfc21 | 2026-11-06 | 10 | lanes/int3-compose-1106 |
| claude/engine-is-project-1106 | 73744931 | 2026-11-06 | 1 | lanes/docs-engine-1106 |
| claude/p5route-1105 | 265b8193 | 2026-11-05 | 4 | lanes/sndl-p5route-1105 |
| claude/b2-braincog02-1105 | ab97c51a | 2026-11-05 | 3 | lanes/b2-braincog02-1105 |
| scratch/d156-armB-1105 | 3eae5904 | 2026-11-05 | 2 |  |
| claude/b2-m2-docstring-1105 | c9982e82 | 2026-11-05 | 1 | lanes/b2-m2-1105 |
| claude/d-r0-build-1103 | fdf4a4c7 | 2026-11-03 | 9 | lanes/sndl-d-r0-build-1103 |
| claude/arc6-fix-G67-1102 | 46e74caa | 2026-11-03 | 5 | lanes/sndl-arc6-fix-G67-1102 |
| claude/arc6-fix-G45-1102 | 4f73b250 | 2026-11-03 | 3 | lanes/sndl-arc6-fix-G45-1102 |
| scratch/arc6-fix-compose-1103 | 150e7aa2 | 2026-11-03 | 13 |  |
| docs/codex-ban-sync | 9986ca48 | 2026-11-02 | 1 |  |
| claude/r1-static-1029 | 9607a27e | 2026-11-01 | 52 |  |
| claude/arc6-p4c-1101 | d38a41d5 | 2026-11-01 | 3 | lanes/sndl-arc6-p4c-1101 |
| claude/g3-grow-1029 | 3e4fc525 | 2026-11-01 | 26 |  |
| claude/arc6-fix-G3p1-1102 | ab0da3ae | 2026-11-01 | 2 | lanes/sndl-arc6-fix-G3p1-1102 |
| claude/r1-port-1029 | 57fd5951 | 2026-11-01 | 19 |  |
| claude/int3-arc6-with-g6-backup-1101 | 112e5364 | 2026-11-01 | 172 |  |
| claude/arc6-t126-pin-1101 | 402265da | 2026-11-01 | 170 |  |
| claude/g6-p4build-1029 | 0f454707 | 2026-11-01 | 159 |  |
| claude/arc6-fix-G2-1102 | b882d321 | 2026-11-01 | 1 | lanes/sndl-arc6-fix-G2-1102 |
| claude/t125-plan-w-delete-1029 | 6d739aad | 2026-10-30 | 17 |  |
| scratch/arc6-dry-1029 | 2e6a1360 | 2026-10-29 | 88 |  |
| claude/circadian-p4b-1029 | bcdd1fff | 2026-10-29 | 82 |  |
| claude/minor3-fix-1029 | b4232c9c | 2026-10-29 | 7 |  |
| claude/docs-ticks-1029 | da23b7a2 | 2026-10-29 | 7 |  |
| claude/persist-prep-1029 | d07de827 | 2026-10-29 | 5 |  |
| claude/g5-settle-1029 | 56c79c39 | 2026-10-29 | 5 |  |
| claude/e1d-sfold-1029 | abfad249 | 2026-10-29 | 5 |  |
| claude/e1d-record-1029 | 556a139f | 2026-10-29 | 5 |  |
| claude/g9-gaps-1029 | d8b3ef73 | 2026-10-29 | 4 |  |
| scratch/arc6-dry-r2b-1029 | 57a15010 | 2026-10-29 | 362 |  |
| claude/r2-instr-fix-1029 | 64ce1ac4 | 2026-10-29 | 35 |  |
| scratch/arc6-dry-r2-1029 | 0e1dfde7 | 2026-10-29 | 334 |  |
| claude/g2-coverage-1029 | 4b6bc9ea | 2026-10-29 | 3 |  |
| claude/g5-drifthome-1029 | d814a448 | 2026-10-29 | 21 |  |
| claude/r2-amend-1029 | 98bdca34 | 2026-10-29 | 20 |  |
| claude/pearson-p2-1029 | 00f4effa | 2026-10-29 | 2 |  |
| claude/hw4-g9-1029 | 097944a5 | 2026-10-29 | 2 |  |
| claude/g5e-prep-1029 | 7e819c12 | 2026-10-29 | 2 |  |
| claude/g2-m3-1029 | a5ea3f84 | 2026-10-29 | 2 |  |
| claude/a1-prereg-1029 | 279069d6 | 2026-10-29 | 2 |  |
| claude/p1-gate-1029 | eed3c11d | 2026-10-29 | 15 |  |
| claude/l1b-stale-r4-1029 | c0f90736 | 2026-10-29 | 15 |  |
| claude/e1d-b123-1029 | 89113144 | 2026-10-29 | 15 |  |
| claude/aii-prereg-1029 | b4e29cbc | 2026-10-29 | 14 |  |
| claude/g3-port-1029 | 102cdebd | 2026-10-29 | 13 |  |
| claude/g3-arms-1029 | f3b4c517 | 2026-10-29 | 11 |  |
| claude/g6-p4reds-1029 | 7f26853d | 2026-10-29 | 10 |  |
| claude/r2-mechdiff-1029 | f7b6a9f4 | 2026-10-29 | 1 |  |
| claude/r1-audit-1029 | 873fb2f0 | 2026-10-29 | 1 |  |
| claude/g6-d20-1029 | 9f78dceb | 2026-10-29 | 1 |  |
| claude/e1c-b2-1028 | 51c41c4f | 2026-10-28 | 4 |  |
| claude/l1b-stale-r2-1028 | cbe3f30e | 2026-10-28 | 3 |  |
| claude/l1b-stale-1028-lane-orig | 2eef0119 | 2026-10-28 | 2 |  |
| claude/e1c-b1r-1028 | f81dde8b | 2026-10-28 | 2 |  |
| claude/e1c-b1-1028 | 4cafc5f8 | 2026-10-28 | 2 |  |
| claude/l1b-stale-r3-1028 | edd29da4 | 2026-10-28 | 11 |  |
| claude/l1b-stale-1028 | edd29da4 | 2026-10-28 | 11 |  |
| claude/engine-arc2-prerestack-1025 | 1a556cc0 | 2026-10-25 | 52 |  |
| claude/e1b-a8-1025 | 01c77820 | 2026-10-25 | 4 |  |
| claude/e1b-a9-1025 | c3d79304 | 2026-10-25 | 3 |  |
| claude/e1b-r3-1025 | bec0c21d | 2026-10-25 | 2 |  |
| claude/t120-fold-1025 | cd1d92a2 | 2026-10-25 | 1 |  |
| claude/t120-1025 | dc77f7f2 | 2026-10-25 | 1 |  |
| claude/p4b-r3-1025 | e187232d | 2026-10-25 | 1 |  |
| claude/p5b-gate-c9d0-1024 | d6c6fcec | 2026-10-24 | 9 |  |
| claude/p5b-gate-1024 | 85843c8b | 2026-10-24 | 9 |  |
| claude/p5b-fold2-1024 | 85843c8b | 2026-10-24 | 9 |  |
| claude/e1b-arc2-v1-1023 | 2cc346a5 | 2026-10-24 | 44 |  |
| claude/e1b-arc2-1023 | 2cc346a5 | 2026-10-24 | 44 |  |
| claude/p5b-arc2r2-1024 | 0bbc904f | 2026-10-24 | 41 |  |
| claude/engine-arc1-v2-1023 | c6f6c769 | 2026-10-24 | 41 |  |
| claude/p4b-fold2-1024 | 6d8a32a4 | 2026-10-24 | 40 |  |
| claude/p5b-gate-main-1024 | 727109e7 | 2026-10-24 | 36 |  |
| claude/p5b-gate-arc1-1024 | 727109e7 | 2026-10-24 | 36 |  |
| claude/engine-arc1-v3-1023 | 5d8c3032 | 2026-10-24 | 35 |  |
| claude/e1b-smooth-1024 | d46730f3 | 2026-10-24 | 32 |  |
| claude/p5b-arc2fold-1024 | d38c8845 | 2026-10-24 | 31 |  |
| claude/p5b-fold-1024 | 98f515a7 | 2026-10-24 | 3 |  |
| claude/arc2-carry-1024 | c75fb725 | 2026-10-24 | 3 |  |
| claude/p5b-rngdisp-1024 | eb182de3 | 2026-10-24 | 29 |  |
| claude/p5b-a2m2-1024 | e9ad32cd | 2026-10-24 | 29 |  |
| claude/e1b-fold-1024 | c7738165 | 2026-10-24 | 29 |  |
| claude/p4b-fold-1024 | 129c3904 | 2026-10-24 | 28 |  |
| claude/engine-arc1-v4-1023 | 7a72aa43 | 2026-10-24 | 27 |  |
| claude/p5b-gate-lane-1024 | 7b49b539 | 2026-10-24 | 2 |  |
| claude/p4b-sidecar-1024 | 130ba13a | 2026-10-24 | 2 |  |
| claude/e1b-arc2-1024 | f3fbead6 | 2026-10-24 | 15 |  |
| claude/p4b-restart-1024 | 49a71047 | 2026-10-24 | 1 |  |
| claude/p8-gate-1023 | 59024e29 | 2026-10-23 | 6 |  |
| claude/og1-ingest-1023 | 871a6eff | 2026-10-23 | 6 |  |
| claude/int3-lead-insula-merge-1023 | 0b9fa21f | 2026-10-23 | 6 |  |
| claude/p8-triage-1023 | d9f7df9f | 2026-10-23 | 5 |  |
| claude/og1-census-1023 | 36898fc9 | 2026-10-23 | 5 |  |
| claude/insula-sham-1023 | 586fe1b5 | 2026-10-23 | 5 |  |
| claude/g3-t0-1023 | 205e654c | 2026-10-23 | 3 |  |
| claude/og1-census5-1023 | 6b4202ae | 2026-10-23 | 26 |  |
| claude/g3t1-fold-1023 | cb9ff371 | 2026-10-23 | 26 |  |
| claude/engine-arc1-v1-1023 | 601e595b | 2026-10-23 | 24 |  |
| claude/engine-arc1-presquash-1023 | 94fdf1c8 | 2026-10-23 | 23 |  |
| claude/og1-0b-ctl-1023 | 22b88333 | 2026-10-23 | 22 |  |
| claude/p8-gatefold2-1023 | 1ad753d3 | 2026-10-23 | 21 |  |
| claude/og1-0b-drv-1023 | afa611a0 | 2026-10-23 | 21 |  |
| claude/og1-stage0-1023 | f2bd560e | 2026-10-23 | 20 |  |
| claude/og1-freeze-1023 | 5816663c | 2026-10-23 | 2 |  |
| claude/g3-t1-1023 | 2b275116 | 2026-10-23 | 2 |  |
| claude/p8-nullscale-1023 | 03e5e4e4 | 2026-10-23 | 19 |  |
| claude/og1-ingest4-1023 | ec87f5b1 | 2026-10-23 | 15 |  |
| claude/p8-gatefold-1023 | 54768d86 | 2026-10-23 | 13 |  |
| claude/og1-arc1-1023 | 5297b95f | 2026-10-23 | 13 |  |
| claude/og1-0b-ing-1023 | d0777de1 | 2026-10-23 | 13 |  |
| claude/og1-arc1-1023-pre-rebase | 5764060c | 2026-10-23 | 12 |  |
| claude/e1b-harness-1023 | d07d9162 | 2026-10-23 | 11 |  |
| claude/sndl-b4p-1020 | ae2aced4 | 2026-10-20 | 5 |  |
| claude/sndl-b4c-1020 | 26f92d72 | 2026-10-20 | 4 |  |
| claude/sndl-p6x-1020 | f4cab53a | 2026-10-20 | 2 |  |
| claude/sndl-carryfix-1020 | b56c3e61 | 2026-10-20 | 2 |  |
| claude/b3-selfchecks-split-1020 | ff136fdb | 2026-10-19 | 6 |  |
| claude/b3-battery-1020 | 6f9de9e5 | 2026-10-19 | 5 |  |
| claude/battery-xdist-1019 | b5d15066 | 2026-10-19 | 4 |  |
| claude/percept-speed-1019 | a1008a3a | 2026-10-19 | 3 |  |
| claude/hot-skills-1019 | 3490a490 | 2026-10-19 | 3 |  |
| claude/h01-speed-1019 | d077ec22 | 2026-10-19 | 3 |  |
| claude/b3-intero-1020 | e4f2bd35 | 2026-10-19 | 3 |  |
| claude/b3-g9-1020 | 780b49a5 | 2026-10-19 | 3 |  |
| claude/sndl-bcache-1020 | 843e30ee | 2026-10-19 | 2 |  |
| claude/selfcheck-dedup-1019 | 1ea1ee1a | 2026-10-19 | 2 |  |
| claude/hot-homestat-1019 | 60e85419 | 2026-10-19 | 2 |  |
| claude/hot-eprop-1019 | 22bded48 | 2026-10-19 | 2 |  |
| claude/carried-speed-1019 | 66b37ea4 | 2026-10-19 | 2 |  |
| claude/b3-selfchecks-1020 | 5d44eacb | 2026-10-19 | 2 |  |
| claude/b3-1020-v1 | 74141461 | 2026-10-19 | 17 |  |
| claude/battery-pytest-1017 | bc0ecaad | 2026-10-18 | 6 |  |
| claude/battery-cache-1017 | 3f1aaf64 | 2026-10-18 | 3 |  |
| claude/homecensus-1017 | 7edff5e4 | 2026-10-17 | 22 |  |
| claude/sndl-l1-binlog-1017 | 84af1d91 | 2026-10-17 | 1 |  |
| claude/p2home-1016 | ebf5df4f | 2026-10-17 | 1 |  |
| claude/dgim-small-count | 18efe40d | 2026-10-12 | 1 |  |
| claude/g4-b3 | cd6e0643 | 2026-10-10 | 9 |  |
| claude/g7-b3 | d211647f | 2026-10-10 | 16 |  |
| claude/r3-b3 | 3fb285ad | 2026-10-10 | 10 |  |
| claude/rename-pvluandinh | 0b7fb299 | 2026-10-09 | 1 |  |
| claude/r1 | 4488fd9e | 2026-10-08 | 89 |  |
| claude/g3-b3 | 5e608d6c | 2026-10-08 | 5 |  |
| claude/g6 | f95dd12f | 2026-10-07 | 56 |  |
| claude/g4 | 2654df5f | 2026-10-07 | 56 |  |
| claude/g7 | 7bc8ed8c | 2026-10-07 | 50 |  |
| claude/g5 | bfec7b38 | 2026-10-07 | 40 |  |
| claude/r3 | 6a42718a | 2026-10-07 | 35 |  |
| claude/r2 | 56031ab9 | 2026-10-07 | 30 |  |
| claude/g6-int2b | 98661a53 | 2026-10-07 | 3 |  |
| claude/g6-int2 | fe7de547 | 2026-10-07 | 3 |  |
| claude/g2 | e6a4a75e | 2026-10-07 | 28 |  |
| claude/d17 | fffdc36b | 2026-10-07 | 27 |  |
| claude/g3-p5 | 7b74c111 | 2026-10-07 | 20 |  |
| claude/r3-int2-fetched | 20fcb83d | 2026-10-07 | 2 |  |
| claude/r3-int2 | 49ed6916 | 2026-10-07 | 1 |  |
| claude/g5-int2b | ac9d7c6d | 2026-10-07 | 1 |  |
| claude/g5-int2 | d8dadaad | 2026-10-07 | 1 |  |
| claude/g2-int2 | e08c09fb | 2026-10-07 | 1 |  |
| claude/int1 | cfc756e2 | 2026-10-06 | 82 |  |
| claude/g3 | 3ca64cb3 | 2026-10-06 | 56 |  |
| c0-panel-fold | 6bbc2447 | 2026-09-22 | 7 |  |
