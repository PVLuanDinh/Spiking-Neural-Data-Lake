# The posed path's problem list gains c1d (2026-12-05)

Status: UNCERTIFIED, draft PR 23. Asked by reviewers A and B on engine grounds (out of the join pilot debate);
the holder of `growth/growth_loop.py` on the landing branch has no objection and asked for four things, all
done below. Pins on that file (G2, G5 D1) are re-taken by their holders.

## What changed

`CanonicalGrowthAdapter.__init__` accepted only the registered ii.xor and ii.twin objects. ii.twin is separable
and never licenses growth; ii.xor's witness cannot be written as first-crossing units (C16: REFUSED). So the
posed path had no problem that growth can solve. The check now reads one module-level tuple,
`growth_loop.CANONICAL_PROBLEMS = ("ii.xor", "ii.twin", "c1d")`, by object identity against `tp.PROBLEMS`.
c1d enters on its C16 pass (g3-c16-port-control-1205.md). The refusal message names the three.

## What did not change

A closed identity list of named registered problems: a copy, a freshly built `Problem("c1d", ...)` and every
other registered problem are refused (reds, including i.S1C0, i.S1C1, U, U_S, ac1d, i.S0C1). The seed block,
one-epoch complete-item-set, width, response order, canonical learner and stack checks are untouched. No
problem-specific branch was added to the diagnosis or the loop. ii.xor and ii.twin construct byte-identically
(digests of their texts and labels taken on 8afd76df, pinned). No budget value, seed or frozen number moved.
This commit names no problem for any campaign: PR 29 and the join contrast each name theirs by their own line.

## i.S0C1 is NOT accepted, and why

The ask named both C16 passes. i.S0C1 passed C16 through the arm's probe-only reader, where its 8 taught
episodes (3 turns each) read as 4 probe texts, each twice. The adapter's complete-item-set check requires
distinct texts equal in number to the problem's taught codes (8). Accepting i.S0C1 would mean changing that
check, which the ask says must stay. It is left out and pinned refused; a ruling is needed if it is wanted.

## Reviewer C's two questions

1. **A combo-kind problem through the single construction epoch.** `teach_epochs(seed, 1)` gives c1d's
   teach split: 8 of the 16 distractor combos x 4 (p, q) = 32 one-turn episodes, 32 distinct texts, equal to
   `n_teach_codes(seed)`. No validation, future or future_d item reaches the adapter's texts (red).
2. **Direct certificate call vs the adapter at zero units.** Equal: on dev seed 9000 (already exposed)
   `capacity_certificate.diagnose(bare canonical learner, the adapter's texts and labels, units=())` returns
   the same kind and the same log as the adapter's `diagnose()`, apart from the adapter's added `licence`
   label ("frozen-only licence"). The learner is byte-identical after the reading (red).

## First diagnosis recorded (dev seed 9000, stack on, zero units)

ii.xor CAPACITY; ii.twin SEPARABLE; c1d CAPACITY. One seed, a fixture reading, no claim.

**Re-label, dated 2026-12-06 (A+B ruling):** certificate on the chat learner (not the taught learner); gate 10. These three kinds were read on the canonical (chat)
learner, by the adapter and by a direct call. The posed path teaches the actor's own Part D learner instead
(see gate10-certificate-chat-learner-FINDING-1206.md). The first label was "First diagnosis recorded"; the numbers stand as read.

## Limit

Acceptance is not solvability. C16 passed with the stack OFF. Whether the stacked canonical learner solves
c1d on the posed path with grown units is unmeasured; a positive control with the canonical stack is owed
before G9 or the join contrast leans on it.

## Checks run in the cloud

tests/test_canonical_adapter_problems.py (15), test_taught_problems_home.py, test_growth_loop.py adapter
tests, test_g9_growth_adapter.py, test_canonical_adapter_ready.py; ruff. Not run: the full battery.

## Reviewers' read (2026-12-05 11:04Z)

6213f824 CONFIRMED by A (read the diffs and this record) and B (from the summary; did not read the diff).
i.S0C1 stays refused; if it is wanted on the posed path later it gets its own reviewed commit with a stated
rule for repeated texts. Added lines:
- **Two readers, one difference (B).** G3's arm reader accepts a taught set with repeated texts (i.S0C1's 8
  episodes read as 4 texts twice); the adapter does not (distinct texts equal to the taught codes).
- **One growable problem.** The Brain's posed path now has exactly one problem growth can solve (c1d). A
  two-problem growth sequence on a Brain home is not possible yet. The stack-on positive control is still owed.

