# SHARED-ADMIT REACH FILTER: skip a solved actor's staged read only on a proof (DESIGN r0, 2026-12-07)

Owner: G3 (PR 23). Draft only; nothing is built until A+B confirm. First-use item 3 of the shared-admit
row (g10-shared-admit-DESIGN-1207.md sec 7, Q1 answer in sec 9): owed before any large-population run.
Code read at 8aace25d.

## 1. What step 3 costs today, and what it reads

`Brain._g9_shared_admit_judge` re-reads EVERY solved actor on the staged objects: its held items (a plain
actor) or its composite probe, plus its held_out.v1 record, live and staged. Each held read is a full
`_effect` on a reset reservoir fork (2,048 lines at the wide width). With S solved actors of about 8 items
that is about 32 S full reads per admit (16 S each side). It is linear in S, and S grows with every solved
problem. At thousands of solved problems, every admit costs thousands of reservoir runs.

## 2. Why most of those reads cannot change (the proof the filter uses)

Every path from an admitted unit u into actor A's held read goes through u's own spike:

1. `_turn_features`: `phi = segment_psp(units, ranks, tau, t_post_g, afferents)` gives 0.0 for a unit that
   never crosses (`latency` is None). The feed is `sum(w * p for w, p in zip(row, phi))` in population
   order, and u is appended last (append order = id order, `_with_units` guard).
2. Python's `sum` starts from int 0, so a feed row sum is never -0.0 (round-to-nearest gives +0.0 for
   x + (-x)). Then x + (+/-0.0) == x bit for bit. Python 3.12+ sums floats with Neumaier compensation;
   an appended zero term leaves both the running sum and the compensation unchanged. Checked on this
   build (3.14t): 200,000 random rows with an appended +/-0.0 term, including +/-0.0, 1e300 and 1e-300
   entries, 0 bit differences. A silent u adds exact zeros: the feed, the pool features, the label
   drives and the answer are byte-identical. (This is why red 11 holds at 2,048 lines, 8aace25d.)
3. Port rows the admit adds all target u (`attachments` for u, learned rows with target u). They change u's
   afferents only, so they reach A only through u's spike.
4. A composite's read also takes its parts' held answers (`parts=` in `read_held`, `parts_list` in
   held_out.v1, `_g9_composite_probe`). Those are the parts' own held reads on the parts' texts, so u
   reaches the composite if it fires on any part's texts, solved or not.

So: if u provably never crosses on any text any of A's step-3 reads presents, under any afferent state
those reads can produce, A's staged read is byte-identical to its live read. Step 3 cannot change its
answer or its held_out record for A.

## 3. The rule

`reach(A)`: the set of texts A's step-3 reads present to units. It is one function, and step 3's own read
set is derived from it (one source of truth):
- a plain actor: every turn text of `teach_epochs(seed, 1)` (held items and held_out.v1 use this epoch);
- a composite: its own epoch's texts, plus `reach(P)` for every part P (the parts are read on their own
  first teach epoch, and the probe's index is taken modulo its length, so every part episode can appear).

Skip A at step 3 if and only if all of these hold:
- S1. A is solved and A is not the admitting actor (the admitting actor is unsolved by rule anyway).
- S2. Every admitted unit is silent on every text in `reach(A)` under the warm bound
  (`may_fire_on_taught` form, `afferent_bound` of the admit's attachments). The texts are `reach(A)`,
  not A's taught texts alone.
- S3. The staged population differs from the live one only by the appended entries
  (`population_prefix_holds`, already run), and A's own reader, segment and port view are restaged
  unchanged (`admitted_onto` for a non-owner).
- S4. No code path outside sec 2's list touches A's read. This is pinned by a red (R-C below), not
  assumed.

Any actor that fails one condition is read in full, as today. If the filter cannot decide (an exception,
an unknown actor kind), the actor is read: fail closed.

What changes for today's step 2: nothing. Step 2 already refuses any unit loud on a solved actor's TAUGHT
texts. For a plain solved actor, S2 is therefore implied by step 2. It is new only for a composite (part
texts) and for any actor whose `reach` is wider than its taught texts. The consequence is that, once the
filter is on, step 3 reads only the actors where step 2's proof does not reach (composites with an
unsolved or unjudged part, and any kind the filter does not know).

## 4. Findings while writing this (for A+B)

