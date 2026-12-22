Dev timing for grower-refit-estop-yield-DESIGN-1211.md section 6.1 (not a claim; cloud box, idle, OMP_NUM_THREADS=1,
PR 23 705dc644b + this row's docs). Command: `python -P refit_phase_timing.py 3000 3000 0.3` from the repo root
(10 prototypes, width 64, cap 1,000, eps 0.05, gauss noise 0.3, random next category; refit after 3,000 then 3,000
more observations). Result of the second refit: 277.5 s, 121 -> 152 units.

| phase | s | BVLS calls | longest call s | abortable |
|---|---|---|---|---|
| commit_percept (judging + writes) | 22.46 | 1,220 | 0.033 | judging yes, writes no |
| fit | 94.78 | 1,940 | 0.158 | yes |
| prune_unearned | 159.92 | 2,360 | 0.114 | yes |
| label_percept + admit_percept | 0.008 | 0 | - | no |
| sign_resolve (T4 deposit) | 0.294 | 10 | 0.036 | no (tail) |