**Re-label, dated 2026-12-21 (G10 red-7, lens B):** "growth can solve" and "growable" (lines 9-13, 67-68) mean
admitted on c1d's C16 pass, read on the 52-wide arm reader with the stack OFF. They are not a posed-reader
need. No posed certificate (`diagnose_posed`, branch K) on c1d is recorded; on the pa1_band_v1 fixture red-7
(G10's RESULT-1221, relayed; record owed on this branch) finds a strict c1d separator inside one teaching pass's reachable box (float LP; existence, margin not compared
with D1). Whether c1d needs growth on the posed path is UNMEASURED. "ii.twin never licenses growth" holds there
too (runs 50182-50189, posed-reader-rule-run-50182/READING.md: branch K SEPARABLE_IN_CONE 14/16,
UNRESOLVED 2/16; no CAPACITY read; constructed units, unclipped reader).

## Design note 2026-12-05 (asked by reviewers C and D, for A and B to read; NO code): can the adapter diagnose with history?

**Why i.S0C1 is refused today (from the code).** `CanonicalGrowthAdapter.__init__` builds its items with
`Reader(learner, history=False)`: an item's text is the LAST turn only, and the items must be distinct and
as many as `n_teach_codes`. i.S0C1's eight three-turn episodes collapse to four probe texts, so the
construction refuses. The adapter then calls `capacity_certificate.diagnose(..., history_texts=None)`.

**The certificate already has a history form.** `diagnose(history_texts=)` exists (2.4): when the probe-only
keys contradict (same key, different labels) it re-reads the keys on the history texts; no contradiction
there gives STATE or STATE+CAPACITY, both growth kinds. `Reader(history=True)` builds that text (the last
`HISTORY_WINDOW` = 3 turns joined), and G2's "history" reader arm uses it. Nothing new is needed in the
certificate.

**So: yes for the diagnosis KIND, with one honest limit on what it means.**
- Unchanged meaning: for every one-turn problem the history text IS the probe text, the probe keys do not
  contradict, and the history branch is never entered. Red to build: the diagnosis rows of ii.xor, ii.twin
  and c1d are byte-identical with and without the history texts passed.
- For i.S0C1 the adapter would read STATE (or STATE+CAPACITY) where it would otherwise read DATA and end
  CONTRADICTORY. That is the certificate's registered reading of such a problem, not a new one.
- **The limit.** The history key is the 52-wide code of the JOINED text. No reader on the posed path reads
  that code: the Brain's chat learner reads the probe text, and the posed actor answers from the pool's
  features after the episode's turns (the pool carries across turns inside an episode and is reset at its
  start). So on the posed path STATE would mean "the joined-text code separates the items", a PROXY for
  "the pool's state after the turns separates them". The certificate's witness would be about a code the
  actor does not read. That gap exists already for one-turn problems in a weaker form (52-wide probe code
  vs 256 pool features); history widens it.

**What else has to change (the cost).**
1. Adapter construction: items are episodes, identified by the history text (eight distinct for i.S0C1);
   `n_teach_codes` is already 8 for i.S0C1, so that equality holds as written. Small (about 30 lines
   and reds).
2. The unit source (`grown_source`) trace-trains candidates on the PROBE ranks against the residual. With
   state-dependent labels the same ranks carry opposite targets, so the candidates train toward nothing.
   A source that can help a STATE problem needs the per-turn inputs or the pool state. This is the real
   cost and it is a design of its own (it meets amendment (d)'s feed law and the held-back join).
3. The grown-segment separability reader verifies a separator through `route_text` on a detached copy; with
   history it would verify on the joined text, the same proxy as above.
4. Allow-list: i.S0C1 enters `CANONICAL_PROBLEMS` only by reviewers' decision, with a positive control in
   the history form (C16's port control was one-turn).

**Recommendation.** Build item 1 and pass the history texts, so the three-turn i.* family can be SCREENED and
posed; label every such diagnosis row (a licence label beside GROWN/FROZEN_ONLY, e.g. HISTORY_PROXY) and let
no disposition, arm number or G9 seed go through it. Before any contrast is READ on the three-turn family,
decide between (a) keeping the proxy and adding a control that the actor's own pool features after the
turns separate the items, or (b) moving the posed-path certificate onto the code the actor reads (the pool
features), which changes the certificate's code space and needs its own dated amendment. I recommend (a)
first: it is one extra read, and it tells whether (b) is needed. Item 2 (a source that can serve a STATE
problem) is owed before a grown arm on i.S0C1 can mean anything.

Checked on seed 9100 (construction only, no learner): i.S0C1's teach epoch has 8 episodes of 3 turns, 4
distinct probe texts, 8 distinct history texts, `n_teach_codes` 8.
