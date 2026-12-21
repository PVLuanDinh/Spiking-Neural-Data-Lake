# DRAFT r0, pre-data -- dated amendment to G7 2.7: a buildable IMPOSED arm (2026-12-21)

Status: DRAFT, unreviewed. For reviewers C + D (G9 asked G4 to own it, 2026-12-21). No data read. No code has
changed yet. The build follows the ruling.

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
