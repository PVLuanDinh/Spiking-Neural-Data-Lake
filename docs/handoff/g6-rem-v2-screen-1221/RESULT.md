# G6 (e) REM v2 adoption screen: RESULT (counted read, 2026-12-21)

Prereg: docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md, r2, FROZEN at b04479c1b (A+B confirmed). Seeds 50640-50647
(SEEDS.md lines 191 + 193, counted, single use; read once, here). Record: record.json beside this file (driver
blob 4793efd2e, staged_sleep_bout blob 644b96313, aii_confirm blob 62e862139). Wall time 50 s, cloud.
Reds for the read: deposits on >= 1 and off every deposit stubbed, plans differ only in the REM name, and
fixture disjointness held on all 8 seeds; no phase capped. CORRECTION (reviewer A): the "v1 twice byte-equal"
red was NOT run on the counted seeds (the counted run passed no rerun, and `read_reds` then reported True by
default); it held where the prereg asks for it, in the driver's test on smoke seed 61000. `read_reds` now
records None when there is no rerun (red in tests/test_g6_rem_v2_prereg.py; driver changed after the read).

## Verdicts (by the frozen rule, clause by clause; reviewers A+B CONFIRMED both)

Added 2026-12-22 (reviewers A+B): NOT ADOPTED is the frozen rule's outcome. On whether v2 has a benefit the read
is INCONCLUSIVE (P1 amendment item 3, P8 item 4), because its seed count was never sized; see "Sample size (P1)".

- Branch R (#2565 retention): NOT ADOPTED (noise-limited). Gain clause MET (A up on 5 seeds, down on none;
  the twin differs from v1 on A on only 1 seed); B_priv bound FAILS on all 8 (2-6 codes down); C_priv holds.
  Since r1 only a C_priv cost is a trade for Luan, so this is NOT ADOPTED, not a trade.
- Branch L (latest answer only): NOT ADOPTED (noise-limited). Gain clause FAILS (B_priv up on no seed, below
  by more than 1/16 on all 8); B_shared bound FAILS on 6 seeds (50640-50645, 3-9 codes down), not only the 4
  lost corrections; C_priv holds.
- Both branches fail, so the outcome does not wait on Luan's conflict ruling: v2 is NOT an adoption candidate.
  Reviewer A recomputed from record.json: R fails clause 2 (B_priv below v1 by more than one code on 8/8);
  L fails clauses 1 and 2 (B_shared below on 6 seeds; lost corrections 50640-50643).
- "Noise-limited" is the frozen label: the v1 twin moved B_priv and B_shared by more than 1/16 on 3 seeds each.

## Per seed, replay-on arms (A, B_priv, B_shared, C_priv)

| seed | ring at bout start (A / B overlap / B_priv / C) | v1 | v2 | v1 twin |
|---|---|---|---|---|
| 50640 | 0 / 25 / 23 / 16 | 0, .9375, .9375, .9375 | .1875, .625, .375, .9375 | 0, .9375, 1, .9375 |
| 50641 | 0 / 23 / 25 / 16 | 0, .875, .8125, 1 | .125, .75, .4375, 1 | 0, .8125, .9375, 1 |
| 50642 | 0 / 25 / 23 / 16 | 0, .9375, .9375, 1 | .0625, .8125, .75, 1 | 0, .9375, .9375, 1 |
| 50643 | 0 / 24 / 24 / 16 | 0, 1, .875, .9375 | .0625, .75, .5625, .9375 | 0, 1, .5, .9375 |
| 50644 | 0 / 25 / 23 / 16 | 0, 1, .9375, 1 | 0, .75, .75, 1 | 0, .875, .9375, 1 |
| 50645 | 0 / 24 / 24 / 16 | 0, .75, 1, 1 | 0, .5625, .8125, 1 | 0, .9375, 1, 1 |
| 50646 | 0 / 23 / 25 / 16 | 0, .8125, .9375, 1 | .0625, .4375, .9375, 1 | 0, .875, .5625, 1 |
| 50647 | 16 / 16 / 16 / 16 | .4375, .625, .25, .9375 | .4375, .25, .25, 1 | .75, .875, .25, 1 |

Deposits-off arms (reported, decide nothing): v1_off ends B_priv = B_shared = 0 and C_priv = 1 on 7 seeds;
v2_off raises A (.3125-.5) on 7 seeds and lowers C_priv on all 8 (to .0625-.625; 50647 .375 to .125).

## Reading (descriptive; the verdict above is the rule's; corrected per reviewer A)

- Descriptive, not tested by the frozen rule: v2 ended below v1 on B_priv on all 8 seeds (2-6 codes), while
  the twin moved both ways (3 up, 2 down, 3 unchanged; largest 4 codes, on 50647, 10 to 14; on A the twin's
  largest move is 5 (50647), on B_shared 6 (50643, 50646)). v2's drop exceeds the twin's move on the same seed
  on 7 of 8 (tie at 50645); a two-sided sign test on direction gives about 0.008, descriptive only, and the
  frozen label stays. v2's drop exceeds 4 codes on only 3 seeds. From the pre-night value, the v1 and twin nights
  raised B_priv on 7 seeds and the v2 night lowered it on 4. Whether every-row relax costs an older task needs
  its own prereg. No cost claim is made here.
