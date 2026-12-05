# DRAFT, pre-data -- PL, a pairwise look-ahead pick: the named fallback after O1 failed (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B. Nothing runs before A+B confirm and its seeds are board-claimed. No engine code.
Why: the O1 contest (docs/handoff/g4-selective-readout-DRAFT-1205.md section 9, head e794d00f) failed its bar
(12/10/7 of 16 at D = 26/52/104) while dropping a witness on 13 of 48 seeds (1/13 solved). Section 7 item 3 names
the pairwise look-ahead as the fallback when O1 fails and witnesses were dropped. Both held.

## 1. What the contest says the rule must fix (three findings, in order of weight)

1. **Joint units.** The c1d witnesses help only together, so any one-at-a-time score misses them (FORCED vs INC 27-0).
2. **Fitted companions dilute.** FORCED (both witnesses + the incumbent's 7 best-fitted units) solved 13/15/11;
   CEIL (both witnesses + 7 random) solved 14/14/15; O1 with both witnesses kept solved 28/35. Keeping both witnesses
   and then filling to 9 with fitted units can still miss 14/16. So the rule must also STOP once the learner reads
   validation right, not fill to m.
3. **Cost and stability.** O1 taught a fresh copy per pick (up to 9 x 40 epochs, a median of ~10k presentations,
   about 3x a whole attempt), and most copies had not stabilised in 40 epochs.

## 2. The rule (PL)

Per problem segment, before adoption, after O1's silent and duplicate drops:
- **Score (inside the learner's cone).** For a single unit u or a pair {u, v}, the gain is the drop in the residual's
  sum of squares from a SIGN-CONSTRAINED least-squares fit of the units' validation features to the CURRENT residual
  (out weights >= 0 for an E unit and <= 0 for an I unit, per label: PR 43's grown-output bound). That is a 1- or
  2-variable closed form per label, so it never credits a combination the learner cannot reach (A+B's least-squares
  objection was about unconstrained fits over-crediting outside the cone).
- **Residual = the learner's own.** As O1, the residual is read from a detached copy of the learner (sinks removed)
  through the real reader. Change from O1: ONE running copy, carried across picks. After each accepted pick the
  picked units are installed on that copy, and it is taught a further E_step = 40 epochs on its own stream (stable-10
  early end). Teaching then accumulates, as the real loop grows units into a learner that has already learned. Total
  copy teaching is at most 9 x 40 = 360 epochs (2,880 presentations at 8 items), about 0.9 of one attempt. That is
  roughly a quarter of O1's cost.
- **Step.** Let g1 be the best single gain and g2 the best pair gain over all pairs of the remaining candidates. Take
  the pair if g2 / 2 > g1 (gain per unit added) and it fits under m, else the single. Ties go to the lower unit_ids.
- **Stop.** Stop when (a) the running copy reads every validation presentation right (the learner already solves:
  more units only dilute, finding 2), or (b) the best gain is under 5 % of the starting residual's sum of squares, or
  (c) m = 9 units are kept. 5 % is a pinned pre-data value; the reason is finding 2, not a fit to data.
- Recorded per seed: picks (single or pair), witnesses kept, stop reason, copy epochs per step and stable flags, the
  total copy presentations, and pair-search size.

**Cost at millions of neurons.** Pair scoring is C(C-1)/2 two-variable fits over V validation rows and L labels, per
segment. C is a segment's candidate pool (K x m = 36 in G3 today; 106 at this contest's largest D), so 630 to 5,600
tiny fits, independent of brain size. Copy teaching is at most one attempt per selection. A label's fan-in stays the
units kept in its segment (at most m per batch). If C ever grew large, pair search would be cut to the top P singles
plus each single's best partner. That is not needed at today's sizes and not built.

**Never forget.** Admission-time only (pruning before adoption is allowed). No silencing, no deposit change, no PR 43
amendment, no new G10 setting (m, E_step and the 5 % stop are frozen values).

## 3. Contest, bar and seeds (pre-data)

- c1d cells, paired by seed: P0, INC, O1 (the O1 rule exactly as contested, as the comparator PL must beat), PL,
  CEIL. FORCED is dropped (cause already CONFIRMED). D = 26, 52, 104; 16 seeds a cell; stack off; one attempt of
  E = 400; bars read on the future read.
- i.S0C1 cells: N0, INC, PL, ALL. Stated weakness: in the O1 contest S0C1 barely diluted (unselected 46/48), so it can
  show PL does no harm but not that it helps. It stays only as the "no loss" requirement. The loop-produced block
  waits for the reseeding fix.
- **Bars:** PL solves >= 14 of 16 at every D on c1d, AND beats INC on the exact one-sided paired test at 0.05 pooled
  over D. Reported beside it: PL vs O1 (same test), seeds lost against INC, witnesses kept, and how often stop (a) fired.
  S0C1: PL loses no more seeds than it wins against INC, pooled; a D where every cell solves <= 2 of 16 reads NOT
  INFORMATIVE, and if all three do, PL is not adopted (8.4 item 2).
- **Seeds asked:** 10800-10895, inside G4's unallocated 10600-10999 and after the exposed contest block 10704-10799.
  c1d: D26 10800-10815, D52 10816-10831, D104 10832-10847. i.S0C1: D26 10848-10863, D52 10864-10879, D104 10880-10895.

## 4. What a fail means

If PL misses the bar, selection alone is closed for this learner on jointly useful units at these crowd sizes. No
selection rule is adopted into G3, and the incumbent pick stays with its known failure disclosed. Any G3 null in an
arm that admitted units which did not help reads INCONCLUSIVE (standing rule). The dilution question then rests on O2
(the earned credit gate, design-complete in docs/handoff/g4-o2-credit-gate-DRAFT-1205.md) after G2's repair. If PL
passes, a dated pre-data amendment replaces the pick in G3's targeted_source, removes the old one, and enters PL's
copy teaching into G3's matched-epoch accounting.

## 5. Relation to O2

PL decides which units are ADMITTED; O2 decides which admitted units get CREDIT, and works on units that arrive
without any pick (T2's W1 decoys). They stack: PL can pass and O2 still be needed for T2. Both are re-read after G2's
repair. PL's stop rule (a) also cuts the fitted-companion dilution that O2 would otherwise have to absorb.

## 6. DECIDED by A and B (two rounds, sides swapped; relayed 2026-12-05 17:52Z) -- folded, pre-data

Losing positions recorded: A, "not declared closed" with no limit on further attempts; B, "closed for good" with no
middle outcome, two separate later reads, and the per-seed null alone. Where this section differs from sections 1-5,
it wins.

1. **Pins.** The 5 % stop applies to the TOTAL gain of the pick about to be taken (a single's gain, or a pair's gain
   for both units). The 5 % value and stop-when-right were shaped on the exposed block 10704-10799, so only the fresh
   block 10800-10895 counts. Comparison cells get NO extra teaching to match the copy's up to 360 epochs. Every cell's
   total presentations (attempt + any copy teaching) are reported beside its solve count.
2. **CEIL is a positive control** on the new block. A D where CEIL solves fewer than 14 of 16 is not informative for
   the bar. If fewer than two D are informative, the contest is UNREAD (no verdict).
3. **Outcomes.**
   - **PASS**: 14 of 16 at every informative D, and PL beats INC on the exact one-sided paired test at 0.05.
   - **IMPROVES, BELOW THE BAR**: PL beats INC but misses 14. Not adopted.
   - **FAIL**: PL does not beat INC. Reads "selection alone closed at these sizes".
   Whatever the outcome, PL is never re-run with changed values, and no further selection rule is contested on this
   learner before G2's repair. Any later contest needs a new dated design that both reviewers confirm.
4. **A pass reads "candidate" only.** The claim says "jointly useful PAIRS"; sets of three or more are outside the
   rule. Before any G3 amendment there is ONE later read: the loop-produced block (real source, no hand-built
   witnesses, on the reseeding-fix build), run on G2's repaired stack on fresh seeds reserved now. **Reserve asked:
   10896-10943** (D26 10896-10911, D52 10912-10927, D104 10928-10943; cells INC, PL, ALL), the next 48 of what
   remains of 10600-10999.
5. **What a batch is under PL** (this amends section 4's wording). The held-problem assertion filters candidates.
   The batch is what the pick keeps (one to nine units). Spend counts the units admitted. Evaluations count every
   candidate scored plus the copy's presentations. The contest reports the sign make-up (E/I count) of each kept set.
   G3's rule that a batch's last unit is inhibitory is NOT changed silently: a pass requires the G3 amendment to amend
   that rule by name.
6. **Nulls, report-only (both).** Per step, the same pairs are scored against a SHUFFLED residual (rows permuted) and
   the largest gain is recorded. Per seed, the whole pick is rerun on a LABEL-PERMUTED residual, recording how often a
   pair is taken and its gain. Per pick, whether the pair taken was the witness pair {0, 1}.
7. **Limits stated.** With held problems the assertion runs first, pairs form only among passing candidates, and
   unpicked candidates get no birth row. This contest does not test PL WITH the assertion (G3's pool will differ). The
   copy's teaching draws from its own stream and never advances the learner's stream; that is a red (the live arm's
   epochs_taught and next schedule epoch are equal before and after a selection).

### 6.8 A+B CONFIRM section 6 at 3d8900ca (relayed 17:53Z); reserve 10896-10943 accepted; three lines added

1. Outcome gap: if PL reaches 14 of 16 at every informative D but does NOT beat INC on the paired test, it reads
   **AT THE BAR, NOT BEATING INC**: not a pass, not adopted.
2. The paired tests (PL vs INC, PL vs O1) pool the INFORMATIVE sizes only, so a size CEIL rules out is not counted on
   one bar and ignored on the other.
3. The later read on the reserve **10950-10997** (moved by 6.9) has cells but no bar yet. Its bar and outcomes must be a
   dated text that both reviewers confirm before any of 10950-10997 is read. 10896-10899 and 10944-10949 are not
   claimed by this note. (Wording fixed 2026-12-05 18:09Z on reviewer A's read.)

### 6.9 Dated pre-data line (2026-12-05 18:06Z): board lines

- 10800-10895 CLAIMED as dev, SEEDS.md line 81 (board sha f1bf0119...). Luan's "Yes" (17:57Z) to running this contest.
- The reserve for the later loop-produced read MOVES from 10896-10943 to **10950-10997** (D26 10950-10965, D52
  10966-10981, D104 10982-10997), SEEDS.md line 82, RESERVED, not to run before G2's repair. 10896-10943 overlapped
  10900-10949, which g4-wiring-prior.md names as the G4 Part B repair re-run block; that reservation stands.

## 7. RECORD -- the PL contest (run 2026-12-05 18:08-18:3xZ on head bbcc989e; SEEDS.md line 81; Luan's "Yes" 17:57Z)

Rows: specs/022-unified-brain-arc/evidence/g4-part-d/pl-contest-1205.jsonl (432 cells, 0 refused, head in every row).
Readout: as the O1 record (canonical incumbent, stack off, 52 inputs, rank code, t_post 6; silent lines tied by index).
Bars on the ONE future read. Solved of 16:

| c1d | D = 26 | D = 52 | D = 104 |
|---|---|---|---|
| P0 | 16 | 16 | 16 |
| CEIL (positive control) | **15** | 12 | 10 |
| INC | 11 | 2 | 4 |
| O1 | 13 | 6 | 6 |
| PL | 14 | 15 | 11 |

| i.S0C1 | D = 26 | D = 52 | D = 104 |
|---|---|---|---|
| N0 | 0 | 0 | 0 |
| INC | 15 | 15 | 16 |
| PL | 13 | 12 | 15 |
| ALL | 15 | 15 | 16 |

**Outcome: UNREAD (no verdict).** CEIL reached 14 only at D = 26, so fewer than two sizes are informative (6 item 2).
At the one informative size, PL vs INC is 5 won / 2 lost (p = 0.23). Per 6 item 3, PL is not re-run with changed
values, and no further selection rule is contested on this learner before G2's repair. **S0C1 no-loss requirement:
NOT MET.** PL lost 6 seeds to INC and won 0, so PL harms S0C1. **Candidate: no.**

What the rows show (descriptive, not a verdict):
- **The pair step never fired.** PL took 0 pairs on all 96 PL seeds, and never took the witness pair. The
  sign-constrained pair gain never beat twice the best single gain. So this contest did not test "pairwise look-ahead"
  at all; the pairs-only claim is untested.
- **What moved c1d was stop-when-right.** On c1d, PL kept 2 to 7 units (median 2-3) and stopped "right" on 39 of 48
  seeds, with ONE witness kept on 45 of 48. A small set (one witness plus one or two units) that the learner already
  reads right, read fresh, solved 40/48. CEIL solved 37/48 and INC 17/48. Finding 2 of section 1 (fitted
  companions dilute) is consistent: keeping fewer units helped more than finding the pair did.
- **What hurt S0C1 was the 5 % stop.** On S0C1, PL always stopped after ONE unit (the second pick's gain was under
  5 % of the starting residual), and one unit is often not enough (40/48 vs ALL 46/48).
- **The score is near chance (report-only null).** The median best pair gain on a row-shuffled residual (10.7-11.0 on
  c1d, 10.0-10.5 on S0C1) is as large as or larger than the real first pick's gain (9.6-9.7 and 5.0). The label-
  permuted whole pick took no pairs either. The cone gain, as pinned, carries little signal at these sizes.
- **Copies:** 121 of 141 c1d steps and 48/48 S0C1 steps had not stabilised within 40 epochs. All kept units were E
  (no I unit was ever kept). Total presentations, median per cell: PL 4,624 on c1d (copy plus attempt; O1 11,296,
  INC 12,800, CEIL 928).
- CEIL fell from 14/14/15 on the O1 block to 15/12/10 here. Between-block variation at n = 16 is large, which is why
  the positive control gates the read.

Reading for the design question (not a verdict): on this learner, the reliable lever seen in two contests is HOW FEW
units the readout must share credit with, not which pair is found. That points to O2 (credit gate) and the decided
segment-size procedure after G2's repair, not to another selection rule; 6 item 3 already closes selection contests
until then. Stack off, provisional.

### 7.1 A and B CONFIRM the reading (relayed 18:24Z; A recomputed every count from the 432 rows). P8 disposition per component

UNREAD on the main bar, S0C1 no-loss NOT MET, candidate no: confirmed.

1. **P8, by component.**
   - **The 5 % stop: MEASURED HARM past a pre-registered line.** It left a single unit on all 48 S0C1 seeds and lost
     6-0 against the no-loss line (one-sided sign test p = 0.016). Deleting the rule is allowed, with no re-test and
     no scale-retest entry. It is not carried into any later design. Rows and record stay (evidence is not code).
   - **The pair step: never fired, so its check was blind.** INCONCLUSIVE under P8 item 4, no NULL-RECORD, no claim
     about pairs either way. A later design may bring it back by a new dated text after G2's repair.
   - **Stop-when-right: a hypothesis only** (the score was near chance on the shuffled null). Any use needs its own
     dated design after G2's repair.
2. The descriptive c1d numbers (40 of 48; pooled PL over INC 27 seeds to 4) come from a block the control ruled
   UNREAD. They must not be quoted as evidence for a stop-when-right rule.
3. **The control was wrong, and both reviewers own it.** CEIL was not a ceiling: PL beat it at the two larger sizes,
   because filling to nine units dilutes. The witnesses-alone cell (P0, 16/16 at every size) is the real ceiling.
   Any later contest keys "informative" on a control that cannot be beaten (P0 or the witnesses alone). This contest
   is not re-read; UNREAD stands.
4. Seeds 10800-10895 are spent and EXPOSED. The reserve 10950-10997 does not run for PL. It stays reserved, and is
   released or re-purposed only by a dated line.

Code: the PL instrument stays as the instrument of record for these rows. Its gate refuses every cell outside the
spent block, so nothing more can run. Removing the 5 % stop or PL from g4_part_d.py, if wanted, is a separate commit
made only after this disposition, and the deletion is noted here.
