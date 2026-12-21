# F5 v1 reach read: result (2026-12-15, read once; SIGNED by A+B with changes, sec Signed)

Pre-reg: ../f5-v1-reach-read-PREREG-DRAFT-1215.md r2, RUNNER-PIN sec 8.1 sha256 ebb54014...18e4c (tree eeaf1173c,
pinned copy via git archive). Seeds 9380-9387 (SEEDS.md line 176) SPENT: 48 rows, 48 sha log lines, 0 crashes, 0
re-runs, 0 faulted cells, `--read` run once (READ.json). Cloud dev platform, linux, CPython 3.14.6 free-threaded.

REACH-V1: on fixed planted births, columns swapped at read time, no labels. Feature or drive movement vs the zero arm.
Not carry benefit or harm, not retention (P is not re-read), not end-to-end (nothing is re-grown with zero columns).

**Outcome: "v1 reach not rare by the pre-registered bar"** (2 of 3 never-seen cells at >= 4 of 8). No gain is designed.
Label, dated 2026-12-21 (reviewer D's condition on PR 102): this outcome is UNSIZED (fixed n = 8, no power computed
before the read; the record's sec 9 restates the sizing after the read). Cite it with that label wherever it is cited.

| cell | decides | REACH (of 8) | drives moved | answers moved | per-seed max differing lines: median / max over 8 seeds | eps per epoch |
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
phi = 1 1.11-2.05.

Disclosures:
- The seen cell ii.xor -> ii.twin moved on 4 of 8 fresh seeds: F5-NULL-CARRY (BRAIN_SEED 9900) is seed-scoped as well as
  fixture-scoped. Reported, never decides.
- Power differs by cell: both 8/8 cells have c1d as R, with 32 episodes against 4. Movement there is on 3-24 of 32
  episodes, so these cells have far more chances to move than the 4-episode cells.
- c1d -> ii.xor is not independent of the probe-seen c1d -> ii.twin. As R, ii.xor and ii.twin present the same texts in
  the same order, and the read is label-free. The two cells' rows are identical on all 8 seeds (checked: equal apart
  from R and wall_s). The pre-registered rule is met as written. In substance it rests on one never-seen measurement,
  ii.xor -> c1d (8/8). The other independent never-seen cell, ii.twin -> ii.xor, failed (3/8). The sec 1 "never-seen"
  label for c1d -> ii.xor was a pre-registration error. It is disclosed, not rescored.
- c1d -> ii.xor cleared the bar by one seed (5 of 8 against 4).
- ii.twin -> ii.xor did not pass (3 of 8).
- Lesson for later pre-registrations: a label-free read cannot tell ii.xor from ii.twin as R (same texts, same order
  from taught_problems.teach_epochs); they are not separate R fixtures.
- Answers moved on 2 of 48 rows only; the answer is over the brain's chat labels on an untaught R (descriptive).
- Planted births (one batch of 9 before a planted solve); the claim does not extend to a genuinely solved P.
- No benefit claim. Whether carry helps a solve is G10's read. No figure here sets or bounds any gain.

## Signed (A+B, 2026-12-15, after changes 1-7 folded)

"On fresh brains, the columns a planted problem grows did measurably move another problem's reader features, compared
with columns switched off. This met the pre-registered 'not rare' bar. In substance, though, it rests on one clean new
pair (ii.xor -> c1d, 8 of 8 seeds). The second passing pair repeats a pair the probe had already seen, and passed by one
seed. The third new pair failed. This shows signals reaching across problems, not that carry helps solve anything, and
the earlier 'no reach' finding held only for that one seed."
