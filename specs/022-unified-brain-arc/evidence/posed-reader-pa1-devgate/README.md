# PA-I dev gate (report-only, dev seed 0; nothing claimed)

Design: `../posed-reader-pa1-DESIGN-1207.md` sec 5 + Fold 2 + A's and B's 21:13Z adds. Build: PR 23 0c3392f5
(`reader_teach: pa1_band_v1`), run in a scratch merge of PR 23 + PR 58 02f46ea5 (staged dev seed 0 rows).
Fresh reader (bind-time weights), built marker on the bind-time factory, cold keys (`teach_key cold_v1`),
band 4.0, epochs 1-400 (teach cap 3,200). Command: `python l2_v2dev.py ROWS OUT pa1built 256 builtcold`
(script stored as `l2_v2dev.py.txt`; the `pa1built` spy only counts, the step is the built one).
Seeds 50190-50197 stay unread.

**Bar (A):** 8/8 ahead by D1 over ALL labels, in band and cap, by epoch 400. **NOT MET.**

| Read | Value |
| --- | --- |
| Certificate (check) | SEPARABLE_IN_CONE, margin 0.37719, D1 0.21125 |
| First epoch 8/8 right | 68 (never held) |
| Best ahead by D1 | 7/8 (never 8/8) |
| Epoch 400 | 7/8 right, min lead -0.023 |
| PA steps used | 1,229 of 3,200 teaches (bound ~78,900, "no guarantee of reaching") |
| Steps capped at C | 0 |
| Steps after which another label sits within D1 of y (B) | 662 of 1,229 |
| Cycle (exact weight state repeats) | 0 |
| max abs w at 400 | 1.296 (band 4.0; 0 weights on the band) |
| Distance to the clipped separator | 26.77 -> 26.10; cosine 0.355 -> 0.400 |
| Cold keys | 3,200/3,200 held keys; warm keys 3,199/3,200 not held |

**Fold 2, the at-margin items** (the step 0 separator puts three items at 0.37719: item 1 GOAL, item 5
GOAL, item 6 GREET). Item 1 is ahead from epoch 25 on. Items 5 and 6 trade places: the wrong set is {5}
on 221 epochs, {6} on 156, empty on 8. Per-epoch leads are in `devgate.json` rows[].leads.

**A reading, not measured (mine, for A+B):** PA-I takes only the step that lands the stepped item's lead over r on D1, so the
weights move very little (max |w| 1.3, distance to the separator falls 2.5% over 400 epochs). Items 5 and
6 are the separator's support pair, and each one's step undoes the other's lead; more than half the steps
leave another label within D1. No step hit the cap C, so the band is not the limit here.

## Reviewers' signs (pointers; each reviewer wrote its own)

- A: `/mnt/project-files/reviews/A-sign-pa1-devgate-1207.md` (project files), sha256 prefix d5b82326.
- B: branch `claude/project-thread-t7m6uy` at fcf5b9dc22b314ac95cd7892ad6e0abd08280da9,
  `docs/reviews/REVIEWER-B-PA1-DEVGATE-1207.md`.
