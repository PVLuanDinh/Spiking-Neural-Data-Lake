# G4 T2 on H01's kernel: blocked and parked (r3, 2026-12-28)

**Outcome.** T2 can't be read on brains as the engine grows them today. Its result there is REFUSED (insensitive instrument):
never a red, never a pass, and nothing is deleted. Ruled jointly by A and B, 2026-12-28 08:10-08:12Z, on r1 (sha256
14da2ef79960). r2 adds their corrections, the two counts they asked for (sections 5 and 6) and the parking row (section 8). A and B accepted r2
(ea2828820ec9) as the parking text at 08:20-08:22Z; r3 holds the corrections they asked for and the owners' answers.

**Dated line, 2026-12-28 (B):** r7's pass doesn't open T2. It was read at a kernel that shares its reach with about 51 units,
H01's with about 690.

Status: arithmetic and wiring draws only. No learner run, no reserved seed, no H01 file opened. The wiring draws use the
exposed reach seeds 10500-10531. T2's confirmatory block 10400-10407 is untouched.

## 1. T2's question (PLAN-FINAL, G4)
Growth with the H01 prior (position, layer, sign, distance rule), against the same prior with positions shuffled, against
a generic template. Red: H01 does not beat shuffled H01, and then the prior is reverted and the map part of C is deleted.

## 2. Finding 1: r7's control does not cover H01's kernel
r7 passed with a kernel of 30 um on a sheet of 9,000 per mm^2. H01's kernel is wider (Gaussian 21.2 um plus 2.83 times an
exponential of 54.1 um) on a denser sheet (48,020 per mm^2). What matters is how many units share a kernel's reach,
density times the kernel's area: about 51 units for r7's and about 690 for H01's. One useful pair is lost in that crowd.

Probability that growth draws a useful unit at all (`cover.py.txt`, exact per wiring, 32 seeds). "Copies" = how many
units of each useful kind sit together at the growth site.

| Kernel | Sheet | Copies | Budget | Right positions | Shuffled |
|---|---|---|---|---|---|
| r7's | 1,000 | 1 | 64 | 0.95 | 0.22 |
| H01 | 1,000 | 1 | 64 | 0.50 | 0.25 |
| H01 | 4,000 | 1 | 64 | 0.33 | 0.07 |
| H01 | 16,000 | 1 | 64 | 0.28 | 0.03 |
| H01 | 4,000 | 4 | 64 | 0.79 | 0.24 |
| H01 | 16,000 | 4 | 64 | 0.72 | 0.06 |
| H01 | 16,000 | 4 | 128 | 0.90 | 0.11 |

Check on the model: for r7's kernel it gives 0.95 and 0.22. The learner runs solved 14 of 16 and 2 of 16 (practice and
counted together).

So r7 shows that the instrument works. It doesn't show that it would notice H01's kernel.

## 3. What a control at H01's width and density costs
Power by resampling wiring draws (`power.py.txt`), taking a drawn useful unit as solved, as r7's solves showed. Cost
scaled to r7's counted run (2 h 8 min on 4 cores, 8.5 core-hours).

| Sheet | Copies | Budget | Pairs | Power | Core-hours |
|---|---|---|---|---|---|
| 16,000 | 1 | 128 | 8 | 0.35 | 19 |
| 4,000 | 4 | 64 | 16 | 0.91 | 18 |
| 16,000 | 4 | 64 | 8 | 0.85 | 9 |
| 16,000 | 4 | 64 | 16 | 0.98 | 18 |
| 16,000 | 4 | 128 | 8 | 0.96 | 18 |

- With one useful pair no affordable design works.
- With four copies of each (8 useful units together) it works for about 18 core-hours.
  A practice reading first doubles that.
- Not included: four copies means that the learner meets copies of a unit it already has. That was not tried.

## 4. Finding 2: in today's engine a position carries nothing about which problem a unit serves
- Every caller of `growth_loop.make_admission` found in `src` passes one site, `(0.5 / 14, 1.5 / 4)`, and one centre, `(0, 0)`,
  for every problem and every batch. Read on the 60 newest branches by me, on batch 19 plus PR 264 by A.
