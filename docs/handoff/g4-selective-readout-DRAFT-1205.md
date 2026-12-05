# DRAFT -- a selective taught readout: measurement rule, research, options (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B. No engine code changes. Evidence that raised it: G4 Part D's dilution sweep
(specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md, RECORD 10:10Z): with the two solving units
present, G3's taught learner (canonical incumbent, plasticity stack OFF) solved c1d on 8/8 seeds alone, 6/8 beside 8
random units, 5/8 beside 26, 0/8 beside 52, 2/8 beside 104. Rates with 95 % Wilson intervals: 6/8 = 0.75 [0.41, 0.93],
5/8 = 0.63 [0.31, 0.86], 0/8 = 0 [0, 0.32]. 6/8 at D = 8 misses the 7/8 bar by one seed; "any dilution breaks it" is
NOT measured. Every number is stack-off and provisional until re-read on G2's repaired stack.

## 1. Step 2 measurement -- rule written before any run (pre-data)

Question: does the real loop's own selection remove the dilution, and is the failure dilution or starting state?

- Problem c1d; canonical incumbent, stack OFF (G3's C16 condition); one attempt of E = 400; G3's ArmLearner with
  allowed_block (10400, 10600). Seeds: random-decoy block 10446-10469 (board line 64; D = 26: 10446-10453, D = 52:
  10454-10461, D = 104: 10462-10469) runs P0, R, RS; loop-produced block 10470-10493 (own claim; D = 26: 10470-10477,
  D = 52: 10478-10485, D = 104: 10486-10493) runs P0, L, LS. Within a block the cells of a seed are paired by seed.
- Cells, per seed:
  - **P0**: the two witnesses alone (the seed's own start-state control).
  - **R**: witnesses + D random expressible decoys (r6 rule), no selection. Labelled "random decoys".
  - **RS**: R's 2 + D units after the loop's selection rule, top m = 9 kept (G3's batch).
  - **L**: witnesses + D candidates the loop itself produces (G3's `targeted_source` with k = 1: trace-trained
    against the bare learner's current residual, nothing selected), no selection. Labelled "loop-produced".
  - **LS**: L's 2 + D units after the same selection, top 9 kept.
  - The selection rule is the loop's: Eq. 6 contribution on the validation presentations against the learner's
    current residual (`targeted_source`'s score), ties to the lower unit_id. The witnesses' ranks are recorded.
- Readings (per D and per decoy source):
  - **Selection dissolves dilution** at D iff its S cell (RS or LS) solves >= 7 of 8.
  - **Dilution vs starting state:** seeds where P0 solves and R (or L) does not count as DILUTION; seeds where P0 also
    fails count as START STATE. Reported as counts; no contrast is read.
  - Rates reported with 95 % Wilson intervals. Nothing here decides T2, a G3 arm, or a design; it informs the note.
- Disclosed before the run: a units-only smoke (no teaching, no read) on G3's exposed dev seed 9000 checked that the
  loop-produced candidates and the selection run (26 candidates in 2.2 s; witnesses ranked 7th and 8th of 28). The
  learner's starting state is not reset or restarted in any cell (restarts would count against G3's attempt cap).
- Not answered here, named: (B) "real admitted units that failed to help" from a full GrowthLoop run, and the loop's
  sleep-time prune, need G3's loop on a problem the incumbent cannot solve; L is the nearest cell the cloud can run
  now. G2's repaired stack: every number is re-read after it lands.
