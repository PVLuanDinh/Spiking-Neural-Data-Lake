# Oracle paired block -- RESULT (2026-12-12 08:42Z): OUTCOME (C), landing waits

Pre-data: ORACLE-BLOCK-PREDATA-1212.md (A froze dc2310700, B froze 1f213ea04; driver sha256 3eff7aab...,
read script 9eaa241e...). Win32, real packs, T4 forced off. Landing bc0577d8c vs main 6380fd807, paired
on seeds 51000-51047 (n = 48, now SPENT). One read (landing lane, relayed by the coordinator 08:42Z).

## Read

| read | value |
|---|---|
| mean d = oracle(landing) - oracle(main) | -0.0198 |
| one-sided 95% lower bound | -0.0344 (<= -0.03, the CHOSEN margin) |
| split (landing worse / better) | 16 / 4, one-sided sign test p 0.006 |
| all-tie fired rows (oracle arm) | 0 both sides, so the tie fix carries none of d (d0 = d) |
| CAP1 DEAD (silent or all-tie, like for like) | main 8 / 48, landing 0 / 48 |
| rb6 history margin, paired d_rb6 one-sided 95% LB | -0.035 (< 0) |

FINAL OUTCOME (C): lower bound <= -0.03 -> LANDING WAITS. Scope: landing vs main AS SHIPPED; the block
does not attribute the loss to one commit.

## Ruling (reviewers A+B, relayed 08:42Z): a FIX ROW, not a revert. Owner: PR 23's owner.

- FIX ROW "refit candidate streams" (named): the win32 bisect (finding-t4-oracle-1212.md) moves the
  oracle at c2418a746 (per-(seed, batch id) refit seed), e0478c561 and 39d750a9a. Steps: (1)
  attribution on the 7 largest-move block seeds (51034, 51038, 51041, 51016, 51010, 51006, 51019) at
  each of the three commits and its parent, DIAGNOSIS ONLY (spent seeds); (2) why-look (B) on
  51034/51038/51041/51016: do refit draws repeat or correlate across refits (recurring batch ids
  handing out one stream); rb6 shares it (it flipped at c2418a746 too); (3) candidate (B):
  deterministic seeding keyed so each refit gets a distinct stream (e.g. SeedSequence over (seed,
  batch id, refit index)); restart must still equal live, with the R2-c7 and Y7 reds green; (4)
  re-read on a FRESH paired block under the same frozen read rule, new seeds claimed. FIXED = lower
  bound > -0.03, with CAP1 DEAD at or below landing's 0/48 (report-only), per A.
- RB6-HISTORY-MARGIN: LB < 0, so its fix row is owed BEFORE the first live restart on this build and
  the restart ask names it. It shares the why-look.

## Disclosed

- DEAD GAIN: landing reads 0/48 CAP1 DEAD against main's 8/48 (like for like). The landing tree's
  changes remove dead-readout cells that main carries.
- MAIN KEEPS THE REPLAYING-STREAM DEFECT until the fix lands: on main every refit is seeded with the
  engine seed alone, so each refit replays one candidate stream (an adopted row can be drawn and win
  again: identical units, record one-grower-t2t3-admission-1205.md section 10, dev seeds). Landing waiting does
  not make main free of it.
- The per-seed floors (ORACLE_WIN32_T4OFF_FLOORS) stay a tripwire only; the dated amendment that
  replaces them with the block bound waits for the fix row's fresh block.
