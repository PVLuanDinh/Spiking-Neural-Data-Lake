# Debate round 3 on design d2.3: the independent analyst (2026-12-10, 22:14 to 22:54 CST)

This is the report of one of round 3's three reviewers. It was typed from the hand-back message, not copied by
script, so a slip of typing is possible; the quote check in `d2-round3-fold.md` says how it was tested. The
reviewer was a fresh reader with read-only tools. It was given only the `pack/` folder (the copied records and the
coordinator's notes) and four questions. It did not see the design, the ledgers or any earlier debate file. Only
the indentation that the harness adds to a hand-back was removed. What was done with each point is in
`d2-round3-fold.md`.

The four questions, in summary. The brief itself is not copied here, so these lines are this thread's summary of
it and not its wording:

1. Do the records hold any counted result that measures whether saved answers or a fitted readout survive later
   growth, joins or teaching? List each with owner, signature, seeds, endpoint, result, limits and the sentences
   that must go with it.
2. For seven named rows (reader rule on shared lines, connection 5, connection 6 charge, sleep install on the live
   brain, breadth against held silence, the whole mechanism on the live brain, the correction rule), which tag do
   the records support: FIXED, DECIDED, OPEN, OWED or LUAN?
3. Which statements in the coordinator's notes N6 to N13 are contradicted by a record, narrowed by one, differ from
   an earlier record, or rest on the note alone?
4. Who makes the ruling on the drift past 1,024 units, has it been made, and what needs Luan's yes?

````text
## Question 1

Key. PACK = `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\`. OA = `PACK\EXCERPTS-owner-answers-1211.md`; SW = `PACK\EXCERPTS-sweep-1210.md`; AD = `PACK\EXCERPTS-after-d21-1210.md`; OB = `PACK\EXCERPTS-other-branches-1210.md`; JP = `PACK\EXCERPTS-join-picking-1210.md`; RL = `PACK\RELAYS-coordinator-1211.md`; TFD = `PACK\T131-TAIL-FIX-DESIGN-DRAFT-1206.md`; GRD = `PACK\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`; LOOK = `PACK\g3-learnability-look-1208.md`; FBD = `PACK\g3-filtered-births-DESIGN-1208.md`; ASF = `PACK\A-sign-filtered-guard-counted-1210.md`; RBU = `PACK\REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md`; GGC = `PACK\g10-generator-contract-DRAFT-2026-12-05.md`; GCA = `PACK\g10-composition-alpha-route-DESIGN-1206.md`. Numbers are pack-file line numbers. Quotes are record text from inside a fence unless marked "copier" or "note".

Yes. Four counted results measure it (1A). Two more counted reads measure what joins cost the born units with the readout refit in every arm (1B). Three counted runs carry retention only as a guard or a report-only count (1C).

### 1A. Counted results that measure a kept readout or kept taught answers

**1. Retention dose read. Z1, SW 43-96. Pre-data text Y27, AD 1331-1431; pre-confirmatory line Z2, SW 98-139.**
- Owner: pull request 31, the join thread (copier's Source line SW 45; "written by the join-caller thread, PR 31", SW 447).
- Signed: "Signed by C and D (2026-12-11 ~00:55Z; both recomputed the means from the arms files)." (SW 92). Pre-data text: "SIGNED by C and D on these folds" (AD 1336).
- Seeds: "Seeds 48447-48478 (32, SEEDS.md line 137, board 5db531f), read once." (SW 50).
- Held: "Z's ridge readout is fitted ONCE on the born pool's raster over units 0..255 (training half), then frozen. Joined units get weight 0 in it, by name." (AD 1354-1355). Later: seed-law joins "from 256 up to N = 1,024" (AD 1357), "COIN: each join drawn and applied with the coin as built." against "NOCOIN: the same joins with `coin=False`." (AD 1360-1361).
- Endpoint: "Primary contrast: COIN - NOCOIN at N = 1,024; co-primary at N = 512 (the first doubling)." (AD 1368). "**HARM**: upper bound (at 0.025/4) < -margin." (AD 1397). "**n = 32**" (SW 109).
- Result: "## Result: HARM in all four cells" (SW 60). Rows (mean, upper bound, lower bound, label; SW 66-69): "| rank1 @ 512 | -0.096 | -0.082 | -0.106 | HARM |", "| rank1 @ 1,024 | -0.105 | -0.092 | -0.115 | HARM |", "| multi @ 512 | -0.102 | -0.090 | -0.111 | HARM |", "| multi @ 1,024 | -0.126 | -0.111 | -0.137 | HARM |". "At 1,024 units, re-pointing removes about half of rank1's memory and about a third of multi's. The loss starts at the first mark: -0.058 and -0.064 at 320 units." (SW 71-73).
- Limits it states:
  - "Re-pointing toward seed-law joiners at input gains 0.1-10 (five-gain mean) costs an already-fitted readout on the born pool memory beyond the margin, at 512 and at 1,024 units, on E1's rank1 and multi streams." (SW 78-80).
  - "Grown units' rates on this pool are not measured, so this read gives no bound, upper or lower, on the cost for grown joiners. The NOCOIN arm's bystander read on grown units is the check." (SW 81-83).
  - "The loss is measured on a frozen readout, so whether a sleep-time refit recovers it was not measured." (SW 85-86).
  - "Disclosure (C+D, 2026-12-11 ~01:02Z): the born readout fits 256 features plus bias on 299 training rows, an overfit regime. The born MC of 0.208 / 0.355 are low-data levels, not comparable with E1's well-posed numbers; the paired HARM stands." (SW 88-90).
  - "Dev-only: throwaway pools, no live brain, no lake." (AD 1342). "n is sized at 1,024 only. The co-primary at 512 is unsized: it may read NOT SHOWN, which is never a null." (AD 1412-1413).
  - "It reads MC on E1's synthetic streams, not a posed problem's answers (no posed read REACHES ANSWERS yet: answers re-read, PR 31 67c7eac2)." (AD 1422-1423). "It says nothing about the mean-weight drift from AMENDMENT 1's sign forcing beyond 1,024 (owed ruling)." (AD 1424).
- Must accompany:
  - "**The disclosure binds the claim.** Every claim says "re-pointing toward seed-law joiners at input gain ...", never re-pointing in general." (SW 118-119), with the joiners' firing-rate quantiles and the scope sentence (SW 119-127).
  - "Any HARM is reported to Luan: under decision 2 a retention cost of re-pointing is Luan's trade." (AD 1402-1403). The result carries it: "Under decision 2, a retention cost of re-pointing is Luan's trade. The live coin stays OFF (REPOINT_RULE)." (SW 94-95).
  - "The named cell is input gain 1.0, report-only. The five-gain mean stays the primary." (SW 113-114). The result carries "Input gain 1.0 alone (report only): rank1 -0.141 at 512 and -0.160 at 1,024; multi -0.136 and -0.195." (SW 73-74).

**2. Refit-recovery read. Z40, SW 1479-1558. Pre-data Z4, SW 198-309; confirmatory line Z7, SW 391-421.**
- Owner: pull request 31 (copier's Source, SW 1481). Signed: "Signed by C and D (2026-12-11 ~01:27Z) as RECOVERS, NO-HARM in all four cells; both recomputed the cells, and D checked the instrument checks from READING.json." (SW 1542-1543).
- Seeds: "Seeds 50278-50333 (56, SEEDS.md line 139, board df96618), read once." (SW 1486).
- Held: the born readout of the dose read. Later: joins with the coin, then a refit: "Z's ridge readout is refit on the training half (E1's law: delays 1-5, ridge 1e-2, bias) and scored on the held-out half" (SW 222-223).
- Endpoint: "**Primary contrast:** COIN-REFIT - NOCOIN-REFIT (born lines, five-gain mean MC), at 512 and 1,024, both streams: 4 cells." (SW 233-234). "**"Refit recovers to N"** = NO-HARM in all four cells. **"Refit does not recover"** = HARM in any cell." (SW 241). "n = 56 (upper 80% SD bound, multi; rank1 49; cap 64)." (SW 400).
- Result: "## Result: the refit RECOVERS (NO-HARM in all four cells)" (SW 1496). Rows (mean, lower bound, upper bound, label, frozen loss; SW 1502-1505): "| rank1 @ 512 | -0.005 | -0.013 | +0.006 | NO-HARM | -0.101 |", "| rank1 @ 1,024 | -0.002 | -0.011 | +0.010 | NO-HARM | -0.121 |", "| multi @ 512 | +0.013 | +0.002 | +0.027 | NO-HARM | -0.093 |", "| multi @ 1,024 | +0.009 | -0.003 | +0.023 | NO-HARM | -0.116 |".
- Limits ("Caveats that bind it", SW 1531-1540):
  - "The refit sees the same training data the born fit saw (best case for a replay refit), and every refit is in an overfit regime (256 features plus bias on 299 rows): fair as a paired contrast, not as absolute levels."
  - "Seed-law joiners, not grown units; no bound for grown joiners."
  - "One readout per stream; whether a refit costs other readouts on the same lines is not measured."
  - Pre-data: "Whether the brain's sleep has the stream's training data (replay buffer coverage is another row)." and "Anything about posed-problem answers (none REACHES ANSWERS today) or grown joiners' rates." (SW 303-304). "Dev-only: throwaway pools, no live brain, no lake" (SW 208-209).
- Must accompany:
  - 'A "recovers" claim carries C's sentence (fold 1), word for word: "a recovers result makes the coin's retention cost refit-dependent, conditional on replay coverage and a per-readout refit at sleep; it does not by itself make the coin cost-free."' (SW 252-255). Carried at SW 1527-1529.
  - "**All-lines refit (D fold 5):** COIN-REFIT-ALL - NOCOIN-REFIT-ALL goes to Luan beside the primary, report-only, never counted." (SW 248-249). Carried: "All-lines refit (report only, overfit-confounded): -0.004 to +0.010 at 512 and 1,024." (SW 1517).
  - "**Recovered fraction:** the per-seed minimum and the count of seeds below 0.5 (`below_half`) are reported beside the median and quartiles, at 512 and 1,024." (SW 413-414). Carried in the table at SW 1509-1514 (minimum 0.36, 0.48, 0.27, 0.53; seeds below 0.5: 3, 1, 2, 0).
  - Registered: "**Luan's note** keeps the input gain 1.0 result beside the primary. If the primary reads "recovers", it must say that recovery at gain 1.0 is not shown for multi (pilot: multi still lost 0.10-0.13 after the refit at gain 1.0)." (SW 415-417). The result does not carry that sentence. It replaces it: "Gain 1.0 (C's text, verbatim, replacing the confirmatory line item 4 sentence on C+D's signature): "At the brain's own input gain 1.0 (report-only, not sized), multi reads −0.006 at 512 and +0.015 at 1,024, with lower bounds −0.034 and −0.017, inside the 0.044 margin. The pilot's −0.10 to −0.13 at gain 1.0 (4 seeds) did not repeat."" (SW 1532-1535).
  - Note for Luan: "**Refit-dependent.** Recovery needs a per-readout refit at sleep plus replay coverage, so the cost moves from "lost" to "must be refit"." (SW 1547-1548). "**The tail.** Minimum recovered fraction 0.27; up to 3 seeds per cell below 0.5." (SW 1549). "The open question for live use is replay coverage, which is unmeasured." (SW 1554-1555). "The live coin stays OFF (REPOINT_RULE)." (SW 1557).

**3. Replay-coverage read. Z43, SW 1730-1787, and Z45, SW 1802-1823. Pre-data r2 Z41, SW 1560-1677.**
- Owner: pull request 31. Signed: "Signed by C and D (2026-12-11 ~01:42Z); both reproduced f* = 1.0." (SW 1807). Copier: the result file had no signature line at commit 5b483172f; the next commit added it (SW 1474-1477, 1799-1800).
- Seeds: "Seeds 50334-50380 (47, SEEDS.md line 141, board 4901e1b), read once, from a detached checkout at 64db0a76 (r2, signed by C+D)." (SW 1737-1738).
- Held: NOCOIN-FROZEN, "the memory the brain would hold with no join and no refit" (SW 1636-1637). Later: joins with the coin at 1,024, then "Z's ridge refit (E1 law) on the LAST round(f x 299) rows of the training half" (SW 1633-1634).
- Endpoint: "The primary stays COIN-REFIT(f) - NOCOIN-FROZEN, but only at f in {1.0, 0.9}: 4 cells, HARM at one-sided 0.025/4, NO-HARM at 0.025; f* is read from these two." (SW 1568-1569). f* is "the smallest tested f such that every tested f at or above it reads NO-HARM on both streams." (SW 1643-1644). "n = 47 (under cap 64; plain SD 17 / 3)." (SW 1580).
- Result: "## Result: f* = 1.0" (SW 1746). Rows (mean, lower, upper, label; SW 1752-1755): "| rank1 f 1.0 | -0.003 | -0.016 | +0.013 | NO-HARM |", "| rank1 f 0.9 | -0.014 | -0.026 | +0.002 | LOSS WITHIN MARGIN |", "| multi f 1.0 | +0.014 | +0.001 | +0.030 | NO-HARM |", "| multi f 0.9 | -0.013 | -0.025 | +0.003 | NO-HARM |". "f* = 1.0: only the full training half recovers within the margin on both streams." (SW 1757).
- Limits:
  - "f* is bound by this fit's 299 training rows, 257 features and ridge 1e-2: a count for E1 on this pool, never a live coverage rule. E1's streams are stationary, so this tests amount, not recency. Seed-law joiners; no bound for grown joiners. Real coverage on the live brain is not measured (the lake holds no percept or transition record; R2/T103 owns replay)." (SW 1783-1786).
  - "Posed answers (none REACHES ANSWERS today), grown joiners, other readouts on the same lines." (SW 1674).
  - Timing of the change of primary cells, disclosed: "this change came after the uncounted pilot and before any confirmatory data" (SW 1573).
- Must accompany:
  - "The join-only contrast COIN-REFIT(f) - NOCOIN-REFIT(f) and the separator NOCOIN-REFIT(f) - NOCOIN-FROZEN are co-reported at every f." (SW 1569-1571). Carried in the table at SW 1763-1769.
  - D's rows-and-features sentence is labelled "Dev finding, D's wording (not a signed live rule)" (SW 1575).
  - Note for Luan (C+D joint text), SW 1811-1819, including: "At half the training set or less, a refit holds no more than leaving the readout frozen, and on multi it loses up to twice as much (−0.15 to −0.22 against −0.11)." and "The rows-to-features boundary (about 0.86 here) rests on the tested points 0.9 (wins) and 0.5 (loses); coverage between them was not tested."
  - "Tail: multi at f 0.9 has a minimum recovered fraction of −0.03, with 7 seeds below 0.5." (SW 1821). "Scope: seed-law joiners, born lines, ridge 1e-2, 299 training rows, stationary streams." (SW 1822).

**4. T131 width ladder. W3, OA 331-430.**
- Owner: "UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge." (OA 338). Signed: "Reviewers C and D SIGNED the reading (2026-12-06 10:55Z): all three rungs pass and the claim binds to 16,384 lines on fixture pools; both recomputed it from the 244 files." (OA 339-341).
- Seeds: "Seeds 49143-49386 (SEEDS.md line 103), 244 seeds." (OA 346). "The read ran once, after every seed had exited." (OA 354). The block's own words are "Fixture pools and fixture seeds." (OA 338); the word "fresh" is not in it, and the later tail row calls them "The 244 spent ladder seeds" (OA 55).
- Held: task A's taught items. Later: task B taught on the same reader, "A for 60 epochs, B for 60 epochs" (OA 90).
- Endpoint: the pre-registration is named, and its text is not in the pack: "Text: section 5 of T131-CONFIRMATORY-PREREG-DRAFT-1205.md (frozen at b34a8360), as amended by amendment 1 with F1 form Y" (OA 343-344). The rule as the result states it: "At B60, every rung has B learned (E.S1's mean plain B accuracy is at least 0.90) and the twin has teeth. The one-sided 95% upper bound of E.S1's mean plain drop is at most 0.05." (OA 360-362).
- Result: "**All three rungs PASS. The claim binds to 16,384 lines.**" (OA 360). Rows (OA 366-368): "| 256 | PASS | +0.026 / 0.042 / +0.031 | 0.989 (0.91) | 0.935 / 0.928 | 182 / 1,568 | 0.195 |", "| 2,048 | PASS | +0.013 / 0.043 / +0.017 | 0.997 (0.90) | 0.942 / 0.931 | 51 / 726 | 0.24 |", "| 16,384 | PASS | +0.016 / 0.058 / +0.022 | 0.997 (0.92) | 0.939 / 0.927 | 34 / 859 | 0.33 |".
- Limits:
  - "Nothing is adopted by this note, and any live use of the event code is Luan's own yes." (OA 338-339).
  - "**It licenses no live use.** First live use of E.S1 stays Luan's own yes, after the owed pre-adoption items (O(F) deposit, refuse-by-name for the five dropped base behaviours, carrier-probe twin, ENCODING constant)." (OA 412-413).
  - "The claim binds to 16,384 lines on fixture pools. Millions of units need their own rung." (OA 414). "It is not a benefit claim, and it is not "never forgets"." (OA 415). "R is not a comparator here." (OA 416).
  - "But a per-seed loss of up to a third of the taught items at 16,384 is the forgetting risk that S1's growing step was suspected of (the T4 ruling at 19:26Z Dec 5). This result does not rule it out for single seeds, and it grows from 2,048 to 16,384." (OA 403-405). "Reading it as a scale trend is not licensed: both trend rules are report-only and no rule for the tail was written in advance." (OA 406-407).
  - Ruling: "There is no first live use at any width until that row is pre-registered and read." (OA 421). "No re-read of this block." (OA 429).
- Must accompany ("Sentences this result must carry (C and D, written before the run)", OA 381-387):
  - "(C) A pass means no loss beyond 0.05, never "never forgets". In this block 220 / 53 / 34 of 244 seeds lost at least one item (at 256 / 2,048 / 16,384), and per-item losses stand beside the bar (above). (Corrected after D's check: the table's 182 / 51 / 34 counts seeds with a positive NET drop, not seeds that lost an item.)"
  - "(D) At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on the teeth rule and the B-learned rule. Both held at every rung, by wide margins."
  - From the tail row (W1, OA 48-51): "**What must not be hidden in any wording:**" "The ladder's pass is a mean pass." "On 7 of 244 seeds, E.S1 lost more than a fifth of the taught items at 16,384." "The cause is unknown (part A exists to find it)."
  - "**Record line (D):** E.S1 as built is expected to fail this bar. That is consistent with the signed mean pass, and live adoption needs both bars." (OA 108-109).

### 1B. Counted reads on what joins cost the born units, with the readout refit in each arm

The dose read's own text separates these from a kept readout: "a dose driver over `pool_cell`'s streams with a frozen born readout (5a refits; this does not)" (AD 1428-1429). The plan calls their seeds "the fresh dev seeds" (AD 1017) and is marked "UNCERTIFIED" (AD 1017); the first result calls itself "confirmatory" (AD 1219). Neither result has a "Signed" line.

- **Y25, rung 5a, 32 joins, AD 1214-1269.** Pull request 31. "Run code: d11e0c59, pre-data line confirmed by C and D." (AD 1221); "C+D confirmed this reading 17:52Z" (AD 1237); "seeds 48400-48442, run 17:35-17:57Z, 2026-12-05" (AD 1219), n 43. Endpoint: "**H (harm gate, primary): JOIN's MC-born vs BASE's MC**, per stream, at margin **0.10** (it stands)." (AD 1071). Result: "| rank1 (margin 0.0224) | READ (precondition -0.164 HARM; plant (i) 100% HARM) | -0.0059 [-0.0159, +0.0041] | **NO-HARM** |" and "| multi (margin 0.0348) | READ (precondition -0.093 HARM; plant (i) 100% HARM) | -0.0005 [-0.0091, +0.0081] | **NO-HARM** |" (AD 1229-1230). Limits: "**rank1 at gain 1.0 alone: d -0.031 [-0.056, -0.006]**, an interval excluding zero" and "The five-gain mean hides it." (AD 1233-1235). "As stated up front, this reads only as: **32 joins cost less than 10% of capacity on two synthetic streams.** On multi the gate cannot exclude a loss of half the recurrent entries into born units; rank1 carries the gate." (AD 1239-1241). "**The m = 320 read is still owed before any live-join ask. No outcome here licenses the live join, which stays Luan's own yes.**" (AD 1242-1243).
- **Y26, rung 5a, 320 joins, AD 1271-1329.** "Rung 5a m = 320 sized read (seeds 48500-48664, run 18:08-18:55Z, 2026-12-05)" (AD 1276), 165 seeds. "C and D confirmed the pre-data line r2 plus the cap escalation to 165." (AD 1278-1279). Result: "| rank1 | all four HARM, READ | -0.0010 [-0.0067, +0.0046], margin 0.0224 | -0.0127 [-0.0258, +0.0003], margin 0.0310 | **NO-HARM** |" and "| multi | all four HARM, READ | -0.0009 [-0.0070, +0.0051], margin 0.0348 | +0.0023 [-0.0136, +0.0182], margin 0.0417 | **NO-HARM** |" (AD 1288-1289). Limits: "A real loss of up to 0.026 at gain 1.0, about 8% of that gain's capacity, is not excluded." (AD 1297-1298). "**No outcome licenses the live join, which stays Luan's own yes.** The record is owed again if D3's twin replaces the constant threshold." (AD 1303-1304). "Not like for like: 576 features on about 295 training rows." (AD 1313-1314).
- The join thread's later census limits their use: "today's protection for a join is the pool-level m=320 read plus the wait while a problem is open." (AD 1556-1557).

### 1C. Counted runs where retention is only a guard or a report-only count

- **W18, unit-source re-cut, OA 775-824.** G3 thread, pull request 23. 8 seeds 50190-50197. Endpoint "counted_solve: GROWTH 8/8, SHAM 5/8, BARE 0/8." (OA 795). "Reviewer A signed INCONCLUSIVE, as read" (OA 817); "Signed by reviewer B, 2026-12-08 ~11:00Z." (RBU 3). Installs happened at night under a guard, and the record reports no retention quantity. Its label: "Guard label: fixture plants by live identity: the solved set's ii.xor answers are planted on its live learner and reach c1d as a part answer, so GUARD_OTHERS proves byte-equality of ii.xor's and c1d's held_out against planted answers; ii.twin's is a learned answer." (OA 788-790). A's own sign file for this run is not in the pack.
- **POOL-births row, LOOK 469-504.** 24 seeds 50206-50229, "read once" (LOOK 469). "Endpoint: tier SOLVED-HELD with provenance LEARNED." (LOOK 472). "**PASS as pre-registered.**" (LOOK 480). A's sign (JP 1496-1514) says "the per-seed files were NOT recomputed" (JP 1499-1500). The only harm count is report-only and inside the problem: "Harm: an admitted POOL birth lowered another pair's separation on 9 of 24 seeds (>= 3)" (JP 1510).
- **FILTERED guard row, LOOK 531-559.** 24 seeds 50254-50277. "VERDICT: PASS. FILTERED 24/24" (ASF 7); A did not recompute per-seed files (ASF 3-4); "B: PASS, recomputed independently from the per-job JSONs." (LOOK 553); signatures "relayed by the coordinator" (LOOK 549). "Harm 0, as construction requires." (LOOK 541). The cross-problem row is stated as not measured: "Still owed before any live use: the breadth-vs-held-silence row and a second fixture." (LOOK 547).

### 1D. Signed or counted results that do not measure it

- Z21, reader row, SW 802-835: 320 seeds, signed by C and D on 2026-12-05. It compares two readers: "This is a no-loss read, not a benefit claim." (SW 827-828).
- Z30, task T103, SW 1025-1031: "T103 MET, cloud platform (P1-P3, 24 seeds), done (cloud key, same platform); not a live-brain claim, which needs the machine counted run." (SW 1030). Its reading file is named and is not in the pack, so its endpoint cannot be read here.
- Z33 (answers re-read, SW 1102-1180) and Z37 (stage-2 cause, SW 1362-1413) read recurrence and read length, not a later event's cost to saved answers.

### 1E. Dev reads, with the marker that makes each not counted

- W2, tail part A: "Dev only, on the 244 spent ladder seeds; no fresh seed was read." (OA 186). "This is a dev label, not evidence." (OA 193).
- Tail-fix blocks in TFD: "(2026-12-06; 950 rows, spent seeds, by dated line d0-1; dev, not evidence)" (TFD 111); block 49968-49987 "exposed, cloud dev only, never confirmatory or reserve" (TFD 150); "Block 50050-50069 result (d0-4: new twin; 260 rows, 0 crashes; dev, forking block 3)" (TFD 348). The signed findings at TFD 366-371 are on this dev block.
- W26, block 50070-50089: "DEV block, exposed seeds, read once. This is an author's reading." (OA 949). The signed wording says "20 of 20 dev seeds" (OA 1052) and was signed "as relayed by the coordinator" (OA 1047).
- Z20, d0-6: "This is a dev look on spent seeds." (SW 774). "nothing run on spent seeds yet" (SW 780).
- Growth row g1: "block 50090-50109 (20 seeds), DEV, exposed" (GRD 156). "Dev reads choose; any claim needs a sized part B on fresh seeds." (GRD 139-140).
- Pilots: "# Dose read pilot: result (2026-12-11, never counted)" (SW 146); "# Refit-recovery pilot: result (2026-12-11, never counted, unlabelled)" (SW 349); "# Replay-coverage pilot: result (2026-12-11, never counted, unlabelled)" (SW 1684); rung 5a pilot "The pilot decides nothing." (AD 1136).
- W4, sleep-install dev gate: "Dev only, no counted seed." (OA 444-445). Its guard line "others' held_out byte-equal" (OA 458) carries the label "fixture plants by live identity" (OA 445).
- FILTERED spent-seed check: "(r3 fold 5, report-only, never counted; 2026-12-09)" (LOOK 506). "These are spent seeds, so nothing is counted." (LOOK 514).
- Y4, connection-picking checks: "Report only." (AD 150). "Nothing here is a claim seed, and nothing touches the live brain." (AD 151).
- Y29, join-sized cell: "Join-sized cell (report)" (AD 1567), on "10-epoch unsolved learners" (AD 1573).
- W27 and W25 are fixture reds and a design line, not reads on seeds (OA 1081; OA 935-936).

### 1F. Pre-registered retention reads that have not run

- W1 part B: "Nothing has run under this text and no seed is claimed." (OA 33).
- Y28 bystander read Z: "The contrast itself stays ON HOLD" (AD 1443).
- JP C7 retention guard: "Nothing is frozen and nothing has run." (JP 1059).
- Z25 reuse problem: "It reads no result." (SW 925).
- "the posed retention block (G3, PR 23)" is named at SW 1435; no text of it is in the pack.

## Question 2

**(i) Reader rule on shared lines: OPEN.**
- The read is named and frozen: "T131 E.S1 per-seed loss tail row: pre-registration r1, FROZEN (2026-12-06; confirmed by C and D at d582f498)" (OA 28). Part B is "the per-seed bound (confirmatory, fresh seeds)" (OA 86), "**Rungs (judged): 256, 2,048 and 16,384**" (OA 92), "**n = 400**, one block reused across the judged rungs. A rung passes with at most 12 tail seeds of 400." (OA 120).
- Outcome meaning: 'Claim wording if a rung passes (C): "at most about 1 in 20 seeds loses more than a tenth of its taught items", never "never forgets". P4b's goal stays zero loss; this bar is a test line, not the goal.' (OA 104-105). "**Claim binding.** As in the ladder: the largest rung with every rung below it passed." (OA 113). The task line: "Ticked only when the contest has been read and the row's decision recorded (adopt with a pre-registered confirmatory reading and Luan's own yes for any live use, or delete the module)." (SW 842).
- The case with several label sets is the three-task cell, and its judged form is still to be written into part B: "In part B it becomes a judged cell on fresh seeds (tail = drop above 0.10 on A or B; C must be learned)." (TFD 156-157). "One combined pre-data text with part B, signed by D." (OA 263-264). "A lopsided-B judged cell is added to part B ... by a dated amendment together with the new candidate line and pin." (OA 265-266). That combined text and amendment are not in the pack.
- No reader is adopted and no candidate is fixed: "**Candidate.** Fixed by a dated line before any fresh seed is claimed" (OA 88). "Block 49568-49967 is held, and a reader fix is designed first." (OA 256). "Fa is still not a pass (its ladder cell cannot be read), so the stop rule on block 49968 stands and nothing is pinned." (TFD 363-364). "**FkK64 does not meet every judged bar. It fails the three-task bar, as the smoke on seed 7300 showed.**" (OA 981). "It is not a never-forget mechanism on shared output lines." (OA 1054-1055). The clause "which means the old labels are overwritten" is "**NOT SHOWN** until the d0-6 restricted read reports" (SW 719).
- Fallback: "Block expiry: if no fix is pinned by 2026-12-31, part B runs on E.S1 as built with this block." (OA 267).
- After the read one act is Luan's: "There is no first live use of E.S1 at any width until this row is read. Any live use stays Luan's own yes." (OA 33-34).

**(ii) Connection 5: OPEN.**
- The read and its outcomes: "PD-R1 (connection 5, "tuned by the brain"): on S0C1, ALL of contrast(RSTDP_BRAIN - RSTDP_NOTUNE), contrast(RSTDP_BRAIN - RSTDP_BRAIN_PRODNEUTER) and contrast(RSTDP_BRAIN - RSTDP_BRAIN_SHUF) are MET. Any NOT MET: the claim stays "external d", nothing is credited as connection 5, the producer adaptor is reverted (P4d), the readout neurons stay." (OA 580-583).
- Its later split: 'Item 9's "tuned by the brain" credit therefore reads: PD-R1 MET gives the external-outcome-through-a-brain-module claim; only PD-R1 AND PD-R1b MET give "the brain producer tunes".' (OA 633-634).
- Scope of what a MET would say: "the live routing of that output into the learner is the missing connection, a G9 charge." (OA 612-613).
- Not run in any record here, and held: AMD-5 "holds the D1 confirmatory block and pauses dev runs" (SW 894). A result would expire: "A D1 result read under AMD-1 holds only until growth into the pool (T117a) lands on main." (SW 861-862).
- The owner's item 9 is known only through a worker note: "The original decision file is UNREAD" (OA 670).

**(iii) Connection 6 charge: OWED.**
- A read label exists: "PD-R4 (the return path, connection 6) and the feed neuter belong to D2 (D.6); not read in D1." (OA 591).
- No copied record says what its outcomes mean. The nearest text is cut mid-sentence by the copy: "Both are reported. The primary decides. The choice is open question 6 for the owner. Red (P6's test): neutering the return path leaves the brain's own next answer and next attempt unchanged against the" (OA 565-567).
- D2 is not registered: "These available paths are neither a D1 result nor a registered D2/Part C campaign." (OA 654). "The D2 route inherits that label-shuffle mismatch until its own amendment" (OA 656). "carried into D2's amendment" (OA 635).
- Census of 2026-12-06: "G5 Part D2 (return path) + Part C build ... Needs G3's feed (a solved posed population) and the D10 Path X/Y ruling." (OB 295-296).
- What is decided is narrower, the posed path's port at an episode boundary: "DECIDED H by A+B 2026-12-06; built e214622a on PR 48" (SW 1420), with "POSED-PENDING-BOUND" still owed (SW 1434).
- The split: the label PD-R4 would argue OPEN; the missing outcome text and the unregistered D2 make it OWED. One piece inside it is the owner's (OA 565).

**(iv) Sleep install on the live brain: LUAN.**
- "`CONSOLIDATE_LIVE`: no live caller, and the live home refuses the op by name. Turning it on is Luan's choice, put to Luan as a choice: the brain may install what its certificate proves, labelled "not learned", or keep only learned solutions." (OB 416-418).
- "First live use of the sleep install stays Luan's (CONSOLIDATE_LIVE)." (OA 823). "No live claim; the install's first live use is Luan's (CONSOLIDATE_LIVE)." (RBU 25-26).
- Luan's recorded yes covers the build only: "Luan's yes to the build 21:46Z" (SW 613).
- Still owed before live use: "the sleep caller that runs `consolidate_posed` at a night (today it is called directly)" (SW 646-647); "At 2,048 lines it is owed a timing row before any live use." (OB 444-445).

**(v) Breadth-vs-held-silence: OWED.**
- "**Owed before any live use, not before this run:** the breadth-vs-held-silence scale signal is unmeasured; it needs a report-only fixture where several solved actors' held texts overlap P's." (FBD 115-117).
- "Still owed before any live use: the breadth-vs-held-silence row (several solved actors whose held texts overlap P's) and a second fixture." (ASF 17-18). Same at FBD 149, LOOK 547 and LOOK 559.
- No record says what its outcomes would mean; the only form named is "report-only".

**(vi) The whole mechanism on the live brain: OWED.**
- No record names a read of the whole mechanism. The nearest named reads are partial, drafts or held:
  - Tail part B, item (i), covers one reader on shared lines.
  - "the posed retention block (G3, PR 23)" (SW 1435): named, no text in the pack.
  - The bystander read Z: its contrast "stays ON HOLD" (AD 1443) and its attribution branch is "INCONCLUSIVE BY CONSTRUCTION" today (AD 1510).
  - G10 generator contract, "**Status: DRAFT r2. Nothing here is frozen.**" (GGC 3): 'On this stream never-forgetting reads "not tested under conflict", never MET.' (GGC 94-95).
  - G10 composition, "DESIGN r1, draft only, no build" (GCA 1): "OWED piece 2 before any composite retention claim: R-PART-CHANGE." (GCA 206). "No composite teaching on a live brain until the trial path supports composite actors (today only the masks and the freeze protect earlier problems)." (GCA 213-214).
  - The join's own guard: "a join or leave row's held read judges nothing about the wiring today and may not be cited as no-harm evidence" (AD 1554-1555).
  - First-live-use guards, census of 2026-12-06: "Nominal owner G3, not started." (OB 282).
- Not FIXED: the README's step 6 is the CI1 claim arm, "Pass only if the engine keeps at least half of replay's gain over the forgetting floor." (SW 1013-1014), and "A pass at step 6 would license one sentence about one task under one protocol." (SW 1018). It is not the saved-answers mechanism on the live brain.
- Two pieces inside it are recorded as Luan's, which would argue LUAN for those pieces only: "Under decision 2, a retention cost of re-pointing is Luan's trade." (SW 94), and each first live use (OA 34, OA 823, AD 868). Decision 2's own text is not in the pack.

**(vii) Correction rule: OWED.**
- The only record is a signed finding on a dev block: "**Fa cannot accept a correction.** When the same texts are re-taught with reversed labels, replaying the stored answers fights the new teaching (about 0.47 on both the new labels and the old ones). Any future replay design or adoption text must say how a deliberate re-teach of the same item replaces the stored one." (TFD 369-371), headed "signed findings (C and D, relayed 19:55Z)" (TFD 366).
- No record poses "one item or the rule", names a read, or says what an outcome would mean. The words "decision 6" are in no record in the pack; they are only in RL.
- By the notes alone the tag would be LUAN: "Luan answers decision 6 with decision 2 at catch-up." (note N4, RL 45). The notes also say "Decision 6: no signed file exists." (note N10, RL 149) and carry C and D's options as relayed and unsigned (note N13, RL 246-277).

## Question 3

The notes' verdict words (CORRECT, STALE) judge lines of the design, which is not in the pack; they are not assessed here. Branch, commit and line claims check only against the copier's Source lines.

### Contradicted by a record

1. N6, RL 110: "The drift past 1,024 is ruled by C+D". Record Z50: "The drift past 1,024 is still unruled and still gates any live join above 1,024." (SW 1941-1942). Z46 says "until a ruling" (SW 1843). N12 later says "it hasn't been made yet" (RL 236).

### Wording that a record narrows or does not match

2. N6, RL 110, "live joins still need Luan's yes"; N12, RL 236, "every live join also needs Luan's yes". Records: "The first live join is Luan's own yes." (AD 868; also AD 1032, AD 1707).
3. N7 R-a, RL 117, "runner 4de81a48". Record: "Runner pin 4de81a48, mode `tailtime`" is the timing check (OA 158-159); part B's runner is "runner `tail` mode with its own pin" (OA 144).
4. N7 R-a, "block expires 2026-12-31". Record: "Block expiry: if no fix is pinned by 2026-12-31, part B runs on E.S1 as built with this block." (OA 267).
5. N7 R-a, "F2, Fa, Fb, FkK64 each fail a judged dev bar". For Fa the record's label is "**NOT READ (no teeth)**, which is not a pass" (TFD 225), and its three-task cell reads "three-task 20 / 20" (TFD 358). F2 (TFD 152), Fb (TFD 225) and FkK64 (OA 981) are carried.
6. N7 R-c, RL 119, "d0-6 is confirmed by C+D (c52ea75b, PR 46 0673cb9c)". Record: "C and D confirmed the build at e4365f17 with three additions, as relayed" (SW 789) and "New build sha256 c52ea75b." (SW 798). 0673cb9c is in no record.
7. N9 G5-b, RL 138, "answered by design (:602 option (a))". Record W7: (a) is the first of three things the amendment must name (OA 538-539), under "**Owed before Part D's amendment freezes**" (OA 536), and the block says "**The claim is limited until the owner answers.**" (OA 532).
8. N9 G5-d, RL 140, "The plan (:1586) calls it an available path, not a result." Line 1586 is in `g5-readout-variants.md` (copier's Source, OA 641), not the plan. Its words: "These available paths are neither a D1 result nor a registered D2/Part C campaign." (OA 654).
9. N10 G9-a, RL 147, "one-turn legs are NOT YET REACHABLE until a REACHES ANSWERS census result". Record W16 is narrower twice. Scope: "Any leg that needs recurrence or a join to change a one-turn posed answer is NOT YET REACHABLE" (OA 737); "NOT YET REACHABLE covers reservoir and join legs only." (OA 754); a whole-pool arm "stays readable on one-turn problems" (OA 746). Re-opening: "It re-opens when the read-length row lands or when the three-turn answers are re-read with a solved learner." (OA 749-750).
10. N11 G3-e, RL 160, "dev-gate attempt 3 read and signed". Record W4 has the read and no signature line (OA 439-468); its only "signed" is "all 14 signed perturbation reads" (OA 455-456).
11. N9 G5-a, RL 137, "pauses dev runs on 11510-11525". Record: "holds the D1 confirmatory block and pauses dev runs" names no seeds (SW 894); the D1 seeds it names are "11410-11425" (SW 876). 11510-11525 is in no record.

### Differs from an earlier-dated record (both can be true)

12. N6, RL 106, "G4, G6, R2 and G10 have no running owner". Census of 2026-12-06 lists "G10/RSI (28/44)", "G6 (24/26)" and "G4 (36)" under "Excluded (running owners)" (OB 263-265); R2 is its item 1 among parts with no running owner (OB 270).
13. N10, RL 148, "The G9 re-cut has no running owner". Same census lists "G9 re-cut (14/29)" among running owners (OB 265).
14. N7 R-b, RL 118, "growth is 1,210/1,240 at 00:15Z". Last record: "1,104 of 1,240 done on Luan's machine" (OA 1031).
15. N7 R-c, "Cloud seeds 50070-50075 are run but unread". Record at its head: "nothing run on spent seeds yet" (SW 780).
16. N11 G3-d, RL 159, the two guards listed as "Not built". The only record is the 2026-12-06 census: "not started", "build needs Luan's yes (c)" (OB 281-282).

### Resting on the note alone

- **N6 (RL 106-110).** The routing sentence; 'print them as "unconfirmed, owner idle"'; "P9e, P11b and P16 were parked by the coordinator on 2026-12-11"; "decision 6 has no signed file yet. The options are C+D's AGREED relay of 01:00:48Z"; 'both belong under "What is Luan's"'.
- **N7 (RL 117-121).** "still on the lock; nothing is pushed as of 03:03Z"; "PC seeds 50076-50089 are queued after growth"; "there will be one read of all 80" (the record gives "80 runs", SW 787, not the single read).
- **N8 (RL 127-130).** "S-a through S-d are all correct"; "the owed ac1d look is not started" (the record says only that the look "is owed", SW 1410).
- **N9 (RL 137-140).** "No D1 result exists yet; SOURCE_BINDING still None."; "D1 never ran"; "has not run" (twice); "the names P9d/P11c appear nowhere in PR 25"; "GrownReturnPort (growth/grown_code.py:236) is PART of connection 6, the mechanism of the declared port"; "Connection 6 is credited only by PD-R4 in D2".
- **N10 (RL 147-149).** "not on main"; "The lifting amendment must address both."; "the re-cut lines near 514 and 559" (OB 314-322 lists other re-cut lines); the instruction to carry "T117a NOT bound" as a dated R1.x line; "PR 31's copy is then marked superseded"; "(coordinator holds it)"; "Decision 6: no signed file exists." and "option C with D's three folds, as relayed at 01:00:48Z".
- **N11 (RL 155-163).** "not PR 23's work" (the copier's Source lines put both files on `claude/project-thread-20muvq` at 59a8d09aa, JP 1493 and JP 1519; no record text says where they live); "no run record (only runners, T0 baseline, C9/C10/C16)"; "since 12-06"; "grown-output band rows (a)(b)"; "fb0cd3132"; "A fixture night phase (N=16)"; "no conflict, different layers"; "Grower._guard_retention"; "with no unscoped bound"; "only through run_held_arm (growth_campaign.py ~1016, 2c9607d62); the plain arm and sequence runners pass no held="; "no record of either measurement"; "the posed-path instance. C16 exercised only the neuter half; the full charge is not shown."
- **N12 (RL 236-238).** "The ruling on the drift past 1,024 is C and D's to make"; "the out-of-trial deposit guard ask has not reached Luan yet"; "I'm sending the decision 6 file to C+D to confirm."
- **N13 (RL 244-277).** "C won't sign 6a5a88952"; "D has already confirmed the content."; the whole C+D text: options A to D, "k = 3", the three adoption conditions, "Owed before any build, under C", "decision 2's question, which is open", "it collides with P4b unless decision 2 allows it", "in the Santurkar form". Two things it leans on are in records: what block 50070 showed (OA 1051-1055) and the 50050 finding (TFD 369-371).

## Question 4

**Who makes the ruling.**
- No record in the pack names who makes the pending drift ruling. The owed line gives its two forms and no maker: "OWED (C+D 2026-12-11), drift ruling: mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1 mix crosses 0.051 between 1,024 and 2,048 units (the coin rescale does not touch it). Live joins hold at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a capacity bound) until a ruling: change the sign forcing under 8:1, or accept it on a measured read of mean weight vs N that shows no harm." (Z46, SW 1841-1844).
- The code says the same: "Live joins hold here until the drift ruling, never a capacity bound (C+D 2026-12-11: a dated safety hold on the live join path only; the ruling changes the sign forcing or accepts it on a measured mean-weight-vs-N read)." (Z47, SW 1859-1861). The refusal text: "before the sign-forcing drift has a ruling (C+D 2026-12-11)" (Y7, AD 367-368).
- The sign forcing as it stands was ruled on 2026-10-29 by the lane integrator and accepted by the launcher: "AMENDMENT 1 (2026-10-29 ~20:24, integrator; enforcer #7260 on ruling #7203)" (JP 88); "RULED: in B1, an entry whose pre is a signed unit (self included) takes weight s_pre * |U(-w,w)|" (JP 91-92); "AMENDMENT 1 ACCEPTED (launcher D-89, 2026-10-29 ~20:28), with one condition" (JP 101). Copier: "It is NOT a ruling by the owner." (JP 10).
- D-89's condition stands beside Z46's "change the sign forcing" unreconciled: "If |<J>| crosses the threshold, that is a FINDING for the growth arc (reported, with the outlier), never a reason to drop Dale's sign." (JP 106-107). The threshold is "a detector threshold for a reported FINDING (D-89), never a stopping rule or a cap." (JP 113).
- One line in the pack names a decider, and it names the owner. It is an advocate's position in the 2026-10-29 debate, not a ruling: "If `signed` crosses, the owner decides between Dale on recurrent edges and zero mean. It never becomes a cap." (JP 405).
- Notes: "The ruling on the drift past 1,024 is C and D's to make, and it hasn't been made yet." (N12, RL 236). That C and D make it rests on N12 alone.

**Has it been made.** No.
- "The drift past 1,024 is still unruled and still gates any live join above 1,024." (Z50, round-2 ruling of C+D, ~02:13Z 2026-12-11, SW 1941-1942).
- "no read crosses it, since the mean-weight drift ruling is still owed" (Y27, AD 1357-1358). "an owed ruling of its own; live joins stop at JOIN_GROWTH_LIMIT = 1,024 until it has one" (Y5, AD 292-293).
- The finding behind it is report-only: "the drift-line crossing comes from Amendment 1's sign forcing under the 8:1 mix, not from re-pointing." (Y4, AD 181-182).
- Notes N5 and N12 agree: "add the drift past 1,024, which is still unruled." (RL 64).

**What needs Luan's yes, by the records.**
- The first live join: "The first live join is Luan's own yes." (AD 868). "No outcome licenses the live join, which stays Luan's own yes." (AD 1303). "First run on the live brain stays Luan's own yes." (JP 996). The owed ask: "the first-live-join ask to Luan must say in plain words: joins go live WITHOUT the coin until read (b) (the NOCOIN arm) says otherwise" (SW 1837-1838).
- Deleting the coin code: "Deleting it is Luan's call." (SW 1869); "deleting it is your call." (SW 1924).
- Re-pointing on the live join, if a read ever credits it: "re-pointing may be proposed for the live join, as Luan's call with the dose read's result beside it." (AD 1503-1504).
- The retention trade: "Under decision 2, a retention cost of re-pointing is Luan's trade." (SW 94).
- Put to Luan as a recommendation, not an ask: "Recommendation to Luan: (a) no live join until the NOCOIN contrast reads." (SW 1931).
- No record says the drift ruling needs Luan's yes. The growth target is already answered and is not what the hold decides: "reading: reservoir growth is not capped at any N" (SW 940), and the hold is "never a capacity bound" (SW 1843).

**Where a record and a note differ.**
- N6 says the drift "is ruled by C+D" (RL 110); Z50 says it "is still unruled" (SW 1941-1942). N12 reads N6 as meaning the ruling is C and D's to make (RL 236).
- N6 puts it under Luan: 'both belong under "What is Luan's"' (RL 110). N12 gives it to C and D (RL 236). The records put only the first live join, the code deletion, the credited re-pointing and the retention trade under Luan.
- N12 says "every live join also needs Luan's yes" (RL 236) and N6 "live joins still need Luan's yes" (RL 110); the records say "The first live join".
- N1 says "a 1,024-unit stop on live joins" (RL 13). The older owed line said "Live joins stop at" (AD 313); the later one says "Live joins hold at" (SW 1842), and N5 reports 'The owed log says "hold", not "stop".' (RL 63).

`PACK\join-law-replica-1210.md` and `PACK\freshness-sweep-1210.md` mention the drift line and the sign forcing. Each describes itself as the design thread's own script and output ("Nothing here is a project measurement.", join-law-replica line 10; "It is this thread's instrument, not project code.", freshness-sweep lines 5-6); neither is an owning thread's record and neither is relied on above.
````
