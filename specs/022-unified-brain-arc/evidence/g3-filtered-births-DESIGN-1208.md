# G3 filtered births: random births through a staged pair filter (DESIGN r1, 2026-12-08)

Status: r1. B CONFIRMED FOR BUILD 19:11Z with points (1) and (2) folded; A CONFIRMED WITH CHANGES 19:11Z,
(1)-(6) folded. Both to confirm r1 before the build. Nothing built. Follows the context-witness row, STOPPED AT DEV GATE
(663e0c07e). Basis: A 19:05Z (concedes to B, with conditions 1-4) and B 19:05Z (shape).

## The one change

At a draw, grow k random-feedback births instead of one candidate, stage each, read the feature-level pair
measure on that candidate ALONE, and admit the first in j order that passes both clauses. If the door refuses it, offer the next passing
candidate in j order (no new births). None left: grow nothing, log it, no redraw (A, 1). Held silence is also
read on all k staged births, report-only.

- Births: k = 4, labelled CHOSEN (matches the most draws any cold SHAM run used, 50191: 4), not derived.
  `birth_key(key, j)` for j = 0..k-1 and the SHAM target through the one source `gl.trace_train`. The pure pieces
  of b7b9f19dc (`birth_key`, `survive_pick`, `best_rejected`; reverted in 123d58e74) are restored by citation,
  not rewritten; `survival_licence` stays out (no nights in the teach phase, A).
- Staging: each candidate is added to a copy of the actor (feed column appended), keys read with
  `posed_keys(held_check=False)`, pair |dphi| computed exactly as `g3-learnability-pairfeature-1208.py`. Nothing on
  the live actor changes until the pick.
- Stuck pair, defined pre-data: the conflicting pair of P with the lowest cold lead read at the draw's
  checkpoint, ties to the lowest pair index (A, 4). Clause 1 targets that one pair; a later checkpoint handles
  another. Chosen over B's smallest-no-unit-|dphi| rule for a measured reason: on cold 50193 the smallest
  no-unit pair is 1,5 (0.0211), but the pair the reader is stuck on is 0,7 (0.0596; round 3). The lead rule
  targets the pair that blocks learning. Operationally (B, 19:12Z): the stuck pair is the conflicting pair
  containing the lowest-lead item; if that item has no partner, take the next-lowest item that has one; if none
  has a partner, clause 1 is trivial. The lead is read before the draw, on that checkpoint's cold reader. Clause 1: it reaches |dphi| >= 0.35 with the candidate. Same
  chosen floor as the context-witness row; disclosed that cold SHAM 50193 sits at 0.3508. If no pair is below
  0.35, clause 1 holds trivially and only clause 2 filters; that is logged per draw.
