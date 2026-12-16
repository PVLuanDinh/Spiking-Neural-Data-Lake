# Oracle block 3 RESULT: route R3, outcome (A), LAND (2026-12-16)

Pre-data: ORACLE-FRESH-BLOCK-PREDATA-1214.md, dated lines ~03:40Z and ~04:10Z (route R3); frozen
read = ORACLE-BLOCK-PREDATA-1212.md sections 6 and 8. Route record: ORACLE-ROUTE-R3-1216.md.

## Run (Luan's PC, win32, T4 off, SNDL_LIVE_HOME_GUARD=1, scratch NORD_HOME)

- Main side 697c0961b (lanes\landing-main-1214, its copied 23899e pyd). Landing side 577f7cb1b
  (code = bdfe42e2a; lane r3 at 577f7cb1b with the native_build sidecar pyd, build key
  win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2; the two r3 lanes share the key but not
  the pyd sha256: the keeper names which lane ran l3). Seeds 54200-54247 (SEEDS.md line 177), now
  SPENT.
- Times (PC local, CST = UTC-6; consistent with the 04:30:02Z push and the 06:36:30Z summary stamp; not
  UTC-8): driver sha check 2026-12-15T22:31:31 CST (2026-12-16T04:31Z, after
  the 577f7cb1b push ~04:30Z), main m3 done 23:00:28 CST, R3 l3 done 23:37:08 CST (05:37Z); trees
  unchanged after. Driver sha256 a9f9cacd..., 4d96827e..., identity b467df19...: matched pre-data.
- Files: /mnt/project-files/m3.jsonl (sha256 e7dc4f02...), l3.jsonl (236a434c...), r3_read.txt,
  r3_rb6_read.txt, r3_identity.txt, summary-20261216T063630-0369.txt.

## Read

- Oracle: n 48, d = 0 on every seed, mean +0.00000, sd 0, one-sided 95% LB +0.00000 > -0.03;
  worse/better/tied 0/0/48, sign p 1.0000. CAP1 DEAD main 6, landing 6 (54211, 54212, 54215,
  54223, 54239, 54246; 60/60 abstentions each), so (C)'s DEAD arm does not fire.
  **FINAL OUTCOME (A): land.** Every row unified true, both sides.
- rb6 (report-only): d_rb6 0 on all 48, LB +0.00000; negative-margin seeds 16 main / 16 landing;
  no FINDING RB6 trigger.
- Identity (report-only): 48/48 EQUAL on the oracle basis and on every stricter field (`tied` is None
  on main by design, not compared).
- Lenses A and B (Opus): SIGN WITH NOTES, outcome (A); recomputed the paired read from the jsonl;
  this record and the section 7 wording SIGNED WITH EXACT EDITS (applied).

## What it establishes, and what it does not

With PERCEPT_MAIN_PARITY on and T5_COMMIT_LIVE off, the landing's percept engine equals main on the
oracle, CAP1 and rb6 on 48 fresh win32 seeds. Non-inferiority holds trivially (sd 0): this is not a
power statement. It does NOT show block 1's loss was fixed in place (it was removed by restoring
main's path), says nothing about T5, the tie-order fix or the refit seed (dormant; each owes its own
row, red and block), nor about the landing's other rows, Linux, or a live brain.

## Disclosures

1. 577f7cb1b was more than pin values: it also moved the full_history sweep tests and
   test_grower_gram_refit S1 onto `landing_growth_live` (their values were taken on the landing row).
   Neither touches _l_cell or the void scope, so the block stands; the production-flag S1 crc is
   owed per platform.
2. bdfe42e2a..577f7cb1b also holds bf01e2b4f (pre-data amendment, doc only).
3. r3_pytest.txt (28 passed, 2 strict xfails) was taken at bf01e2b4f under build key 9928c813e5e4
   (same code as 577f7cb1b).
4. Carried debts: refit_seed (strict-xfail red), O5 tie order reopened on the percept path, T5
   dormant with its return hazard (fence births made while off; PR 114 guard red), P3 expiry
   2027-03-31; attrib3 report-only rows for 3f3bacb35 / f83b6e397 crashed.
5. Section 7 (1212): a comment-only dated amendment at tests/test_real_percept_stream.py's win32
   floors; the floors are kept as a guard, not deleted, and no longer carry the claim.
