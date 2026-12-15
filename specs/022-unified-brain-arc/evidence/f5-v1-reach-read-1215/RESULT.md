# F5 v1 reach read: result (2026-12-15, read once; NOT yet signed by A+B)

Pre-reg: ../f5-v1-reach-read-PREREG-DRAFT-1215.md r2, RUNNER-PIN sec 8.1 sha256 ebb54014...18e4c (tree eeaf1173c,
pinned copy via git archive). Seeds 9380-9387 (SEEDS.md line 176) SPENT: 48 rows, 48 sha log lines, 0 crashes, 0
re-runs, 0 faulted cells, `--read` run once (READ.json). Cloud dev platform, linux, CPython 3.14.6 free-threaded.

REACH-V1: on fixed planted births, columns swapped at read time, no labels. Feature or drive movement vs the zero arm.
Not carry benefit or harm, not retention (P is not re-read), not end-to-end (nothing is re-grown with zero columns).

**Outcome: "v1 reach not rare by the pre-registered bar"** (2 of 3 never-seen cells at >= 4 of 8). No gain is designed.

| cell | decides | REACH (of 8) | drives moved | answers moved | lines diff median / max | eps per epoch |
|---|---|---|---|---|---|---|
| ii.xor -> c1d | yes | 8 | 8 | 1 | 2 / 4 | 32 |
| c1d -> ii.xor | yes | 5 | 5 | 0 | 1 / 3 | 4 |
| ii.twin -> ii.xor | yes | 3 | 3 | 0 | 0 / 2 | 4 |
| ii.twin -> c1d | probe-seen | 8 | 8 | 1 | 2 / 4 | 32 |
| c1d -> ii.twin | probe-seen | 5 | 5 | 0 | 1 / 3 | 4 |
| ii.xor -> ii.twin | seen | 4 | 4 | 0 | 0.5 / 2 | 4 |

Zero arm: every figure above is a count of movement AGAINST the zero arm (zero arm = 0 by construction); arm
repeatability (ZERO, V1, ZERO, V1 byte-equal, feed values restored) held on all 48 rows. phi > 0 on all 8 seeds in every
cell; ZERO_BIRTHS 0; P grew 9 units and reached planted SOLVED on every row. No split seeds (features and drives moved
together everywhere; keys agree with features). Descriptive only (sets nothing): phi max 0.17-0.69, drive ceiling at
phi = 1 1.12-2.05.

Disclosures:
- The seen cell ii.xor -> ii.twin moved on 4 of 8 fresh seeds: F5-NULL-CARRY (BRAIN_SEED 9900) is seed-scoped as well as
  fixture-scoped. Reported, never decides.
- Power differs by cell: c1d as R has 32 episodes, ii.xor/ii.twin 4. The two 8/8 cells are both c1d-as-R.
- Answers moved on 2 of 48 rows only; the answer is over the brain's chat labels on an untaught R (descriptive).
- Planted births (one batch of 9 before a planted solve); the claim does not extend to a genuinely solved P.
- No benefit claim. Whether carry helps a solve is G10's read. No figure here sets or bounds any gain.
