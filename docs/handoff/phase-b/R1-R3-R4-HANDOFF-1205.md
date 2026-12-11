# Handoff: readout widening law R1, R3, R4 to the posed-carrier owner (steps 6-8 thread, PR 30) (2026-12-05)

Law (docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md r2 + R2.1 + R7, C+D decided): **W1 is not neutral; every join
is judged by the transaction alone.** R2 (widened learning learner) and R5 are HELD; the readout encoding row is open
and unbuilt. Build R1, R3, R4 after carrier item 4. Source branch for everything cited: claude/project-thread-mk8trc
at 31515fd4 (PR 33).

## R1. A solved learner keeps the line set it was solved at
- What: when a posed problem is solved, its Part D learner records its line map (unit ids of the pool lines it reads,
  born and joined, in order), `t_post` (today 256.0 = n_in default, interaction_learning.py:399; pin it explicitly),
  and the rank rule version ("rank_code v1"). It ranks over that set only, forever; a later join never adds a line.
  A solved learner later reopened (a re-solve after a refusal) widens AT the reopen, inside a transaction, as one
  journaled event, never by silently reading the pool's current width.
- Files: readout/posed_problem.py (learner build ~:126 `cells._learner(labels, PD_H, seed)`, the carrier), the
  carrier's restore path (PR 30 b27f2764 / fabf56e9 "width leg").
- Restore checks (refuse by name, e.g. READOUT_LINE_MAP_MISMATCH; never pad or truncate): the saved line map is a
  PREFIX of the pool's line map (the pool rebuilt to the record's structure_watermark, v4); the line-map digest;
  t_post; the rank-rule version.
- Reds: (a) a solved learner's answers on its held items are byte-identical before and after a join to the pool;
  (b) a restore with a line map that is not a prefix, a different digest, t_post or rule version refuses by name;
  (c) a reopen widens only through the journaled event (a reopen with no event refuses).

## R3. The grown port stays; the owning problem's learner gets no line for its own units
- What: after a unit joins the pool, its grown port (the path it was judged on) stays. The line map masks by owner:
  the learner of the problem that grew the unit has no line for it, so no unit is read twice.
- Files: posed_problem.py (feed columns ~:343-373 G9_POOL256_WIDTH, `w_feed`), growth_loop.py (~:812 G9 projection),
  the line map writer.
- Reds: (a) the owner's learner line map never contains its own unit ids (planted owner line refuses); (b) the unit's
  grown port still drives the owner's answer after the join.

## R4. Every leave is a copy-read-commit transaction
- What: a leave drops a unit's value to 0 and shifts ranks for every learner that reads the pool, frozen learners
  included, even where no row has weight on it. So EVERY leave runs as copy, read every solved problem's held items,
  commit only with zero items lost (the G3 zero bound; a loss = HOLD + VOID, the leave not applied). The line map is
  keyed by unit id from the first build; a left line is MARKED left, never removed; left weights move to a side table
  by unit id, never erased (P4b). Compaction is a dated owed row (triggers: left share above one quarter, or N past the
  largest tested size with a determinism red), its own journaled row kind and index map; not built now.
- Files: growth/feed_readout.py `leave_joined_unit` (today write-ahead + apply, no transaction), the posed retention
  read (growth_loop.py `_retention_read`), the line map.
- Depends on this branch at 31515fd4: `KernelLsmPool.plan_leave` / `apply_leave` on an autapse pool now carry
  `dropped` {count, digest, form} and a REQUIRED `self_w_zeroed`, and drop the unit's own in-flight self-charge
  (e543205c, 31515fd4); a digest mismatch on replay is logged in `pool.leave_digest_log` and surfaced as
  `Brain.state()["reservoir_leave_digests"]`. The transaction must use `apply_leave(..., dry=True)` for the staged
  params and apply on the copy first.
- Reds: (a) a leave that loses one held item of a solved problem is not applied (HOLD + VOID); (b) a leave with zero
  loss commits and the line is marked left, its weights in the side table; (c) a frozen learner whose line set holds
  the left unit is part of the read.

## Also depends on (this branch, 31515fd4)
- v4 record: `reservoir_carrier_v4` (library only; the Brain still writes v3, the v4 writer switch is Luan's),
  `reservoir_record_plan` places non-empty in_flight, restore checks it after the kernel capture.
- Joins with charge in flight carry it (f51d15bc); matched-scales pools still refuse joins.
- G5's PD_H control stays frozen at 256 and refuses a wider pool by name; `pool_features` returns the whole pool.
- For Luan by name when the join is reported: a join can never help an already solved problem at its readout; only
  unsolved or new problems gain, and reuse goes through links. First live use is Luan's.
