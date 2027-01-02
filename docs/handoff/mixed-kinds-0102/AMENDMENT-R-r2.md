# Amendment (r), r2, 2027-01-02: one brain that holds different kinds of problems

**This is the FIRST HALF of the text that (p) 6 promises by 2027-03-31: different kinds of problems on one ledger, in throwaway homes.** The second half stays with
the thread "Build the G3 growth runners" (11:00Z): the live brain's rule, a limit for the whole brain with the measured time per answer, and what becomes of BETA. It takes over `rule_for` from here.

**r2 is r1 (760cd815a4c4) with the joint list of A and B (11:18Z, signed once the list is in) and five points of the growth thread (11:17Z).** What changed is listed at the end.
The part "The amendment" goes into `g3-growth-loop.md` after (q). That file is closed for registrations only.

**Seen before this text was written, in scratch, on the used seeds 9900 and 9901, not counted:** c1d then f16, c1d then f64, and f64 then c1d each passed both problems with nine units each.
**Then, while r1 was being read, one scratch brain went through the whole order planned for 9900 and passed all four** (`gs.t0.p3.0` 99 units, c1d 9, f64 9, `gs.t1.q3.1` 99), in one process, with no record of its answers. So for 9900 a pass is
known beforehand; what the practice adds there is the restarts and the comparison of every answer. The order for 9901 was stopped after f64 had passed, in the middle of its first `gs.` problem. So 9901 is the open one.

## The amendment

**(r) sets aside, within its scope only:** (h) 1 "second growing problems stay refused" and (h) 9 "no part-, run- or dated value", as (p) and (q) do; (p) 1's "only `gs.` problems"; `solo_home`'s rule that a
`gs.` id lives with `gs.` ids only; and `HELD_FILLERS` of 2026-12-28, by the better check in point 4. (p) stays as signed on its own ledgers. **(q)'s mark ends with (r):** `flat_memory_v1` and `mark_memory` leave in the build
that brings (r), their tests move to an (r) ledger, and (q)'s terms stand here as (r)'s (point 2).

1. **Scope.** A ledger whose `budget_rule` marker `flat_mixed_v1` stands before every other non-standing problem row and pose row. Kinds: `gs.` rules, c1d, ii.xor and the three memory
   problems (`i.S1C0.f16`, `f64`, `f256`), in any order. Throwaway homes only. One module writes the mark (`instruments/shared_home.py`, `mark_mixed`); it refuses the live home and the growth confirmation's ledger. No ledger carries two marks.
   **The place of the mark is no precedent.** A brain that already lives may have problems on its ledger before any mark. The second half must say how such a brain gets its rule.
2. **Terms belong to the kind of problem.** The mark's row holds the list: each kind and its terms. `Ledger.rule_for(problem_id)` reads it from the row, never from today's code. So a kind that is added to the code later
   is refused by name in a home marked before (`FLAT_FIRST_SCOPE`): its terms would have been written after the first problems' spending was known.
   - **`gs.`:** (p)'s points 2 to 5 and 7 to 14, unchanged, with the label "flat budget (p), not beta".
   - **Every other kind,** word for word what (q) gave it: it opens at the first budget, 52, whatever was solved before it, with no baseline. That admits five batches of nine, 45 units. The floor stays: a budget below the number of
     taught texts is refused. There is ONE draw: `new_teaching` is refused (`FLAT_ONE_DRAW`). Label: "flat budget (r), not beta". 52 is an allowance, no claim that it is enough.
   - BETA is never set, checked or read; BETA, POSED_PATH_CHECK and CARRIED_CHECK_OPENED stay None. (h)'s runners refuse the ledger. An unmarked ledger still stops at `BETA_UNSET`.