- v2 raises A a little on 5 seeds; in branch L terms 4 of those (50640-50643) are lost corrections (B_shared
  down). No seed had its ring free of B, so no gain could be labelled "outside the ring".
- Expectation miss on A, recorded (B): r2 expected all ties on A. A rose on 5 seeds whose rings held no A
  entry; that follows from rem_v2 relaxing every row whatever the code. The ring argument applied to v1 only.
- Expectation miss, recorded: r2 expected the ring to hold only C. C reached stable in ONE epoch (16 entries),
  so the ring still held B on every seed. C's one epoch already lowered B_priv before the night on 7 of 8
  seeds (50647 stayed 1.0) and B_shared on 6, despite disjoint early synapses.
- Deposits off: v2_off lowers C_priv on 8 of 8 seeds (50647: .375 to .125).
- For the ring row: on 50647 the ring held old A entries, and v1's own night lost the correction (A 0 to
  .4375, B_shared 1.0 to .25; the twin the same way). One seed, but exactly the case a latest-answer ring key
  would remove.

## Reproduction (reviewers A+B agreed; a reproduction, not a second read)

2026-12-21 ~07:55Z: a clean `git worktree` checkout of the freeze b04479c1b (0 changed files before and after),
same cloud platform and interpreter, `--counted` into a new file; record.json untouched. Result: the new file is
BYTE-IDENTICAL to record.json (every arm's reads, weight digests and payloads; `cmp` equal; 63 s). This closes
red 1 (v1 run twice byte-equal) on all 8 counted seeds and shows the counted run used the frozen code. The first
record's verdict stands.

## Lows (reviewer B)

- Run provenance, dated: the counted run was made 2026-12-21 ~07:40Z from the clean tree at b04479c1b (git
  status empty), cloud, 50 s wall; record.json itself carries no commit, run time or clean-tree flag.
- v1's relax count is not recorded (`relaxed` is written for v2 stages only), so "v1 relaxes one row per REM
  presentation" comes from the code, not a measurement.
- The per-arm presentations and wall time the prereg lists are missing from the record.
- Smoke before the freeze: yes. Unclaimed seed 61000 ran (driver build and the driver's test) before the freeze
  commit; no claimed seed ran before the counted read.

## What follows (by the prereg)

Not adopted: the dated line adding `rem_v2` to `NEW_PLANS_REFUSED` LANDED (reviewers A+B confirmed): new plans
refused (the driver too), held plans still decode and redo byte-equal (reds on the real constant); tests that
need a new v2 plan use a scoped monkeypatch only; a static red keeps decode_bout the only `_held=True` caller
and NEW_PLANS_REFUSED bound once; the driver's dormancy row is "permanent" (a kept
measurement harness; corrected 2026-12-22 by reviewers A+B from "retire", because P8 item 4 allows no deletion on
an INCONCLUSIVE read and held plans need the stage to redo). Board: 50640-50647 marked spent
(keeper), with a note that the reproduction above may follow.

## Owner ruling (after the read)

RULING 2026-12-21 15:08Z, Luan's words: "I approve all as recommended", replying to the coordinator's
07:33Z project-chat post of this question. So: option 1, LATEST ANSWER ONLY (per learner, exact input key, lake
order; superseded episodes kept in the lake and counted, never deleted). This flips #2565 for corrected inputs:
an old answer returning after a rest is a LOST CORRECTION, not retention.
The REM v2 screen's branch L is therefore the reading that applies; it was NOT ADOPTED there too, so the
outcome is unchanged.

## Sample size (P1)

Added 2026-12-22, after the read; the full statement is the same section of the prereg
(docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md).

- One-shot: 8 seeds on a block reserved single-use, read once and whole, with a single look.
- Smallest effect the frozen rule acts on: a gain on at least 3 of 8 seeds; a cost bound of 1 code (1/16).
- Measured SD: none was fixed before the read. Target power: none was fixed. The count of 8 was never sized.
- This BREACHES P1 amendment items 1 and 3. `sample_size_gate` passes because the words are here; a green gate is
  not compliance.
- Worked out AFTER the read, from five mixed-fixture dev pairs that predate the freeze (prereg, same section):
  paired SD 3.3 codes on B_priv, so 8 seeds could detect only a mean change of about 3.2 codes (one-sided .05,
  power .8), while the rule acts on 1 code.
- So: NOT ADOPTED by the frozen rule, INCONCLUSIVE on benefit. Not a powered null, and not a measured harm (the
  frozen label is noise-limited). rem_v2 stays refused for new plans; the stage and driver are not to be deleted.
