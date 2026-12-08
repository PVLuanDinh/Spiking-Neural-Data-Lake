# G3 filtered births: random births through a staged pair filter (DESIGN r0, 2026-12-08)

Status: r0 for confirmation by A and B. Nothing built. Follows the context-witness row, STOPPED AT DEV GATE
(663e0c07e). Basis: A 19:05Z (concedes to B, with conditions 1-4) and B 19:05Z (shape).

## The one change

At a draw, grow k random-feedback births instead of one candidate, stage each, read the feature-level pair
measure on that candidate ALONE, and admit the first in j order that passes both clauses. None passes: grow
nothing, log it, no redraw.

- Births: k = 4, labelled CHOSEN (matches the most draws any cold SHAM run used, 50191: 4), not derived.
  `birth_key(key, j)` for j = 0..k-1 and the SHAM target through the one source `gl.trace_train`. The pure pieces
  of b7b9f19dc (`birth_key`, `survive_pick`, `best_rejected`; reverted in 123d58e74) are restored by citation,
  not rewritten; `survival_licence` stays out (no nights in the teach phase, A).
- Staging: each candidate is added to a copy of the actor (feed column appended), keys read with
  `posed_keys(held_check=False)`, pair |dphi| computed exactly as `g3-learnability-pairfeature-1208.py`. Nothing on
  the live actor changes until the pick.
- Clause 1: the stuck pair (lowest cold lead among P's conflicting pairs) reaches |dphi| >= 0.35 with the
  candidate. Same chosen floor as the context-witness row; disclosed that cold SHAM 50193 sits at 0.3508.
- Clause 2: no other conflicting pair in P falls below its no-candidate |dphi|. This also stops a second unit on
  an already-separated pair (A's over-growth flaw).
- Log per candidate (A, condition 2): texts it fires on, whether held silence refused it, clause 1 and 2 values,
  admitted or not. Breadth against held silence is the scale signal.

## Arms and endpoint

- FILTERED (this row), TEXT (today's draw), SHAM (same k births, no filter, random pick by `survive_pick`).
- Endpoint SOLVED-LEARNED under cold teach, cap 400, no nights in the teach phase (installs off).
- Adoption reads FILTERED vs TEXT. FILTERED >= SHAM shows whether the filter adds anything. Both are sized in
  the simulation before any seed claim; if FILTERED vs SHAM is unsizable, that is said and the row stands on the
  TEXT comparison alone.

## Order

1. Build dormant: a FILTERED arm in the counted driver, not in ARMS; TEXT and SHAM rows byte-identical.
2. Dev gate on exposed cold seeds (50191, 50193, 50196): the per-candidate filter gives the same sort as the
   after-all-draws measure (learners pass, 50191 refused), and it refuses the planted spill unit.
3. Time the staged pair measure per candidate (scale line).
4. Power simulation; power < 0.8 closes UNSIZED.
5. Counted run.

## Reds

- R1 planted spill: 50191 cold SHAM unit 53 alone (isolated 2026-12-08 by per-unit ablation: zeroing it returns
  every pair to its no-unit value; units 51, 52, 54 move nothing). It lifts pairs 0,5 to 0.726 and 2,3 to 0.815
  but collapses 1,4 (1.043 to 0.007) and 6,7 (1.058 to 0.209). The filter must REFUSE it on clause 2.
- R2 a candidate that fires on nothing (50191 units 51, 52, 54) fails clause 1 and is refused.
- R3 all k fail: nothing grows, one log line, no redraw, the next checkpoint proceeds.
- R4 marker absent: TEXT and SHAM draws byte-for-byte as today (GROWTH replay reproduces its digests).
- R5 the staged read leaves the live actor's digest unchanged.

## Trigger for the episode-level row (pre-data)

If on the dev seeds the filter refuses all k at more than half the draws (the draw cap is often exhausted), the
next row is the episode-level target A proposed. Floor CHOSEN, not derived.

## Disclosed

- Gate sample is thin: cold TEXT 0/3, SHAM 2/3, BARE 0/3; the clause sort is 3 of 3 measured after all draws.
- The context-witness CONTEXT arm (addccb547) is not reused by this row and retires under P3 when this row's
  build lands.
- One exposed dev set; no claim at scale until the counted run.
