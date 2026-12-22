# POSED-READER BAND stage A: dev, spent seeds, not a reading

- Run: driver `tests/posed_reader_band_stageA.py` at **0d1b5f827**, from the tree at 8d53d482 (sec 11 record only
  on top). This is the pre-merge driver, with no teach cap: "no teach cap in this stack (pre-merge); the cap is
  400 epochs, equal to the driver's L1/RR2 teach length; L2 shows the band alone".
- Seeds: 50182-50189, all spent by PR 57's run.
- 88/88 jobs ran, in pieces across container restarts. The driver resumes finished jobs; an unfinished job
  re-ran from its start.
- Reading: `tests/posed_reader_band_stageA_read.py out jobs.tar.gz(PR 57)` gives `summary.json`. Raw rows are
  in `jobs.tar.gz`.
- Comparison: PR 57's spent rows, `posed-reader-rule-run-50182/jobs.tar.gz`, run on the same seeds with no band.

## 1. Instrument check (sec 11 line 3), read first

Clipped > 0 on every L2 job (16/16: 60-136 synapse clips) and on L1 for seeds 50182, 50183, 50184, 50186, both arms
(73-873). Zero on none. **No instrument fault.**

## 2. Stop rule (sec 8 Q3)

L1 RSTDP_D reaches the D1 floor by 400 on **8 of 8** seeds (first floor at epoch 196-240). The stop does not fire,
so stage B may be asked.

## 3. Beside PR 57 (no band), same seeds

| job | band (this run) | PR 57 (no band) |
|---|---|---|
| L1 twin, 4 seeds that crossed 4.0 (50182/3/4/6) | SOLVED-HELD, first floor 224/240/224/232, max \|w\| held at 4.0 | 50182/4/6 SOLVED-HELD at 314/257/251, peak 14.1/7.9/6.5; 50183 SOLVED-THIN, peak 24.0 |
| L1 twin, other 4 seeds (50185/7/8/9) | clipped 0; rows byte-equal to PR 57 except the added band/clipped fields (checked on 50185, 50187) | same verdicts, floors 211/196/200/196 |
| L2 xor, 8 seeds x 2 arms | NOT SOLVED, GROWTH; max \|w\| reaches 4.0 and stays there | NOT SOLVED, GROWTH, peak 4.93-5.69 |
| L3 composite, 16 | PATH SHOWN-HELD 16/16, max \|w\| 0.70-1.65, clipped 0 | PATH SHOWN-HELD 16/16 |
| C1 (unmarked, no band) | CONSTANT 2/4 16/16; rows byte-equal (checked on 50182) | same |
| RR2 plain/port | held 16/16 | 14 held, 50183 VOID (P1 not at the D1 floor by 400) |
| RR3 | held 8/8 | same |

Verdicts that changed: L1 50183 goes from SOLVED-THIN to SOLVED-HELD (both arms), and RR2 50183 goes from VOID to
held (both). RR2's P1 lead at solve moves on 50182/4/6, all still above D1. As in PR 57, the two arms give
identical L1/L2 rows.

What this does not show: L2's bound comes from the band alone. It says nothing about solving xor, which still
fails as in PR 57. These are spent seeds, so none of this is evidence. Stage B (fresh seeds, PR 57's cap merged)
needs A and B.
