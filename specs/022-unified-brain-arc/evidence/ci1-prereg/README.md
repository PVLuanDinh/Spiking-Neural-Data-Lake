# CI1 and AGN re-test documents (copies for cloud review)

Byte copies of the working files in `D:\AI-project\lanes\tickets\` (outside the repo), pushed so cloud sessions can read them.
The ticket folder stays the working copy.

**MOVED 2026-12-07 (landing hygiene):** the review copies listed below are no longer on the landing branch. They live
unchanged on branch `claude/ci1-prereg-mirror` at a57f8ffb (byte-identical; every sha cited below still holds there),
and the working copies stay in `D:\AI-project\lanes\tickets\`. Reason: they are review mirrors of sha-pinned files, so the
landing gates (P4c's specs zone for the seven runner .py, P1's sample-size gate for the drafts and reviews) cannot be met by
editing them without breaking their pins. BATTERY-OWED.md and this README stay here.

LINE ENDINGS (cloud reviewers A and B, 2026-12-05): the shas cited in FREEZE-CI1-v6.md and the A-sections are of the
Windows working-copy bytes (CRLF); git stores LF blobs, so a Linux checkout hashes them differently. Text is identical.
To verify on LF, convert to CRLF first (e.g. `sed 's/$/\r/' f | sha256sum`). Both forms:

| file | cited (CRLF) | git blob (LF) |
|---|---|---|
| PREREG-DRAFT.v6-DRAFT.md | 1ee6d48e | 1ee6d48e (stored as CRLF bytes) |
| PREREG-v7-SIZE-AMENDMENT-DRAFT.md | 96bc294f | 6ce2b895 |
| A-SECTION-CI1-v6-DRAFT.md (r3) | c7cfec16 | e00efad4 |
| agn-retest640/PREREG-CI-IN-AGN-RETEST640-DRAFT.md (r3) | 616202cf | f9426cac |

Future freezes cite the LF-normalised sha beside the working-copy one.

- CI1: PREREG v6 (frozen 1ee6d48e), section 0b, FREEZE record, A-section r3, v7 size amendment (96bc294f), runner scripts.
- agn-retest640/: AGN 640-unit re-test prereg r3 (616202cf, acked, not frozen; waits on the timing probe), r1 prereg and look-1
  result for context, the harness and the timing-only probe files.
- Also (cloud reviewer B): CALIBRATION-EXPECTED-DRAFT.md (3b6d5345, the per-case PASS/VOID/HALT rules), HARNESS-SPEC v8
  (6b4ffd45), every REVIEW-A/B file for CI1 v6, the A-section and v7; agn-retest640/ adds the AGN r1/look-1 reviews and the
  two axis rulings. The AGN 640 re-test r0-r3 reviews were relayed, not filed; their verdicts are summarised at freeze.

**2026-12-28, read 1b used the SHD train frames.** A stability read of the reservoir (D2 read 1b,
`docs/handoff/d2/WG-LONGWAKE-TRAIN-RESULT-1228.md`) drove a reservoir with the SHD train frames, unlabelled. File: `framesA_f32.npy`,
sha256 `184259b6652141e5e3be6937d6e751a3eee62bc56813d7277f06f35488976218`. It trained and scored nothing on them. No CI1 run reads anything
it produced, and no CI1 choice (seeds, tasks, front end, any threshold) is made or revised from it. Any CI1 amendment drafted after
this date discloses that 1b's train-split block statistics were seen. 1b's seeds were 50500-50561, disjoint from CI1's 741,000-743,999.
