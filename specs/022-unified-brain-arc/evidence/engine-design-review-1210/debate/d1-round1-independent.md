<!-- Debate round 1 on engine-design-2026-12-10.md (d1). Reviewer: independent analyst (egm inventive-catalyst,
     read-only). It was given the pack files only and never saw the design draft. It was asked three questions:
     Q1 the cause of losing tasks A and B and the cheapest experiment that tells the causes apart; Q2 the next
     reader change with predictions per cell; Q3 whether growth has been shown against a network built at full
     size. Returned 2026-12-10 14:43 CST. Saved verbatim below; nothing edited. -->

# Independent analysis, 2026-12-10

Sources: the nine pack files in `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\` only. Keys: TD T131-TAIL-FIX-DESIGN-DRAFT-1206.md; TR T131-TAIL-FIX-BLOCK50070-RESULT-1210.md; GR T131-GROWTH-ROW-PREDATA-DRAFT-1206.md; LK g3-learnability-look-1208.md; FB g3-filtered-births-DESIGN-1208.md; AP A-sign-pool-births-counted-1209.md; AG A-sign-filtered-guard-counted-1210.md; RB REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md; EX EXCERPTS-other-branches-1210.md. `TD:141` = line 141. **[inf]** = my inference.

## Q1. Causes, ranked

**A and B lost** (F2, F2z, Fb, all Fk: TD:127, TD:336, TR:33, TR:51-54)

1. **Out-voting on shared lines** [inf; margin reading untested, TD:141]. Every deposit lands on shared pool lines (TD:10-12), so learning C raises C/D drive on old items until it beats a thin margin. On `threew` keeping rises with margin: F2 3/20, Fb 8/20, E0 20/20 (TD:337).
2. **Old weights truly overwritten.** Signed wording infers this from below-chance accuracy (TR:105-108); cause 1 produces that too [inf].
3. **Too infrequent replay** and **too few lines** are contradicted: loss ignores replay rate (TR:56-58), and `inter` is 20/20 for F2, Fb, Fa, FkK64 (TD:335, TR:32).

**Task three never learned** (E0, F1L, F1E: TD:127)

1. **Count-proportional surplus of the ungated, unclipped +1** (untested reading, TD:141-142, TD:184-185). E0 also fails `inter` from scratch (TD:335), but `inter` holds about 200 items per old label against 80 per new (TD:89, TD:298-299): no clean capacity control [inf].
2. **E.S1 cannot fit random labels** (TD:190-193), though one smoke seed also misses the structured C' (TD:219-220).

**Cheapest experiment.** Re-run `three` (F2, FkK64, E0) and E0's `inter` on a spent block with one added end-of-cell read: accuracy with the argmax restricted to the two old-label neurons on A, B and held-out A items, and to the C/D neurons on C items (about a minute per run, TR:70).

- Old-neuron read near 1.0: weights intact, labels out-voted; test a read-side fix.
- Near 0.5: weights destroyed; only weight protection or separate lines can help.
- E0's C/D-only read high: C learned but drowned. Near 0.5: E.S1 cannot fit it.

## Q2. Next test: Fc, Fb's deposit with a baseline-subtracted read

**Compromise accepted early.** The stop rule (TD:181-182) was reached after varying deposit and replay, never the read [inf]. Run Fc only on Q1's first outcome.

- **State.** Per line, k_i: the drive a unit weight on that line gives, probed through the reader's own read path as theta was (TD:81-83), averaged over the line's first 2,000 taught presentations (H, TD:27), then frozen; 0 until then, so the reader starts as Fb. Per label neuron, b_y = sum over lines of w_yi x k_i: its drive on an average percept. Assumes drive linear in weights; the pack gives no E.S1 formula [inf].
- **Deposit.** Fb's rule (TD:10-11, TD:172-173): +1 to the taught neuron on the item's active lines when the answer is wrong or its margin is under 4 theta; -1 to the wrongly answering neuron. Each deposit updates that neuron's b.
- **Read.** Answer = argmax of (drive_y - b_y); the gate's margin and theta use this score.

**Differs from:** E0 (ungated +1); F1L, F1E (label-count scaling, TD:21-28); F2, F2z (gate at theta or 0, TD:81-83); Fb (same deposit: the control); Fa and all Fk arms (stored items replayed, TD:166-171, TD:272-284). All read raw drive [inf].

**May violate:** R7, if retrofitted to a solved learner or k is re-estimated (EX:102-103); R6, by one O(lines) recompute per freeze (EX:100-101); R4, if b is scaled by width (EX:96-97).

**Costs.** O(lines + labels) state; k goes stale if a join re-points pool entries (EX:165-167) [inf].

**Predictions [inf]**, against Fb's row (TD:331-337):

- ladder, dose, volume, inter: pass as Fb does; the twin loss stays, forced by construction (TD:231-234).
- three: C learned; A and B drops well below Fb's 1.0; 18/20 uncertain.
- threes: pass, low confidence; the pack holds smoke only (TD:219-220).
- threew: at least 18/20, against Fb's 8/20.

**Failing input.** New-label items that nearly duplicate old-label items, like G3's stuck pair whose deciding part is 3% of the input (LK:276-281): a per-line mean cannot remove item-specific overlap [inf].

## Q3. Growth against a full-size network

Not shown.

**Measured**

- Growth against no growth, counted: GROWTH 8/8, BARE 0/8, warm key, every solve installed at sleep and none learned (RB:8-13, RB:38-46); cold, three dev seeds only (LK:455-462).
- The counted cold rows have no no-growth arm: POOL 23/24 against TEXT 0/24 compares birth forms (LK:474-480, AP:9-13); FILTERED is 24/24 (AG:10-15); a single random birth matches both (LK:483-486, LK:545-546).
- `threew`: E.S1 keeps and learns on 20/20 with lines only task C uses (TD:343-345); a reader born with them would be identical, as silent lines take no deposit [inf; red owed, GR:61-62].
- A presized stateless expansion did not solve S1C0 plain (EX:15-19, EX:29), and G3's fixture is i.S1C0 (RB:25). That contrasts unit kind, not birth time: G3 units feed context into the pool (LK:361-367) [inf].

**Not measured.** Any arm holding the final unit count from the first presentation; the judged growth block (TR:84-85; one smoke seed only, GR:175-178); live use (EX:147-148).

**Settling comparison.** PRESIZED against GROWN at matched final count, same seeds and endpoint, paired by the exact McNemar rule (FB:97-98): on i.S1C0, the same `birth_key` births (FB:15) admitted before teaching; on `three` and `threes`, stand-in (b) pools (GR:122-124) present from presentation 0.

**Growth earns nothing if** PRESIZED solves and keeps on at least as many seeds, with no significant set favouring GROWN. Growth is then only a memory schedule (GR:142-145).