- Clause 2: no other conflicting pair in P falls below its no-candidate |dphi|, compared exactly, no
  tolerance (A, 5). This also stops a second unit on
  an already-separated pair (A's over-growth flaw).
- Log per candidate (A, condition 2): texts it fires on, whether held silence refused it, clause 1 and 2 values,
  admitted or not. Breadth against held silence is the scale signal.

## Arms and endpoint

- FILTERED (this row), TEXT (today's draw), POOL (B, point 1: the same k = 4 `birth_key` streams, no filter,
  random pick from the key's own stream by `survive_pick`). POOL is the filter control. Labelled apart (A, 6):
  POOL = k births + random pick; SHAM = the counted single birth, kept report-only.
- Endpoint SOLVED-LEARNED under cold teach, cap 400, no nights in the teach phase (installs off).
- Adoption reads FILTERED vs TEXT. FILTERED >= POOL shows whether the filter adds anything. Both are sized in
  the simulation before any seed claim; if FILTERED vs POOL is unsizable, that is said and the row stands on the
  TEXT comparison alone.

## Order

1. Build dormant: FILTERED and POOL arms in the counted driver, not in ARMS; TEXT and SHAM rows byte-identical.
2. Dev gate on exposed cold seeds (50191, 50193, 50196) (A, 3): the sort is checked only on planted units
   (R1, R2, R7). On fresh births it reports per-candidate logs, the share of draws growing nothing (the episode
   trigger) and SOLVED-LEARNED, report-only.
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
- R6 (B) FILTERED and POOL produce byte-identical births on one seed; they differ only in the pick.
- R7 (A, positive) cold SHAM 50193's and 50196's admitted broad units pass both clauses when planted (50193's
  stuck pair at 0.3508, just over the floor, disclosed).

## Trigger for the episode-level row (pre-data)

If on the dev seeds the filter refuses all k at more than half the draws (the draw cap is often exhausted), the
next row is the episode-level target A proposed. Floor CHOSEN, not derived.

## Disclosed

- Gate sample is thin: cold TEXT 0/3, SHAM 2/3, BARE 0/3; the clause sort is 3 of 3 measured after all draws.
- The context-witness CONTEXT arm (addccb547) is not reused by this row and retires under P3 when this row's
  build lands.
- One exposed dev set; no claim at scale until the counted run.

## Amendment r2, 2026-12-08 19:41Z (pre-data; A and B CONFIRMED 19:41Z): cut B, rule B, n = 24

Dated, before any counted seed. Reason: the dev gate (look doc, "Filtered births dev gate") showed the gain
comes from the k = 4 births, not the filter: FILTERED 3/3 and POOL 3/3 solved against cold TEXT 0/3, with 0
discordant FILTERED-POOL pairs. FILTERED vs POOL is unsizable from dev (n = 3, 0 discordant): a scale
statement, not a null.

- **Primary (adoption):** POOL vs TEXT on SOLVED-LEARNED under cold teach, cap 400, no nights in teach. If POOL
  wins, the record reads "random-feedback births beat today's per-text witness target".
- **FILTERED is no longer an arm.** The filter's clause 1, clause 2 and spill are logged report-only beside each
  POOL admit (the staged read already runs per birth). Single-draw SHAM stays report-only beside POOL (cold
  2/3); if it equals POOL, the simpler single draw is adopted by a later amendment.
- **Harm endpoint (A), report-only, not sized:** per seed, whether any POOL admit drops a pair below its no-unit
  |dphi|. **Filter comeback rule (A, chosen):** if that happens on >= 3 of 24 seeds, the adopted form carries the
  filter (the dormant code, about 0.07 s per candidate). It is a pre-stated safety trigger, not a measured gain;
  if carried, it keeps that label until a later row measures it (B).
- **Decision rule (B), one look:** exact one-sided binomial (McNemar) on discordant pairs, POOL wins iff
  P(X >= fav | d, 1/2) <= 0.025. This leaves INTENTS-1207's ">= 6 of 8" bar, because that bar's "none against"
  form loses most of its power at any nonzero TEXT rate (g3-filtered-births-power-sim-1208.py, promoted 2026-12-10 to snn_data_lake.instruments.g3_births_power_sim rule BAR6, original pinned at bb36e2be0: 0.53 at
  p_text 0.05, p_arm 0.45, n = 20).
- **n = 24 fresh seeds per arm, which is both the size and the cap (B)**, sized at p_text = 0.05 (cold TEXT 0/11 bounds its rate only below about 0.24)
  and p_arm = 0.45: power 0.87. Fallback, decided and written before any claim, only if 24 fresh seeds can't be
  had: rule A (p <= 0.05 plus >= 6 favouring) at n = 20, power 0.83 at the same anchor.
- **Power table** (g3-pool-births-power-sim-rules-1208.py, promoted 2026-12-10 to snn_data_lake.instruments.g3_births_power_sim, original pinned at bb36e2be0; 20k runs, INDEPENDENT SEEDS, OPTIMISTIC):

| n | rule B, p_text .05 (p_arm .45 / .6) | rule B, p_text .125 | rule A, p_text .05 |
|---|---|---|---|
| 20 | 0.76 / 0.96 | 0.47 / 0.82 | 0.83 / 0.98 |
| 24 | 0.87 / 0.99 | 0.58 / 0.91 | 0.92 / 1.00 |

  **Stated risk (B):** at p_text 0.125, n = 24, rule B's power is 0.58 (p_arm 0.45) / 0.91 (p_arm 0.6),
  independent seeds, optimistic.
  Null false-win at n = 20 (p = 0.1 / 0.3 / 0.5): rule B 0.2% / 0.9% / 1.1%; rule A 0.2% / 1.8% / 2.1%.
- **Held silence:** the scoped door read is the guard; the unscoped bound must not gate (it refused every birth,
  silent ones included; 184f75957). **Owed before any live use, not before this run:** the breadth-vs-held-
  silence scale signal is unmeasured; it needs a report-only fixture where several solved actors' held texts
  overlap P's.
- The episode-level row stays parked (its trigger did not fire: 1 of 4 FILTERED draws grew nothing).
- Seeds: 24 fresh, claimed through the coordinator. First live use is Luan's.

## Amendment r3 -- FILTERED guard row (PRE-DATA, 2026-12-09; not yet signed, no seed claimed)

Why: both reviewers signed the POOL-row read (look doc, "Signatures"). B would adopt the filtered form without
a new row; A wants one; the coordinator took the stricter form. This row checks that adding the pair filter
does not cost the solve rate the POOL row showed.

Adopted form under test (B's wording): draw random-feedback births one at a time, up to k = 4, and admit the
first that passes clause 1 and clause 2. Driver arm FILTERED (built at 20d639a9e, unchanged): it stages all
k births from their own streams (`birth_key`) and tries the passing ones in order j = 0..3, admitting the
first the door accepts. Same admitted birth as drawing them one at a time, because each birth's stream is
fixed in advance; the only difference is that all four are measured (0.06-0.08 s each), and the log keeps
all four. If no birth passes, nothing is grown at that checkpoint (no redraw).

- Arm: FILTERED only, cold teach, no nights (`judged_pool` path, extended to accept FILTERED). SHAM beside it,
  report-only, same seeds.
- Seeds: 24 fresh, claimed on SEEDS.md only after both reviewers sign this text. Proposed block 50254-50277
  (a census of 50230-50253 found mentions elsewhere; it gets re-run at claim time).
- Endpoint: SOLVED-HELD with provenance LEARNED, as in the POOL row. SOLVED-THIN is not a solve.
- Floor (written before data): PASS if FILTERED solves on >= 20 of 24 seeds. FAIL otherwise.
  On FAIL the filter is not adopted as written; the row is reported and goes back to the reviewers.
  No re-run on the same seeds.
- Reported beside the verdict (not part of it): the share of checkpoints where no birth passed and nothing
  grew; harm (any admitted birth with clause 2 False -- must be 0 by construction, so a nonzero count is a
  driver bug and voids the row); SHAM's count; held-silence (scoped and unscoped); platform key.
- B's report-only check on the spent seeds 50206-50229: FILTERED replayed on those seeds, reported only, never
  counted. (Reading of B's ask; B to confirm.)
- Disclosures: seeds share one fixture and dev brain seed 0. Power at a true rate of 0.95: P(>= 20/24) = 0.99;
  at 0.90: 0.92; at 0.85: 0.71; at 0.75: 0.25 (independent-seed binomial, optimistic).
- Still owed before any live use, unchanged: the breadth-vs-held-silence row and a second fixture.

### r3 folds (A+B CONFIRM FOR CLAIM, 2026-12-09 04:39Z; A checked power 0.994/0.915/0.713/0.247)

1. Door rule from r1, carried forward: a door refusal offers the next passing birth in order, with no new
   births. If none is left, nothing grows at that checkpoint; it is logged and counted in the grew-nothing share.
2. An unsolved seed where the filter left nothing to grow is a FAIL seed, not INVALID.
3. The 20/24 floor is CHOSEN, a guard set against POOL's 23/24. Power is 0.71 at a true rate of 0.85, so a FAIL
   is stated as "the filter may cost solves", and it is weak evidence against a true rate in the mid-80s.
   No re-run.
4. Harm is impossible by construction under FILTERED: a nonzero count is an instrument fault, not a finding.
5. B's spent-seed check is confirmed: FILTERED replayed on 50206-50229, report-only, run as a dev check BEFORE
   the fresh claim.
