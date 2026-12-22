# Sleep install dev gate (posed reader, L2 dev seed 0), 2026-12-08

Build: PR 23 c9c86e92 (sleep install, dormant), merged with PR 58 in a local scratch worktree
(merge 019719ff3, not pushed). Driver: `l2_v2dev.py.txt` (tests/l2_v2dev_tmp.py there), run as
`l2_v2dev_tmp.py /tmp/l2cutSI.jsonl /tmp/ctSI.json v1 256 builtcold install`: teach online (v1 rule,
cold keys) to the teach cap, then call `Brain.consolidate_posed(P, night=1)` once. Dev only, no
counted seed. Guard results here carry the label "fixture plants by live identity" (design sec 15).

## Attempts
- Attempt 1: stopped, nothing read (copy refused `composite_solved`; POST_BIND_MARKS fix, sec 13).
- Attempt 2 (`attempt2-stopped.json`): stopped, nothing read. Its GUARD_OTHERS refusal was an
  instrument artefact (fixture plant on a copy), design sec 14-15.
- Attempt 3 (`attempt3.json`, `attempt3.log`): the read below.

## Attempt 3
- Online phase to the cap: 3,200 teaches, NOT SOLVED at epoch 400 (5/8 right), as expected for v1.
- Certificate: SEPARABLE_IN_CONE, margin 0.38184 vs threshold D1 0.21125, w_max 4.0; all 14 signed
  perturbation reads SEPARABLE_IN_CONE (verdict "licenses"); exact core 40.8 s, whole transaction 54.2 s.
- Guards: held read 8/8 right and 8/8 ahead by D1 over all labels (min lead 0.38184 = the certificate
  margin); others' held_out byte-equal; no composite probe on this brain.
- After: 8/8 right, all ahead by D1, max |w| 4.0 (13 weights on the band), provenance
  "certificate-installed, not learned". Report: `solved_installed` = [P], the other fixture actors
  under `solved_learned`. Label SOLVED-INSTALLED.
- Replay: a codec copy taken before the install, given the journaled row, reaches a byte-equal weight
  digest.
- Fresh process: restart from the lake, no fault, no refusal, P solved and installed, held_out
  byte-equal to the live brain.
- Rows vs step 0's separator w*: max |diff| 6.68. The installed rows are the certificate's own LP
  solution on the post-teach reader (margin 0.38184); step 0's w* is another solution (margin 0.377).
  LP solutions are not unique; this is reported, not a pass condition.
