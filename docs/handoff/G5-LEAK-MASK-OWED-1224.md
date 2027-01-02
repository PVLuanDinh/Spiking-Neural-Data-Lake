# Owed for the slow-leak mask on the brain's reservoir (G5, dated 2026-12-24)

## 2027-01-02: the slow quarter is removed. Not needed beside the units
The comparison that was to decide it is done: docs/handoff/g3-memory-plan-0102/ (PR 370), RESULT-SECOND.md, signed by A and B, and the counted run in count/RESULT-COUNT.md, signed by A and B (15:06Z, PASS). Alif units alone and
alif units with the quarter both made no mistake (offline, 48 used seeds, MIXED and NEW WORDS); the counted run then passed with grown alif units alone (28 of 28). So the quarter is **not needed beside the units**. It didn't fail: its own reads (row 3 and PR 311) stay signed MET. No feed made for slow
neurons was tried.
- Removed: `make_brain(slow_quarter=)`, its mark and its refusals, and then the mask under them (`slow_units`, `slow_unit_mask`, the kernel's `unit_decay`), which had no other use.
- **The last commit on main that holds them when this was written is f9fccb6de.** The evidence scripts below and beside PRs 150, 251, 311 and 370 run there, not here.
- A saved home that was made with the quarter is refused by name at its start (SLOW_QUARTER_HOME), before anything is written; that commit opens it, with `slow_quarter=True`. No live home ever had it. At the landing, the last commit of main before the removal is named here too: a home made by a later version may hold records that f9fccb6de can't read (B).
- Row 1 (a no-harm read of R on that pool) is closed NOT TESTED: the pool it asks about is gone. It is not "met" and not a null result.
- **How it may come back (A and B, 2027-01-02):** if the alif units leave the engine, or a brain that grows no memory units has to hold a word over many turns, the slow quarter may come back from that commit, by a new text.
- It never lands on main before PR 370.

Everything below is the record as it stood before.

The mask gives a quarter of the pool's units a decay of 0.99 (`slow_units` in engine/brain.py). It is OFF: no
brain is made with it. The evidence and both reviewers' rulings (A and B) are in
specs/022-unified-brain-arc/evidence/g5-leak-live-pool-DESIGN-DRAFT-1221.md, sections 16 to 20, with the scripts and rows in
g5-d1-cg-1215/leak-live-pool-row/ beside it. Those files are copies from draft PR 25, which stays unmerged.

| # | Owed | Status | Owner | When |
|---|---|---|---|---|
| 1 | A no-harm read for R (the rank-code reader) with the mask on, on a multi-turn problem that R solves | NOT TESTED, PARKED 2026-12-24. Never "met", "no harm" or a null result | the G5 thread | before any home has both the mask and an R bind; decided again by 2027-04-30 (was 2027-02-28; A and B, 2027-01-01: the last renewal, same date as the switch) |
| 2 | Two refusals, each with a failing test first: (a) the mask is refused while a reader without its own no-harm pass is bound; (b) such a bind is refused while the mask is on | **BUILT 2026-12-29**, with the switch (section below); the live home still refuses it | the G5 thread | done |
| 3 | Both slow-leak results for vrls read again with vrls160: the gain at 64 fillers and no-harm at 16 fillers | **MET 2026-12-28 for vrls160, signed by A and B** (g5-leak-vrls160-1228/BLOCK-RESULT-1228.md; seeds 261401-261416, 480 lessons): 64 fillers 0.654 to 0.936; 16 fillers 0.984 to 1.000. One problem (i.S1C0), 256 units, on batch 14's code; on main 0b5926467 all 27 practice and fixture rows repeat byte for byte. The mask stays off. Before that: the results of 2026-12-24 (64 fillers 0.613 to 0.941; 16 fillers 0.996 to 1.000; seeds 261051-261066, 240 lessons) were read with the old start, P = I, and stand for that reader only. Landing vrls160 first departs from the reader benchmark plan's section 7, where a row passes with the winner before the old reader goes (ruled by A and B, 2026-12-27) | the G5 thread | done |

Readers without their own no-harm pass today: R, event.v1/raw, ticks2 and
the grid readers. vrls had one with its old start, on i.S1C0 with 16 fillers and a 256-unit pool
only; vrls160 has one there too (row 3) and is not live. Turning the
mask on also needs its own ask to Luan.

Added 2026-12-29 (reviewer B), row 3: 0.936 is for four filler words at one fixed length. With 24 filler words it is 0.822 in practice (g5-leak-vrls160-1228/BLOCK-RESULT-1228.md).

Corrected 2026-12-25 (reviewer A): row 1 called R "the rank-code reader a live bind carries". At main ff35cfead a live home can
make no new posed bind with any reader: READER_RULE_LIVE asks for label_margin_v1, and READER_RULE_DORMANT refuses it there.
What is owed does not change.

## 2026-12-29: the switch is built, off, with its refusals
`make_brain(slow_quarter=True)` gives a NEW home's reservoir the slow quarter (0.25 at 0.99, no other mix). Nothing in the engine passes it. Its tests: tests/test_slow_quarter.py.
It rests on the read signed by A and B on 2026-12-29 (draft PR 311, 48 fresh seeds): MET "only for new brains, for reads from rest, and for events of up to about 80 steps". Each limit is held in code:

| Limit | How it is held |
|---|---|
| only new brains | SLOW_QUARTER_HOME: a home made without it is refused with it, and the other way round, before the boot writes. The home carries a mark from its birth, so it stays a slow home even if its reservoir's record is lost. If the mark is damaged, a reservoir record that says slow refuses the plain boot too (reviewers E and F). If neither can be read, nothing names it: the home boots on the plain pool |
| 256 units, none joined | SLOW_QUARTER_JOIN: no unit joins or leaves its reservoir |
| only a reader with its own no-harm pass (row 2, a and b) | SLOW_QUARTER_READER: only event.v3/vrls160 is built on that pool, at bind, replay and restore alike. The rank reader, event.v1/raw, ticks2 and the grid readers are refused by name |
| from rest | nothing to refuse: every posed read already runs on a reset copy of the reservoir (`reservoir_fork`), and nothing reads the waking pool. Whoever first builds a read of the waking pool refuses it in such a home, in the same commit |
| at most 80 steps | SLOW_QUARTER_EVENT: one turn is one step, so an event of 81 turns or more is refused before its row is written, never cut short |
| no live use | SLOW_QUARTER_LIVE: the live home refuses it until Luan's own yes |

**Row 1 stays parked:** R can't be bound in such a home, so its no-harm read isn't needed for the switch. It is needed before R may be let in.
**What such a brain can't do today:** use what still reads through R or event.v1/raw. That is growth on failure (G3), the composite readers (G5's cq.and), G9, G10 and the grid tasks.
**Not covered by the read:** a pool other than 256 units and a whole brain living with it. 
**On a live home it would do nothing today** (A, 2026-12-29): its only reader is event.v3/vrls160, and READER_CODE_LIVE refuses every coded reader there. A yes to the quarter alone changes nothing in a new living brain; it needs a yes to that reader too. So Luan isn't asked now (A and B); Luan is told the result.
**What opens it (A and B, 2026-12-29):** a comparison in the plan that G3 owes by 2027-02-28, on MIXED and NEW WORDS: grown units with memory (PR 264, read through vrls160) on today's pool, the slow quarter without growth, and both together. Used seeds first, after PR 264 lands. If the units alone do as well as both, the switch goes at its date. Without a read that favours it by 2027-04-30 the switch and its refusals go (was 2027-02-28; A and B, 2027-01-01, the last renewal). They go on 2027-02-28 already if neither G3's plan nor the memory plan names the switch.
event.v1/raw gets no registered read and stays refused: a look on spent seeds (g5-slow-quarter-1229/RESULT-rawlook-1229.md) saw no harm above the limit, a likely small loss, and no gain.
**Landing it** changes readout/posed_problem.py, a file of the save's receipt: every solved posed problem saved by an older build, with any reader, is refused at the next opening (G9_CODE_CHANGED), with its lessons kept. That is not new; every landing that touches one of those files does it.

## For whoever chooses the live reader
On the brain's own pool with NO mask, R taught by label_margin_v1 does not reliably solve i.S0C0, whose answer is in the last
turn, once 16 or 64 filler words come first: best mean score 0.85, and at most 3 of 8 seeds solved, up to 400 epochs. This is
practice on 8 used seeds, not evidence. It is a limit of R, not of the mask (section 19.6 of the design).
