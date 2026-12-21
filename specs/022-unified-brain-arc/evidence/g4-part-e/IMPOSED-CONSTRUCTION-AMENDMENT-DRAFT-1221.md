# Pre-data dated amendment to G7 2.7: a buildable IMPOSED arm (2026-12-21) -- SETTLED by C + D, see section 7

Status: r0 below as sent; SETTLED 2026-12-21 by reviewers C + D jointly (G9 asked G4 to own it). Section 7 is the
ruling and is what was built; where r0 and section 7 differ, section 7 wins. No data read.

Amends `g7-unit-label-gate.md` 2.7 (the IMPOSED bullet, the allotment and the infeasible case) and the build
comment in `unit_organization.sample_exact_m` that cites Codex cp3 #9. RULE, DIST-ONLY, FLAT-KERNEL,
NO-LAYER, RANDOM and RANDOM-SEQ are unchanged. The wiring half's decision is unchanged. Consumer: G9's arm
A8-imp (leg L7, G-R9 (vii), T4's task half), which is unbuilt.

## 1. The defect (found by G4 Part E, PR 128, F2)

The 2.7 sampler gives every arm ONE common allotment, m_t = min(t, q) plus the remainder at the last
arrivals. IMPOSED then restricts arrival t to its EARLIER column mates and refuses when it has fewer of them
than m_t. That is the Codex cp3 #9 choice: refuse, never give fewer. The first unit of each column to arrive
has no earlier mate, yet with t >= 1 and q = M // (N - 1) >= 1 it is allotted at least one edge. So IMPOSED is
Infeasible on every seed whenever q >= 1, which covers every T4 configuration with dbar >= 2. Measured:
`run()` on a synthetic record, N 2000, M 8000, refused IMPOSED on all 8 dev seeds (PR 128
`fixture-synthetic-n2000-1221.json`).

## 2. A second, counting limit (no order fixes it)

Columns of k hold k(k - 1) / 2 pairs, so IMPOSED holds at most N(k - 1) / 2 edges, a mean degree of at most
k - 1 = 7. M = round(N x dbar / 2). So IMPOSED at k = 8 is infeasible for any dbar > 7, and at dbar = 7 every
column is a complete graph: the kernel and the layer term choose nothing. Measured on N = 1000 with the
capacity allotment of section 3: dbar 6 and 7 are feasible, 8 and 9.8 are not. H01's dbar is not read yet.
G4's projection of the directed in+out degree is about 9.8, and the symmetrized value may be lower, so
whether dbar exceeds 7 is unknown until Part B (B-L, PR 123) records it.

## 3. Proposed fix, part 1 (order): a per-column allotment for IMPOSED only

IMPOSED's allotment uses `_allotment(n, m, capacity)` with capacity_t = the number of arrival t's column mates
that arrived before it (instead of t). q = M // (N - 1) as before. Each arrival gets min(capacity_t, q), and the
remainder goes one edge at a time to the last arrivals with spare capacity, so the sum is exactly M. If the
remainder cannot be placed, IMPOSED is Infeasible and refused, never repaired.

- **What this gives up (disclosed):** cp3 #9 kept every arm on the same allotment, so IMPOSED differed from
  RULE only in its candidate set. With this fix, IMPOSED's edges-per-arrival differ from RULE's (early
  arrivals in a column get fewer). The task half's RULE vs IMPOSED therefore also differs in how degree is
  spread over arrival order. Report that beside every A8-imp result.
- RULE and its variants keep `list(range(n))`. Their draws are byte-identical, pinned by a test that compares
  edges before and after on G7's dev seeds.

## 4. Proposed fix, part 2 (count): options for C + D

- **(A) Keep k = 8. IMPOSED is REFUSED when dbar > 7.** A8-imp then reads NOT RUN, and G-R9 (vii) is
  reported untested. Nothing frozen moves. If H01's dbar is above 7, T4's task half never runs.
- **(B) RECOMMENDED: k = the smallest divisor of N that is >= 8 and has k - 1 >= 2 x dbar.** "2 x" keeps at
  most half of each column's pairs wired, so the rule still chooses within a column. N is in {1000, 2000,
  4000}, so a divisor exists for any realistic dbar (k = 25 at dbar 9.8, k = 8 at dbar <= 3.5). k is fixed mechanically, from the
  record, before any T4 or G9 seed, like N. It changes a frozen number (2.7's k = 8), so it needs C + D and is
  disclosed beside every result. Why recommended: (A) likely makes G-R9 (vii) unrunnable on H01's density,
  and (B) keeps 2.7's meaning (the rule applied inside a column only) with no improvised parameter.
- (C) Not recommended: fill columns, then put the rest of M by RULE across columns. That stops being
  "inside a column only", and IMPOSED becomes a mixture of RULE.

## 5. Reds owed with the build

- IMPOSED is feasible at dbar <= (k - 1) / 2 on G7's dev seeds and is never refused for order alone.
- IMPOSED is refused when M > N(k - 1) / 2.
- Every IMPOSED edge joins two units of the same column, and IMPOSED has exactly M edges.
- RULE, DIST-ONLY, FLAT-KERNEL, NO-LAYER and RANDOM-SEQ edges are byte-identical before and after.
- Under (B): k is the smallest qualifying divisor, and a dbar with no qualifying divisor refuses.

## 6. Who builds what

G4 builds parts 1 + 2 in `unit_organization.sample_exact_m` / `t4_wiring_half` (G7's file, minimal edit) and
in `g4_part_e.columns` (k from the record) on PR 128's branch, after C + D rule. G9 builds A8-imp on the
result.

## 7. The ruling (C + D joint pick, 2026-12-21) and what was built

**Part 1 -- ERRATUM, confirmed (C, D).** 2.7's "certain once q > 7" is wrong both ways: with the common
allotment IMPOSED fails at every q >= 1, and the real limit is the count limit. The correct feasibility
condition replaces it: **IMPOSED is feasible iff M <= the within-column pair count, N(k - 1)/2 for equal
columns of k, and every arrival's allotment is drawn from earlier column mates with positive weight.**
Why the allotment change is allowed although 2.7 says an infeasible arm is "never repaired by changing the
density or the order" (C 1): it is pre-data (synthetic fixtures only, no H01 dbar read), it touches IMPOSED
only, and it fixes a construction that refused by design, contrary to the text's own stated limit. The
code's t is 0-based: the draft's min(t, q) is the frozen min(t - 1, q). Built in
`unit_organization.sample_exact_m`: IMPOSED's capacity is the earlier column mates; the count limit is
refused BY M with its own message ("count limit"), and kernel underflow keeps its own ("fewer
positive-weight candidates") (C 4). Disclosed: IMPOSED's edges per arrival differ from RULE's (D).

**Report-only control (D, C).** IMPOSED-RANDOM: IMPOSED's columns and allotment, uniform choice among
earlier column mates. It runs beside every IMPOSED read at k = 8 and at k* (a `t4_wiring_half` arm that
decides nothing, and in `g4_part_e`'s secondary). RULE vs IMPOSED results name both differences: the rule
vs no rule, and the candidate set plus allotment.

**Part 2 -- (A) primary, B's k* a labelled secondary (D; C joins).** k = 8 stays primary: 2.6 ties it to the
owner-saved column contract ("roughly 8-10 excitatory neurons with shared inhibition") and T1's COL(8).
- Primary: dbar <= 7 runs as frozen. Every IMPOSED result prints the wired share s = M / (N(k - 1)/2) (C 3).
  When s > 0.5 (dbar > 3.5) it is labelled "near-complete columns: more than half of each column's pairs are
  wired; at s = 1 every pair is, and IMPOSED is the same graph as IMPOSED-RANDOM" (C's wording) and still
  counts. When M > N(k - 1)/2 (dbar > 7) A8-imp's primary reads NOT RUN and
  G-R9 (vii) is reported untested at the engine's column size, to Luan by name.
- Secondary: IMPOSED-k*, **k* = the smallest divisor of N that is >= 8 with k* - 1 >= 2 x dbar**, frozen
  now, fixed from the record before any seed (C 5). The factor 2 is a CHOSEN density cap (at most about half
  a column's pairs wired), disclosed, not derived. Worded "imposed columns of k*, not the engine's column
  size"; it never decides the primary red. Option (C) is out.

**Reds built** (tests/test_unit_organization.py, tests/test_g4_part_e.py): a column's first arrival gets no
edge and the arm places exactly M in-column edges (replaces the cp3 #9 pin); M = 7N/2 feasible at k = 8 and
M + 1 refused by "count limit"; kernel underflow refused by its own cause; RULE, DIST-ONLY, FLAT-KERNEL,
NO-LAYER and RANDOM-SEQ byte-identical to digests taken on main b4480db3 before the change; t4_wiring_half
refuses IMPOSED and IMPOSED-RANDOM only by count and still decides; g4_part_e's primary/secondary labels,
share, causes and the k* rule (25 at dbar 9.8 for N 1000, 20 at 8.0 for N 2000, 8 at 3.5 for N 4000).

**Owed to Luan (coordinator reports):** if the k = 8 primary is refused, for EITHER cause (the count limit,
H01's symmetrized dbar above 7; or too few positive-weight column mates), T4's task-half red "below imposed
columns" is untested at the owner's column size of 8, and only the k* secondary reads. The label names the
cause. (C, optional, not done: `imposed_reading` re-derives the cause from M and k instead of carrying the
sampler's message; they agree because `columns()` refuses an N that is not a multiple of k.)

**IMPOSED's Q (C, D).** With one allotment, IMPOSED and IMPOSED-RANDOM put the same number of edges in each
column, and Louvain's partition is the columns, so their Q is IDENTICAL to the last digit (the fixture shows
it on all 8 seeds at k* = 20, Q 0.98999). IMPOSED-arm Q values are report-only, never cited as "imposed is
more modular", never set against RULE's Q; the comparison that matters is G9's task half.
