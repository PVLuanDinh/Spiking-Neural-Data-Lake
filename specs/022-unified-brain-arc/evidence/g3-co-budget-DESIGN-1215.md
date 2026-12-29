# G3 co-budget: several composites on one ledger, without beta (design r0, 2026-12-15; r1 sec 6: (a) WITHDRAWN, nothing built)

Owner: G3 (PR 102). Asked by the coordinator (21:24Z): design only, lenses A and B, BETA stays None. For the held-out
exam's multi-task sittings (g10-heldout-exam-DESIGN-1215.md sec 5: "at the end of a multi-task sitting (X2 onward),
every earlier exam task is re-read on its held-out set"; B-H3: "one composite per ledger" blocks it) and for exam X2 /
ladder level 9 (PR 106). PRE-DATA: nothing is built, no seed is read. Constraint in force (Luan, 21:58Z): "Do not
train the brain for the benchmark but rather refine a solution using the engine to help it solve problems
dynamically". So the rule must be an engine budget rule any composite can use, not an exam switch.

**For the owner:** today one brain can be set exactly one combined problem before its first real solve. An exam
that sets several combined problems in one sitting, and then checks the earlier ones are not forgotten, needs the
ledger to budget several. This note proposes how, without inventing the growth factor (beta) that is still unset.

## 1. The gap (code at PR 102 e671757f4)