- **No growth in the engine reads a position (A).** No caller passes `wiring_record`. Links by distance are drawn only in the
  instruments `g4_t2_cascade` and `g9_wiring_freeze`. So T2 needs two things: places that mean something, and growth that links
  to earlier units.
- **The batches lie on top of each other (A).** Each batch of 9 fills the same disc of about 5 um. A brain with 270 grown units
  has about 3.3 million per mm^2 there, against 48,020 measured. H01's rule can't be applied to such a sheet.

T2 on the engine's own grown units would read "no benefit" by construction. That null would be about our placement, not about H01.

## 5. Count 1: how many units of a solved problem hear the same words
`copies.py.txt`, `copies.jsonl`. No learner run. The units are drawn again by growth's own `column_batch` from problem and seed.
For G10's ten brains their file records that drawn and saved units are equal. For the practice brains that wasn't checked.
G10's ten carry the finding alone.
**Read early, disclosed:** the practice brains are to be read only when all are done. Their problems' names and sizes were read now, for
this count only, and the size a problem took (99, 108 or 126) is an outcome of that practice. Seed 9063's two brains were still
growing and seed 9000's weren't in the folder, so 12 of the 16 practice brains are in.

| Brains | Solved problems | Units each | Pure for one label | Different word pairs | Copies of a pair: least, mean, most |
|---|---|---|---|---|---|
| G10's ten | 10 | 99 or 108 | all | 12 of 12 | 6, 8.4, 12 |
| Practice (12) | 24 | 99 to 126 | all | 12 of 12 | 3, 8.4, 13 |

- **Copies are there: about 8, not 1.** Only 2 of 408 word pairs have fewer than 4.
- B was right that a single batch has no copies (9 different pairs). They come from the first growth being eleven batches.
- So section 3's four copies are a cautious figure. This holds for these five-word problems and column.v2 only.
- Still open: whether the learner copes with copies. Two exposed practice seeds must show that before any control is counted.

## 6. Count 2: what would a new unit link to?
`draw.py.txt`, `draw.jsonl`. Exact shares of the drawing weight, no learner.

**Today's placement.** Two solved problems of 99 units, then one new batch, 32 exposed seeds. Share of a new unit's draws that
land on the one earlier problem that it could use:

| Kernel | As placed | Shuffled | No map at all |
|---|---|---|---|
| H01 | 0.4985 | 0.4987 | 0.5 |
| Plain, same half-mass radius | 0.4986 | 0.4986 | 0.5 |

Position does nothing, as section 4 says.

