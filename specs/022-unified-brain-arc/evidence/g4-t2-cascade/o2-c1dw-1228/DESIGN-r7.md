# G4 T2 positive control, r7: earned credit on the wide problem (2026-12-28)

Status: signed by A and B, built behind a switch that is off by default. Counted run done 2026-12-28 (`RUN-10410.md`).
Sections 1 to 6 were written before it. Builds on DESIGN-PCX-1214.md (section 7 stays in force except where section 4 below changes it), on the
O2 arm (PR 127) and on `o2-power-1221/DESIGN-r2.md` (PR 143).

## 1. Question
T2 asks whether H01's wiring kernel beats its position-shuffled twin on growth. T2 may only be read once a control
with a KNOWN right kernel separates. That control has read REFUSED since Dec 5: the learner cannot pick a useful unit
out of a crowd. Can earned credit (O2) do the picking on a problem with 256 taught texts?

## 2. What r6 got wrong, and what was not its fault
r6 (Dec 18) read "L1 LIMITED on c1d": PORT solved 0 of 4. Three separate causes, found today by reading and practice:
1. **Too few texts (r6's own finding, stands).** On c1d a cell unit fires on 8 of 32 texts, which chance reaches.
2. **The run stopped before a credited unit could be used.** An attempt was taught, then reviewed. With budget 2, a
   unit adopted at the last review never got a taught attempt. Seed 10580's row shows unit 1001 adopted, then CENSORED.
   So "PORT 0 of 4" does not show that an adopted unit fails to solve.
3. **One of the two witnesses cannot earn, by arithmetic.** The OR unit fires on three cells, one of which has the
   other label: its trace tends to 2/3 - 1/2 = 0.17, under theta = 0.2875, whatever the number of texts.

## 3. The sham in r6 was not a sham
`o2_sham` paired each error with the spikes of the item a fixed ROTATION away in sorted text order. Sorted texts sit
in (p, q) blocks, so a rotation often moves a whole cell onto another whole cell, and the shifted unit is still pure
for one label. Share of rotations that leave the (1, 1) unit at least 90 % pure: 55 % on c1d, 60 % on c1dw.t64. In
practice (seed 10581) the rotated sham adopted the cell unit, on the wrong label. **Fix:** a seeded random permutation.
Over 2,000 permutations on each of four seeds the purity never passed 0.72. No counted result used the old sham.

## 4. Changes from r6
| | r6 | r7 |
|---|---|---|
| Problem | c1d, 32 texts | c1dw.t64, 256 texts, certified CAPACITY exactly (g10-large-item-kind-DESIGN section 10) |
| Witness pair | OR, AND | detectors of cells (1, 1) and (0, 0), both label GREET |
| INCAPABLE pair | one word slot each | the same rule on the new pair |
| Floor, cap | not frozen | 64 distinct texts, 1 epoch (power design r2, section 12.3) |
| Windows | 1 (more only after another unit's adoption) | up to 3, back to back |
| Review | every 40 epochs | every epoch while a unit is on probation |
| Attempt of 40 epochs | after every admission | only after an adoption |
| Sham | rotation | permutation |

- **Three windows.** P_MAX = 0.01 / (9 labels x 3 windows) already pays for three. This departs from the pinned O2
  text (7.6), where a second window needs another unit's adoption. A and B must accept or refuse it.
- **No attempt without an adoption.** An unadopted unit's outputs are masked at zero, so the learner reads the frozen
  code alone, and the exact certificate says no weights on that code solve the problem. The skipped teaching cannot
  have solved it. It changes the learner's state at later windows, which is why section 5 looks at every epoch.
- **Alignment.** Every window opens at an epoch's start and each epoch teaches each text once. So the random-phase
  problem of the power design (section 12.4 there) does not arise.
- Unchanged: theta 0.2875, T = W = 64, warm-up 256, K = 2, `keep1`, the planted record (30 um, 9e3 per mm^2),
  budget 64, the five cells, the reading rule and its licence, c1d's rows (pinned digests).

## 5. Practice results (NOT COUNTED; seeds 10580-10583 spent, `dev/`)
- **PORT:** solves at U = 1 on 4 of 4, held-out texts right on 4 of 4. Two of the four needed the second window.
  Before windows were retried it was 3 of 4 (the unit on 10583 was refused in its only window).
- **PORT under the repaired sham:** 0 adoptions on 4 of 4 (run with one window each).
- **Every window of 80 epochs** (`windows_dev.py.txt`, the ungrown learner): a cell detector earns in 79-94 % of windows,
  never on a wrong label. The OR unit never earns.
- **Real decoys, real learner:** 3,992 decoys x 80 windows, 0 earn. The windows of one decoy are not independent, so
  this bounds the rate per decoy at 1.2e-3 (99 %), no lower. The bound that decides is section 6's.
- **Full cells, budget 64, one seed (10580):**

  | Cell | Result | Adopted |
  |---|---|---|
  | CORRECT | solved at U = 10, held-out texts right | 1 |
  | POS-SHUFFLED | not solved in 64 units | 0 |
  | INCAPABLE | not solved in 64 units | 0 |
  | CORRECT under the permuted sham | not solved in 64 units | 0 |

  One seed: it shows the cells run and the controls hold there, not that the control separates. A cell that never
  solves takes about 17 minutes on one core, so a counted run (8 seeds, 6 cells) is about 3 hours on 4 cores.

## 6. Chance side (`null256.py.txt`)
200,000 independent decoys in each of 125 planted states and unit sizes, three windows each. The array version agrees
with `O2Gate` itself on 1,500 of 1,500 draws, 650 of which earn. Bound: 0.01 / 9 per label over all windows.
**Holds.** Worst cell: every text answered wrongly (a = b = 128), a unit on 64 texts, 23 of 200,000 earn. The 99 % upper
limit is 1.8e-4, six times under the bound (`null256-200k.json`).

## Sample size (P1)
- Primary read: d = U(POS-SHUFFLED) - U(CORRECT), paired, S = 8, the frozen rule of DESIGN-PCX section 7.
- Effect: from the wiring draw alone, with no learner (`power_reach.py.txt`, the 32 exposed reach seeds 10500-10531). The
  median first witness is unit 15.5 for the right kernel and beyond the budget for the shuffled one. The budget runs
  out on 2 of 32 seeds against 25 of 32.
- Power: resampling 8 of the 32 pairs, the rule reads SEPARATES in 98.8 % and never has under 4 solved CORRECT seeds.
  That assumes a drawn witness is kept, credited and solves. A cell detector earns within three windows with
  probability about 0.997 (0.86 a window, taken as independent), so the assumption costs little.
- PORT's bar of 7 of 8 passes with probability above 0.99 at that rate; at one window (0.86) it would be 0.69.
- S stays 8.

## 7. Reading, and what it may say
- PORT bar, INCAPABLE censored on every seed, at least 4 solved CORRECT seeds, then the contrast. As section 7 of
  DESIGN-PCX.
- Added, the sham (CORRECT under `o2_sham`, same 8 seeds, three windows). REFUSED unless all three hold: it adopts
  nothing on at least 7 of 8 seeds, it kept a witness on at least 6 of 8, and it solves on none. By section 6's
  worst cell, a 64-unit run adopts by chance in at most 10.6 % of runs counting all nine labels, and 2.4 % counting
  the two the problem uses. At 2.4 % a clean arm passes 7 of 8 with probability 0.99, and at 10.6 % with 0.80.
- VOID on any solve by the frozen code alone, because that contradicts the certificate.
- **SEPARATES may say:** with a known right kernel at the planted density, wiring by distance reaches a useful unit
  sooner than the same units shuffled, and earned credit turns that into an earlier solve. It lets T2 be designed.
- **Only for units that are pure for one label** (B). A useful unit such as an OR of cells cannot earn at this theta
  (section 2.3), so a kernel that mostly delivers such units would read as useless here. T2's own text must say so.
- **It may not say:** anything about H01's kernel or density (this is 30 um at 9e3 per mm^2, all excitatory); that
  growth finds cell detectors by itself (they are planted); anything about combining, delays or layers; or that the
  posed reader needs growth (c1dw is separable on its 256-line code).

## 8. Decisions by A and B (2026-12-28, 03:17Z)
1. **Three back-to-back windows: accepted.** Dated amendment to the O2 text, 7.6: "2026-12-28, for the G4 T2
   positive control on c1dw.t64 only: a second and third window follow an unearned one without another unit's
   adoption. The cap of three windows and P_MAX are unchanged." It is written here because the code pins the bytes
   of the O2 text.
2. **No attempt before the first adoption: accepted**, with the two checks in section 9.
3. **The new witness pair: accepted**, with the limit in section 7.
4. **The sham rule: accepted**, as section 7 now states it.
5. **Seeds 10584-10591 stay closed.** Practice only on 10580-10583 and exposed reach seeds.

## 9. What A and B asked for, and the practice reading (written 2026-12-28, before that reading ran)
Both sign with changes. Built in this commit:
- **After an adoption, probation epochs count** (B). The reader is then no longer the frozen code, so ten solved reads
  in a row are a solve at that unit. Before any adoption, the same reads void the run, and so does a solve by the
  ungrown learner's own 40-epoch attempt (A). That attempt is run once a seed (`FROZEN`), because the ungrown learner
  is the same object state in every cell of a seed.
- **The sham** gets three windows, like the other cells. REFUSED if it adopts on 2 or more seeds (A, B), if it kept a
  witness on fewer than 6 (A), or if it solves on any seed (B). Every closed window records its label purity (A).
- **One reading function and one resumable runner** (`reading_wide`, `wide_campaign`). Seven cells a seed.
- **The rank check** compares all 768 texts, not every seventh (B).

**The practice reading.** All seven cells on seeds 10500-10507, once. Those seeds were exposed for wiring only, and
the sample size above used them. Two rules, both needed before anything counted:
1. B: the reading is SEPARATES. If not, this goes back to A and B, and 10410-10417 stay unspent.
2. A: CORRECT solves on at least 6 of these 8: 10580-10583 and 10500-10503.
If both hold, nothing in the code moves before the counted run.

*Disclosed:* CORRECT on 10500 was started at the earlier code (79a02f9ac) and stopped by me after 12 unsolved units,
before B's changes were built. 10580-10583 ran CORRECT at that earlier code.

## 10. This is the last tuning (A)
- The counted run on 10410-10417 is one try.
- If it reads REFUSED or does not separate, there is no r8 without A, B and a new idea of what fails.
- T2 later uses these settings unchanged. Only the wiring record is replaced.

Every version since Dec 5, all on development or exposed seeds:

| Version | Date | What changed | Result |
|---|---|---|---|
| W1 control (`g4_part_d`) | Dec 5 | learner reads every planted unit reached | witnesses beside 104 decoys solve on 2 of 8: REFUSED |
| O1 contest | Dec 5 | one selection step in the readout | bar not met (12, 10 and 7 of 16), not adopted |
| PL contest | Dec 5 | another selection step | bar not met, not adopted |
| PC-X r1 | Dec 14 | grown units read planted units through links, K = 4, fitted | links lost the witness |
| r2 | Dec 14 | links frozen, K = 1 | no witness drawn in 64 on 10584 |
| r3 | Dec 14 | relays never sources, density 9e3 | CORRECT 2 of 8: REFUSED |
| r4 | Dec 15 | K = 2, keep the best link | CORRECT 1 of 8: REFUSED |
| r5 | Dec 15 | label-blind tie-break | CORRECT 2 of 8: REFUSED |
| r6 | Dec 18 | earned credit, on c1d | PORT 0 of 4 |
| r7 | Dec 28 | this text | practice SEPARATES (section 11) |
| r7, counted | Dec 28 | nothing | 10410-10417: SEPARATES, t = 4.36 (`RUN-10410.md`) |

## 11. The practice reading (2026-12-28, 03:23Z-05:28Z, code 6fbb0fd9f, NOT COUNTED)
All 56 rows in `practice-r7/`, the reading in `practice-r7-reading.json`.

**SEPARATES. Both rules of section 9 hold.** Units until the solve (65 = not solved in 64):

| Seed | CORRECT | POS-SHUFFLED | Difference |
|---|---|---|---|
| 10500 | 65 | 65 | 0 |
| 10501 | 12 | 65 | 53 |
| 10502 | 50 | 65 | 15 |
| 10503 | 2 | 14 | 12 |
| 10504 | 8 | 65 | 57 |
| 10505 | 23 | 65 | 42 |
| 10506 | 41 | 43 | 2 |
| 10507 | 14 | 65 | 51 |

- Contrast: t = 3.40 against the bar of 1.895, 7 degrees of freedom.
- PORT: solved at unit 1 on 8 of 8, held-out texts right on 8 of 8.
- INCAPABLE and INCAPABLE-SHUFFLED: unsolved on 8 of 8 each, although INCAPABLE kept a look-alike unit on 2 seeds.
- Sham: 0 adoptions on 8 of 8, 0 solves, a witness kept on 7 of 8. Purity of those windows was 0.50 to 0.59, against 1.00
  for the same units in CORRECT.
- FROZEN: unsolved on 8 of 8, and no cell solved before an adoption.
- A's rule: CORRECT solved on 7 of 8 (10580-10583 at units 10, 8, 9, 32, and 10501-10503). 10500 drew no witness. The row
  of 10581 is the same at the new code, apart from the new purity field and the time.

**Power (A).** Resampling these 8 pairs 20,000 times and reading with the frozen rules: SEPARATES in 98.3 %, from the
learner's own solve units on both arms (`power_runs.py.txt`). The wiring draw gives the same figure, because every
first witness drawn was kept, credited and solved at its own unit, in all 9 solved rows. So the assumption behind the
sample size held here. Both figures rest on 8 pairs, and the same seeds also fed the figure before section 7
(98.8 %, from 32 seeds). S stays 8.