3. **What one brain can spend, and what it doesn't do.** There is no limit for the whole brain yet. By the terms a `gs.` problem admits at most 135 units and any other 45: the practice's four problems at most 360.
   **This brain stores side by side, it doesn't combine.** Every unit is born for its own problem alone, so no later problem hears an earlier one's neurons. Luan's rule is existing neurons first, new ones only when those can't.
   (r) doesn't test that and must not be quoted for it. What each kind does here before it grows: a `gs.` problem fails four attempts first, a memory problem one, and both hear the pool alone in them. c1d grows at once, as in the growth
   confirmation. That is a known gap, not repaired here.
   **Why `solo_home` may go here.** The rule stands because these families share words, and they do: "axe" is a filler and a word of both `gs.` problems. Here each problem has a reader of its own, a unit is heard only inside its scope, and every held
   answer is compared exactly at each commit. A taught `gs.` block is still used once, and the new block still comes last among the `gs.` problems. `c1dw`, `gf` and `say` ids stay refused.
4. **How a plain unit is judged on every whole lesson of a held memory problem.** Whether a plain unit fires depends on the text of one turn and on arrivals: `PosedActor._turn_features` (`readout/posed_problem.py`) takes each turn's
   spikes from `kept_latencies(plain, ip.ranks(text), tau, afferents)`, where nothing of an earlier turn and no role enters. A held read starts with no arrivals. So a plain unit that is silent on every turn text is silent on every whole lesson, in any order of turns.
   - **The check.** On an (r) ledger, at the pose and again before every plain batch, the turn texts of all lessons the held problem was bound with are compared with the two sets that the judges really read: `Held.texts` (the grower) and
     `first_round()` (the door). The key is the text alone, as it is theirs. Both hold every text: plain units may grow, and those two judges judge them. One text more, a reader that isn't in this process, or a solved problem that isn't held: refused, `HELD_FILLERS`.
   - **Measured:** f16, f64 and f256 have ten turn texts (two cues, four fillers, four questions). The first epoch holds all ten and no later one adds any: f16 and f64 over 480 epochs, f256 over 60, on twelve used seeds (A's count), the validation and
     future texts included. So a silent plain unit can't change a never-taught answer of these problems either.
   - **A plain unit with links** (`pre`) fires with another unit, so its own text doesn't judge it. None is grown here. A batch that holds one is refused while a problem with fillers is held or solved.
   - On every other ledger, and for a group's own units (`grow_pairs`), `HELD_FILLERS` stays as it is.
   - A unit whose scope leaves the held problem out is not judged, as today: its feed to that reader is zero. Here every unit has its own problem's scope, so this is the usual case. The check guards a unit without one.
5. **Memory units** keep the addition of 2026-12-28 whole: judged on every lesson taught, `HELD_SCHEDULE`, one attempt without units first. Source: `memory.alif.v1` on today's pool. If the memory plan keeps another kind, this changes by a dated line.
6. **A fault this met, and its repair.** c1d's check (`four_refits.v1`) teaches scratch copies. In a brain that holds memory units each lesson's row must name the digest of its turns, and that one place did not: it crashed with `MEMORY_ROW`.
   Repair: the same key as everywhere else (`memory_key`). Without a memory unit in the brain it adds nothing, so every older row and result keeps its bytes.
7. **No unit set.** "No reader joins a brain without units" (N39 B3) counts units of any kind in the list, not only of `gs.` problems.
8. **A cut run.** A `gs.` problem goes on ((p) 9). Any other kind starts again. Going back to a copy of the closed home taken before that problem's pose is the same as starting again; each such return is listed. Accepted for throwaway homes only; the second half can't take it over.
9. **What a result says.** "Passed"; "not solved within N units", never "growth cannot solve this". For `gs.`: "learned source, not compared with random units here". For a memory problem: "grown units with memory solve it; nothing here
   shows that growth picked them" and "silent on the lessons taught". Of the whole: "held side by side, not combined". Beside it, each held problem's never-taught answers before and after, as a figure.
   c1d is posed as the growth confirmation's `learned` arm. Its results here are practice: they say nothing about that test and aren't compared with its arms before its verdict.
10. **Open until the growth verdict:** where units come from. `column.v1`, `column.v2` and the feed `join_law_ordinal.v3` are used as (p) 8 and (p) 12 allow for practice. If the verdict changes them, the practice is repeated.
    No fresh seed is claimed or run under (r); a counted run needs its own plan.
11. **End.** Off: no live caller. No precedent for the live brain. Kept to 2027-04-30; by then in a signed run or a signed plan with a start date in it (the second half, due 2027-03-31, may be one, but isn't counted on), or deleted.

## The simplest rival: the rule in each problem's own opening row, no mark
| | The rival | (r) |
|---|---|---|
| A new kind later | no mark | no new mark either: one line in the list, for homes marked from then on |
| **A brain that already lives** | could take it at its next problem. **This is its real strength** | can't: the mark must be first. The second half has to answer this |
| When the rule is fixed | at each opening, so after the earlier problems' spending is known | before every problem. That is what lets (p) and (r) say that no budget was picked by hand |
| An unmarked ledger | `BETA_UNSET` and `SHARED_UNMARKED` no longer stop anything: whoever opens a problem can name a flat rule | both still stop it |
| Who must change | every reader of the mark has to look through all opening rows, and the marks of (n) and (p) stay beside it | the places that ask about one problem ask `rule_for` |

**Choice: (r),** for throwaway homes. Its price is the one named in the second row, and it is paid by the second half. The rival's good idea is taken over: terms belong to the problem, not to the ledger.

## The build (off; on batch 36)
- `growth_loop.py`: the mark with its list, `mixed_terms`, `rule_for`; the key in `four_refits`; (q)'s mark gone. `grower.py`: point 4's check and the home rule. `shared_home.py`: `mark_mixed`, and a pose that holds every solved problem of any kind; `mark_memory` gone.
- Posing c1d and a memory problem stays in the practice's own program: nothing in src names a memory source today, and that stays so.
- Night practice refuses an (r) home.

## The practice (used seeds, throwaway brains, in the cloud)
- **Brains:** 9900 with `gs.t0.p3.0`, c1d, f64, `gs.t1.q3.1`; 9901 with f64, `gs.t0.p3.0`, c1d, `gs.t1.q3.1`. `gs.` under `exam.v2`, `column.v2`, `floor99.v1` and the training core `many_brains.v3`; the engine alone only after the core refuses by name, and then listed.
- **Each problem is taught in a process of its own,** so the brain is saved, closed and opened again between any two. The closed home is copied before each pose (point 8).
- **Done when,** in each brain: at least three of the four pass, f64 among them; at least one plain problem was learned after f64 **and admitted at least one batch of plain units there** (else the guard was never asked, and "grew beside a memory problem" isn't said);
  and no earlier answer changes: for every solved problem, the answer and every drive, bit for bit, on every distinct lesson it was taught, compared after each later problem and after the last restart.
- **Beside it:** the same four problems, each alone on the same two seeds. The table shows for each problem the attempts and units, and whether it passed before it had units of its own.
- **If it misses:** the page says which problem and why. No second order, seed or setting is tried for the same claim; A and B see it first.
- **Cost:** about 3 core-hours, stop at 12 (the coordinator's own limit). Core-seconds seen in scratch: first `gs.` problem 155, `gs.` as the fourth 903, c1d 30 to 41, f64 130 to 200 in a small brain and 318 beside 108 older units. Comparing f64's 960 lessons costs about as much as teaching them.

## Changes from r1
B 1: the list in the mark's row (points 1, 2). B 2: linked units (4). B 3: the judges' own sets (4). B 4: new plain units after f64 (practice). B 5: (q)'s mark goes in this build, terms copied (head, 2). A 1: a reader that isn't here (4). A 2: why `solo_home` may go (3).
A 3: side by side (3, 9). A 4: no precedent, the rival's strength (1, table). A 5: one training core named (practice). A's saving: the copy of the home (8, practice). Growth thread: the line of code and the key (4), what each kind does before it grows (3), c1d's results (9), the end (11).
Not asked for, from the build: posing c1d and memory problems stays out of src.