**The best that any placement by distance could do.** One sheet at H01's density, and the useful units are the ones nearest to
the new unit. Layers are left out. Share of draws that land on 8 useful units (one word pair's copies):

| Units in the brain | Problems of 99 | No map | H01 | Plain, same half-mass radius (73 um) | Plain, same 690 units (48 um) |
|---|---|---|---|---|---|
| 198 | 2 | 0.040 | 0.061 | 0.043 | 0.046 |
| 1,000 | 10 | 0.008 | 0.023 | 0.011 | 0.015 |
| 4,000 | 40 | 0.002 | 0.013 | 0.005 | 0.012 |
| 16,000 | 162 | 0.0005 | 0.011 | 0.005 | 0.012 |

- **Our brains are too small for this kernel.** Two problems are 198 units, and H01's reach is about 690. Even perfect placement
  then makes a useful draw only 1.5 times as likely. It takes about 40 problems to make it 6.7 times as likely.
- **What "a plain kernel of the same reach" means is now fixed (section 7).** Matched by half-mass radius, H01 draws about twice as well in
  a large brain. Matched by the 690 units, H01 has no advantage from about 4,000 units on (0.061 against 0.046 at 198, 0.023 against
  0.015 at 1,000).
- **In the best case, shorter always wins (B).** At 4,000 units a plain kernel of 30 um gets 0.029 and one of 20 um 0.064, against 0.013
  for H01. So this table bounds what a placement can do; it can't rank kernels.
- **The order turns with distance (A).** Share on 8 useful units that all lie at one distance, 16,000 units:

  | Distance | H01 | Plain 73 um | Plain 48 um | Plain 30 um |
  |---|---|---|---|---|
  | 0 um | 0.012 | 0.005 | 0.012 | 0.030 |
  | 25 um | 0.007 | 0.005 | 0.010 | 0.021 |
  | 50 um | 0.004 | 0.004 | 0.007 | 0.007 |
  | 100 um | 0.0014 | 0.0019 | 0.0013 | 0.0001 |

- The rival without a map, which links only to a named problem's units, draws from that problem every time. In a large brain
  H01's best case is 0.13 for a whole problem of 99.

## 7. What T2's own text must hold before it is signed (A and B)
1. **A placement rule with a use of its own**, for example finding earlier units for a third problem. It places a unit by what it
   listens to, or beside units whose spikes it could use, and never by the problem's name: a corner for each problem makes
   other problems' units harder to reach, which works against reuse.
2. **Growth that links to earlier units.**
3. **Two more arms, as A and B settled them at 08:22Z:**
   - **A plain kernel with H01's half-mass radius.** It decides what may be said, never the red, which stays H01 against shuffled positions. A win
     allows "H01's shape is better than a bell of the same length", never "H01's numbers are the right ones for the brain". If H01 beats
     shuffled but not this kernel, only "short links help" is shown.
   - **A rival without any map, with the same knowledge.** It links straight to the units that listen to the right words and uses no position.
     If it does as well, the map only stores a second time what the listening already says.
   - The plain kernels of 48 um (the 690 units) and 30 um (r7's) are lines of arithmetic, not arms. Their shares are worked out at the
     distances where the rule really puts useful units. If the 48 um kernel does as well as H01 or better there, the same sentence says so.
   - **The placement rule is fixed, and the distances at which it puts useful units are printed, before anybody computes a kernel's share
     under it.** Otherwise the rule could be tuned until H01 wins.
   - The text names what a longer reach is good for (useful units that lie further off), or it tests a property nobody needs.
4. The no-learner check first: how often a new unit draws a useful unit of *another* problem, against shuffled positions and
   the plain kernel, by an amount fixed beforehand.
5. The control of section 3 at H01's kernel, on a planted sheet. It is a control and decides nothing about the map.

## 8. Parking row
| Item | State | Owner | Date |
|---|---|---|---|
| G4 T2 (H01 prior against shuffled and generic) | PARKED: REFUSED on today's placement; no run, no seed | the G4 thread | 2027-02-28 |
| the same | CLOSED 2027-01-02 (A and B): not answerable on this engine, neither passed nor failed; section 7 says what opens it again | none | none |

**Owners asked, 2026-12-28.** The architecture thread takes neither (section 7, points 1 and 2). Nothing in its plan reads a
position: it finds earlier knowledge by what a skill answers, not by where its units lie. A new group's inputs there are old skills'
settled answers, not their units' spikes, and it has no measurement that links between units help where answers don't. So today
neither has an owner. About point 2, "Join grown neurons to the shared pool" answered no as well: its units join
on their own input words, and its row rule (`inherited_encoder_row`, PR 223) refuses any unit linked to other grown units. "Test
whether two learned problems speed up a third" answered no: its new group hears the two problems' settled answers, and its test (PR
262, practice only) is no evidence for or against unit-to-unit links. All three answers are from 2026-12-28.

The parking doesn't protect the map for ever. If there is no placement rule with a use of its own by 2027-02-28, the map part goes
for want of a caller (P3), and Luan is told which. 10400-10407 stay untouched.

**Worth asking again at about 40 solved problems in one brain** (section 6), so the review isn't only a date.

Owed with the next docs commit after batch 20: B's dated line and the word REFUSED also go into g4-wiring-prior.md 3.3.

## 9. Limits that any version carries
- Only units pure for one label can earn credit at this theta (r7, section 7).
- r7's settings are reused unchanged. Only the wiring record is replaced. A sheet of 16,000, four copies or 16 pairs
  would each be a change to that promise, so A and B must accept them by name.
- The kernel holds within 200 um of depth in one tissue sample. Depth is extrapolated for placed units.
- 48,020 per mm^2 counts every neuron, and the planted sheet is all excitatory. Which density is meant must be fixed first.
- It tests wiring, not timing: nearly every link has delay 0 at 600 um per step.

## Sample size (P1)
No test is run here. Section 3 is a projection for a later one, from 32 wiring worlds and 3,000 resamples a row. Section 5 counts
34 solved problems. Section 6 is exact, over 32 seeds for its first table.