- `Ledger.open_composite` (growth_loop.py:425-490) refuses (i) any composite after a positive-spend solve
  ("a composite opens only before any positive-spend solve") and (ii) a second composite ("one composite per ledger
  until amendment (h) sets beta"). Both exist because after a solve the only budget rule is beta x baseline, and beta
  is None ((h) point 9: no hand or scoped value).
- `open_composite` also refuses a member already open, so two composites cannot share a part. The exam's tasks all
  share their parts: `COMPOSE_PARTS` pins every compose Q to (ii.xor, ii.twin) (growth_loop.py:443-447).
- A flat_first ledger (amendment (n)) refuses every composite (`FLAT_FIRST`, :437).
- `baseline()` enters a composite once, as its members' summed spend, only when all members are SOLVED (r1 sec 5.7);
  a compose Q's own spend never enters (G2 2.19.7 item 2).

## 2. Options

- **(a) One declared sitting at `first`.** `open_composite` takes several composites in ONE call, before any
  positive-spend solve: shared parts open once, each Q opens once, every member at `first`, one `sitting` row naming
  the composites and their members. Nothing opens later on the same ledger except through beta (unchanged). The
  rule is "everything a task set needs is budgeted at the single open instant", which is the composite r1 rule
  widened from one Q to several Qs over the same parts. Baseline: the sitting enters ONCE, as its summed positive
  spend, when every member is SOLVED (same as one composite). Cost: the whole sitting must be known up front (an
  exam is; a brain meeting problems over time is not).
- **(b) Reuse-only Q after a solve.** A later composite whose parts are all already SOLVED opens with its parts'
  records unchanged and its Q at budget 0 (select only, no growth); if Q cannot solve without growth it stays OPEN
  and is reported "needs growth (beta unset)". Matches rung C's "select first, grow only if needed", but a compose Q
  binds one born unit (`Q_UNITS`, g5_part_d2), so budget 0 refuses today's Q at bind: (b) needs Q's born unit to be
  carried from an earlier Q (X2's composite-as-part, refused by `COMPOSE_AS_PART`), or a Q that births nothing. Not
  buildable alone today.
- **(c) Flat-first exam ledger.** Extend amendment (n)'s marker to exam homes: every problem at `first`, no baseline
  read or written. Simplest, but it drops the budget signal entirely for exam ledgers, so an exam result could not
  report "grew only if needed" against a budget, and (n) was scoped to generated (l) families by the reviewers'
  ruling. Not recommended.

**Recommended: (a)** now, (b) recorded as the X2 follow-on once composite-as-part is designed.

## 3. Rule (a), proposed

1. `Ledger.open_sitting(sitting_id, composites)`, `composites` = ordered ((q_id, ((part_id, n), ...), n_q), ...).
   One call writes, in order: one `sitting` row (kind "sitting", id, ordered Q ids, the union of parts in first-seen
   order), then one `open` row per distinct part, then one `open` row per Q; every open row at `first`, carrying
   `sitting = sitting_id` (parts) or `sitting` + `composite = q_id` (Qs).
2. Refused, writing nothing: after any positive-spend solve; on a flat_first ledger; any member already open; a
   repeated Q; fewer than one Q or fewer than two parts per Q; a Q whose parts differ from its registered `parts`
   (COMPOSE_PARTS, per Q); a Q used as a part (COMPOSE_AS_PART); a member not registered; `first` < any n_codes; a
   `composite` or `sitting` row already on the ledger (one task set per ledger until (h)).
3. `open_composite(q, members)` stays, and is a one-Q sitting (same rows plus the `composite` row, unchanged).
4. Baseline: a sitting enters once, as the summed positive spend of its non-compose members, when every member is
   SOLVED; never member by member. Readiness: as r1 sec 5.2 (a positive-spend solve with the sitting not whole
   means no baseline: refused by BETA_UNSET's name, never `first`).
5. Torn check: `sitting` rows and open rows cross-checked like `composite_groups` (SITTING_TORN, fail closed).
6. Allow-list: `open_sitting` joins `open_composite` in test_c9's static red, same callers.
7. No beta, no scoped value, nothing counted by this rule's existence; a sitting's tasks are each still judged by
   their own reads (exam sec 6), and the end-of-sitting re-read (exam sec 5) is the exam's, not the ledger's.

## 4. Reds (intents to commit before any build)

- S1 one call opens 2 parts + 3 Qs at `first`, sitting row first, parts once, Qs carry `composite`.
- S2 refusals of 3.2, each writing nothing (lake byte-equal), incl. after a positive-spend solve and on flat_first.
- S3 baseline: one Q solved adds nothing; all solved adds one entry = summed non-compose spend; a plain problem keeps
  its own entry.
- S4 after a part solves with spend, every other sitting member still runs under its `first` (rows, not re-derived);
  a plain problem opened after still raises BETA_UNSET.
- S5 restart folds the same budgets and baseline; torn sitting row -> SITTING_TORN.
- S6 open_composite unchanged (the composite budget reds C1-C10 pass as they are).
- S7 static: open_sitting callers within the c9 allow-list.

## 5. Questions for the lenses

- Q1 (a) vs (b) vs (c); is (a) a beta stand-in in disguise (it is "open early", which (h) point 9 called not a rule
  when done per problem)? My answer: no, because the open instant is a declared single event with one row, like
  r1's composite, and nothing opens after it without beta; but this is the main question.
- Q2 Shared parts: open once (recommended) vs per-Q copies (would double-count part spend and break `COMPOSE_PARTS`).
- Q3 Baseline entry: one per sitting (recommended) vs one per Q (a Q's own spend is excluded anyway, so per-Q entries
  would repeat the shared parts' spend).
- Q4 Does the "constraint in force" sentence argue against (a)? It budgets a declared task set up front, which is an
  exam's shape; the engine's live path keeps one problem at a time.

## 6. r1: lens rulings (2026-12-15 ~23:35Z). Option (a) WITHDRAWN; nothing is built

Lens A (claim integrity): DO NOT BUILD (a). Lens B (code as built): BUILDABLE WITH CHANGES. Joint outcome, under the
2026-12-11 rule (A's integrity finding governs whether to build; B's findings govern how, if ever revived):

- **(a) is withdrawn.** Several separately scored Qs opened at `first` on one ledger is pre-opening under (h) point 9,
  whatever row declares it (A1). r1's single composite was allowed because Q and its parts are ONE task; several Qs
  with different rules are separate tasks (exam sec 6), so Q2..QN are "second growing problems" at `first`.
- **No consumer (A2):** X1 runs one task per throwaway home (B-H3); X2 needs composite-as-part (COMPOSE_AS_PART kept by
  (a)); exam A3 pins one opaque id `hx.draw`, which (a)'s "repeated Q" refusal would block.
- **P4b (A3):** the sec 5 end-of-sitting re-read is cold, label-free and writes no ledger row; it needs no co-budget.
  Cross-task forgetting under sequential teaching is exactly the sequential budget beta answers. A task found
  forgotten is reported P4b red and never re-taught in the sitting (a repair is budgeted growth, needs beta).
- **Claim (A4):** under (a) every budget is the flat `first`, the same signal as (c); the r0 case against (c) applies
  to (a). Any report under a flat budget says "units grown is a count under a flat cap, not a 'grow only if needed'
  read against a budget".
- **Luan's constraint (A5):** (a) needs the task set known up front, an exam-shaped switch in the engine budget; the
  constraint argues against it. (b) fits "select first, grow only if needed".
- **Shape to aim for: (b)** reuse-only Q over solved parts, recorded as the X2 follow-on. Its blocker is restated (B6):
  not the bind (nothing at bind reads a budget; `_bind_q` writes an unchecked spend row of Q_UNITS = 1, and Q never
  grows: COMPOSE_NO_ATTEMPT growth_loop.py:606-607/1445-1446), but the open: `open_composite` refuses a second composite
  (467-468), a member already open (473-475) and budget < n_codes (D5, 476-480, budget_for 554-557); a budget-0 Q would
  also carry that spend row of 1 > budget. (b) waits on the X2 composite-as-part design.
- **Until (h) or (b): the multi-task sitting waits.** One composite per ledger stays.

Corrected citations (B1, at bce0edfe3): open_composite 436-491; FLAT_FIRST 443-444; COMPOSE_AS_PART 457-461;
COMPOSE_PARTS 462-466 (the pin to (ii.xor, ii.twin) is `CQ_PARTS`, taught_problems.py:181 on the G5 branch); one per
ledger 467-468; positive-spend 469-472; already open 473-475; baseline 362-385; composite_groups 407-427;
composite_bind_check 1834-1849; readiness 2668-2694. Scope note (B): g5_part_d2, compose_bind_check and the registered
compose problems are on the G5 line (claude/g5-exam-b3a-1215), not in PR 102's tree.

Kept for any revival of a multi-Q rule (B2-B5, B7; A6 and A's missing reds): one `composite` row per Q plus a
rewritten `composite_groups` (a part with `sitting` satisfies every composite row of its sitting; else
COMPOSITE_TORN / SITTING_TORN; r0 rule 3.1 alone is COMPOSITE_TORN on first read, probe-confirmed); baseline excludes
every sitting member from plain entries and adds one entry per sitting (r0 would count one solved part alone: baseline
45 in B's probe); a one-Q sitting is a different row shape from open_composite, which stays byte-unchanged; reds S8
bind tie per Q, S9 no per-part entry, S10 both torn shapes, S11 compose_preflight unchanged, S12 sitting and composite
rows exclusive, S13 restart at every crash point; readiness names BETA once a member solved (as c11); a declared Q
never posed voids the sitting; (h) point 10 extended to `sitting` rows; a sitting with any P4b red never enters
baseline(); A3 no examinee-side key varies with the rule.