- F1. `afferent_bound`'s docstring says the 1.0 spacing of arrivals is ONE actor's clock and asks for a
  restated red "when shared admit is lifted". Shared admit is lifted now (d9ed86ea). For held reads the
  premise still holds: `read_held` resets the port context, and one held read is one actor's episode. For
  carried (live) reads on a shared population it is not proven. The filter only needs held reads, but the
  restatement red is owed by the shared-admit row itself. Recommended: a red that two actors' events on
  one shared row cannot arrive closer than 1.0 within a HELD read (reset context), and an open line for
  carried reads.
- F2. A composite's held read depends on unsolved parts' reads. Step 2 judges a composite on its own cue
  texts only, so a unit loud on an unsolved part's text passes step 2 and is caught only by step 3's probe.
  The filter must never skip such a composite (red R-A2 below).
- F3. Rows that learn after the admit are not bounded (`afferent_bound` docstring). This is not a filter
  question: step 3 judges the admit moment only. Later drift is the retention reads' job.

## 5. Reds (written first, when the build is confirmed)

- R-A (A: a planted reachable actor is never skipped).
  - R-A1. A unit that crosses cold on a solved plain actor's text: the filter returns that actor as READ
    (called directly, so step 2 does not refuse first).
  - R-A2. A composite Q whose part P is unsolved; the unit is silent on Q's cue texts and loud on P's
    text: Q is READ.
  - R-A3. Silent cold, loud only under the warm bound: READ.
  - R-A4. An unknown actor kind (a planted factory key the filter does not list): READ.
- R-B (B: a skipped actor keeps a byte-identical staged read). Audit mode: for every actor the filter
  skips, step 3's full read still runs, and the held items, the composite probe answers and the
  held_out.v1 record must be byte-identical live vs staged. Run at 256 and 2,048 lines, over the existing
  shared-admit fixtures and a seeded sweep of 64 random quiet units (weights drawn below and just under
  threshold, plus an exact-threshold edge).
- R-C (coverage, pins S4). During step 3's reads, record every text `ip.ranks` is called on and every unit
  id whose latency is computed. The text set must be a subset of `reach(A)`. The planted channel of red 4
  (`_g9_held`) must make the audit FAIL: a skipped actor whose planted read moves is reported, never passed.
- R-D (fail closed). An exception inside the filter: every solved actor is read.
- R-E (identity). With the filter on, a shared admit's row, population and every carrier are
  byte-identical to the filter-off build (the `trial.judged` field lists only actors actually read, so
  that field differs by design. A new `trial.skipped` list names the rest, and its field set is a one-way
  door like `population_admit`).

## 6. Live canary (unknown channels)

Every K-th admit (proposed K = 16, pre-data) runs the full step 3 on the actors the filter skipped. A
mismatch refuses that admit ("reach filter unsound: <actor>"), turns the filter off for the session, and
counts `admit_shared_reach_unsound_session_only`. This costs about 1/K of today's step 3.

## 7. Scale (millions of units, thousands of solved problems)

S2 itself is linear in S x |reach| x window per admitted unit. That is still far cheaper than a reservoir
read, but it grows. The sound shortcut is an envelope:
- For a text set T, E+[i][t] = max over T of psp(t - rank_i), and E-[i][t] = min over T. A unit's drive at
  t is at most sum_i (w_i > 0 ? w_i E+ : w_i E-) [i][t]. If that plus the bound stays under threshold at
  every t, the unit is silent on every text in T.
- Keep one envelope per solved actor (over `reach(A)`), and a tree of merged envelopes over groups of
  actors (the root covers every solved actor). A unit silent at a node skips the whole subtree in one
  check of 52 x window terms. The common case (a quiet unit) costs O(log S); a unit near threshold descends
  to the actors it may reach, and those are judged by the exact S2, then read.
- Envelopes are derived data: rebuilt from the solve rows and the problems' texts at boot, never
  journaled. A red checks that an envelope-silent unit is exact-S2 silent on every leaf (soundness of the
  bound).

## 8. Open for A+B

- Q1. Accept the proof in sec 2 (exact zeros from a silent unit) as the skip basis, with R-B and R-C as its
  pins?
- Q2. `trial.skipped` as a new row field (one-way door), or keep the row byte-identical and put skips in
  session counters only? Recommended: the row field. A later audit should see what was not read.
- Q3. Canary K = 16 (pre-data), or another value?
- Q4. F1: does the restated `afferent_bound` red belong to this row or to the shared-admit row's owed list?
  Recommended: the shared-admit row's owed list (it is about the bound, not the filter).
- Q5. Envelope tree (sec 7) now, or only the exact filter now and the tree before the first run past
  10^3 solved actors? Recommended: exact filter first, tree as its own small row.
