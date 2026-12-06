# Top-k tie order in the one grower's admission: determinism defect and fix (DESIGN r0, 2026-12-06)

Owner: G3 thread (PR 23). For A+B before any build. Status: a measured finding plus a proposed fix. Nothing is
built and nothing is re-pinned.

## 1. Finding (measured in the cloud on PR 23 4f3bafaf; P8 record)

`candidate_lifecycle.select_block` ranks the candidate pool by `pool.score + pool.passes.float() * 1e12` in float32, then takes
`torch.topk(rank, k)`. The float32 spacing at 1e12 is 65,536. Every passing candidate's score in these runs is at most 5.06,
so every passing candidate gets the SAME rank, exactly 1e12. With more passing candidates than places, `torch.topk` picks
among exact ties. PyTorch leaves the order of exact ties unspecified.

| fixture | blocks with passing > k | all passing ranks equal | pick = top by score | pick = lowest pool index |
|---|---|---|---|---|
| online[1-delta_open] (600 ticks) | 6 of 1,123 | 6 | 1 | 6 |
| percept 9000-9003, 600 ticks | 9 | 9 | 2 | 9 |

Every k here was 1. Largest passing score seen: 3.58 (online), 5.06 (percept).

- **The grower does not choose among passing candidates by score, on any machine.** On this torch build the pick is
  the lowest pool index, which in practice is the first scale drawn. Score breaks the tie in only 3 of 15 cases, and
  only because the best-scoring candidate also had the lowest index.
- **Determinism (P4b risk), B's pre-data class:** if the tie order differs, the unit picked differs, with margin 0.
  That can happen across torch builds, versions, thread counts or devices, even on one machine. This is a determinism
  defect, not a boundary flip.
- This is the O5 question (g3-growth-loop.md 2.5 / line 645): the bonus tie was kept byte for byte, with its fix left
  to "its own stacked commit with its own before/after fingerprint". This note is that commit's design.
- The cloud-vs-Windows unit-count difference on online[1-delta_open] (9 vs 7) is NOT yet attributed to this. That
  waits for the Windows decision trace (tests/decision_trace.py). The defect stands on its own whatever that shows.

## 2. Fix (proposed)

- `select_block` ranks LEXICOGRAPHICALLY by (passes desc, score desc in float64, pool index asc), with no additive
  bonus. It is one stable sort, `sorted(range(n), key=lambda j: (-passes[j], -score64[j], j))[:k]`, or the same with
  torch on (passes, score) keys plus an explicit index tie-break. After that, the existing "contributes" filter and the
  L3 zero-variance rule stay as they are.
- `reverse=True` (C6's red) keeps its meaning: the pool order is reversed before ranking, so with the explicit index
  tie-break the red still moves the pick wherever ties exist.
- Draw order and RNG consumption do not change.
- **Reds:**
  - R-TIE-ORDER (r1, A+B 09:39Z; replaces r0's self-contradictory form): (a) under exact ties the pick is the
    lowest index in the given order; reversed, it is the reversed order's lowest index; both deterministic (A).
    (b) The pick equals the explicit reference `sorted(range(n), key=lambda j: (-passes[j], -score64[j], j))[:k]`
    on planted pools, with exact ties and with gaps under 65,536, also through a differently ordered internal
    path (a permuted torch call mapped back) and with torch threads 1 and n (A, B). (c) Gaps under 65,536 pick
    the highest score; fails on today's code (both).
  - R-PASS-FIRST: a failing candidate with a huge score never outranks a passing one.
  - C6 (existing): reversing the pool still changes a fingerprint.
- **Commits:** (1) the fix alone, dated, with the reds; (2) a re-pin with the cause named. Every percept and online
  fingerprint moves, because picks change wherever passing ties existed. The re-pin covers the keyed cloud pins, and
  the Windows values are re-recorded on Luan's machine (the owed TRAJ crcs come in the same run).

## 3. What it blocks and what it means

- It blocks PR 23 going to main. It does not block the fork merge or other PR 23 work.
- Measured G3/G10 results stand, disclosed as "picks among tied passing units were arbitrary (lowest pool index on
  the measuring build)". Frozen plans that have not run yet get a dated note naming the fix sha.
- The first live restart on the fixed build is Luan's call. It changes which percept units the live brain admits
  from then on. No stored unit moves, because restore never recomputes a growth decision (P4b check, BATTERY-OWED-PR23
  09:40Z).
- Scale: one sort of the pool per block (P = t_cand x scales), the same order as today's topk.

## 4. Questions for A+B

1. Is the pool index the right final key? Today's "first scale wins" is what the measured runs did. The alternative
   is a candidate-content key, such as a crc of the (W, b) bytes, which is independent of draw order but adds a hash
   per candidate.
2. Order: build the fix before or after the Windows decision trace? Proposed: after it lands, so the trace still
   reads the build that produced the 9-vs-7 finding.

## 5. r1 (A+B CONFIRMED FOR BUILD, relay 09:39Z)

Q1: the final key is the pool index (both). Q2: order = Windows decision trace lands, then the fix commit, then
the re-pin with the cause named. R-TIE-ORDER replaced by the union above; R-PASS-FIRST and C6 as written.
