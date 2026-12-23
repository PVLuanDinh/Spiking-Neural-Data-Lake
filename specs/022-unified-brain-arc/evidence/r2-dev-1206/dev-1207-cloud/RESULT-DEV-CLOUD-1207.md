# R2 / T103 dev-seed campaign, dev seeds 15000-15007: reading "dev, cloud platform" (2026-12-07)

Run under A+B's cloud conditions (relayed 2026-12-07 09:01Z). Tree a1cede28 (= landing 223940e7 + PR 55's record, driver
and the e406196d verdict fix), instrument blob 6f039720, base checkout /home/claude/base-e1b3 at e1b3ae3c. Platform: cloud,
x86_64 Linux 6.18, Python 3.14.6 (3.14t), numpy 2.5.5, OpenBLAS 0.3.34 4 threads, 4 cores. Driver
`../r2_resumable_campaign.py`: 4 drivers in parallel, 2 seeds each; 16 jobs (8 x r2 head of 111 processes, 8 x base head of 6).
Start 09:04Z, last row 09:33Z. r2 jobs 615-919 s, base jobs 38-103 s (driver-log.jsonl). Restarts: NONE during the run (the
box restarted ~08:59Z, before launch). No resume check was triggered, so none ran. No process crashed (0 FAILED lines).
rows.jsonl (170 MB, sha256 44d359b2...6cc7) is in the project files at r2/dev-1207-cloud/rows.jsonl.gz, not in git.
Read once, after all 16 rows existed: verdict.json, per_seed.json.

## Verdict as the instrument scores it: NOT MET, halted

Every seed is INVALID because each has incomplete arms, and two K1g reds fire on no seed. The causes are two, both below.
Without them, every other reading holds on all 8 seeds.

## What holds on every seed (8 of 8)

- R2-c1: K0, K1, K2 restores equal their twins; chronology clean.
- R2-c2: I_K1 equals its twin and I_K2 differs (base head e1b3ae3c).
- R2-c3: every 2.4 red, R2-c8 red and P2 red fires (`reds` all true on every seed); the planted DUP, HELDOUT, WIDTH,
  VOCAB, INSTRUMENT (and their K1g twins, except on 15001, below) meet on, ok and off-flagged.
- R2-c4: structural moves and comparator controls.
- R2-c6: B, K3, K4, and K3_phase TRUE (a real check of the brain now that the clock fix has landed); c6_k3_split night and
  rest both equal.
- R2-c8 and FAILWRITE ok. Every K1g chronology read is scored and clean. K1g_POS moves on every seed (P3's load-bearing arm).

## Finding 1 (every seed, deterministic): the REORDER and MISSING "off" arms cannot isolate the reader guard

With the shared reader's guard for that kind turned off, the restore is still refused at reconcile by a second guard:
- REORDER_off and K1g_REORDER_off: `ValueError: R2 incomplete final cursor`.
- MISSING_off and K1g_MISSING_off: `ValueError: R2 checkpoint canonical prefix digest mismatch`.
So `guard_off_flagged` is False, the instrument counts these arms incomplete (MAJOR-4: an off arm fires only unlatched), every
seed reads INVALID, and K1g:REORDER and K1g:MISSING fire on no seed (halt, R2-c3 / P8). This is MINOR-1's dev fact ("which guard
refuses each kind"): for these two kinds the checkpoint binding (cursor + canonical-prefix digest) refuses as well as the reader.
The mechanism refuses both faults (the `_on` arms refuse); what is missing is an off arm that shows the reader's own guard is
reachable. Not a restore defect. Ruling owed (reviewers): re-construct those two off arms so the plant survives the binding, or
record the binding as the refuser for REORDER/MISSING (dated amendment, bar-neutral or not).

## Finding 2 (seed 15001 only): R2-c7 differs because a prototype recruited in the killed session is lost

On 15001 the twin recruited a 5th prototype (category 4) in session 2. K1g kills inside `_flush_growth`, which runs before
`_flush_prototypes` in the night's persist block (engine/brain.py:4038-4041), so the prototype was never flushed. The restore
has 4 prototypes; the percept event for category 4 is refused as `vocab` (the stale-prototype guard working as built), so the
hydrated buffer has 33 pairs against the twin's 35, `_categories` [0..3] against [0..4], and the refit's beta differs. Knock-on
on 15001 only: the K1g HELDOUT, WIDTH, VOCAB, INSTRUMENT `_on` arms carry the extra `vocab` refusal, so `guard_on_ok` is False.
This is evidence section 1 item 9's known hazard ("a prototype recruited after the last flush is lost on a crash and its id is
reused"), now seen at R2's own kill point: R2-c7 (exact equality, every seed) is RED on 15001 by the mechanism, not by the
instrument. On the other 7 seeds the restore holds the same prototype set as the twin (4, 5 or 6 prototypes),
i.e. every prototype was flushed before the kill; buffers equal. Ruling owed (reviewers, then possibly Luan, since the fix
touches what the live brain persists): e.g. flush prototypes before growth, or journal prototype recruitment as a learner event
so hydration can rebuild it, or declare the kill point's scope.

## Not done here

D1 item 4 (the f2534a94-parent `_sleep_tick` equivalence, RUNBOOK item 3 step 4) needs the owner's machine files. K0/K1 lake-byte
figures were not re-measured (only needed before quoting). Whether this cloud reading replaces the machine dev run is Q2 (open).
