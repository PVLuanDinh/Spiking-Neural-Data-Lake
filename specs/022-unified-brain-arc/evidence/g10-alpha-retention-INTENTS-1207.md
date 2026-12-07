# G10 alpha (a) RETENTION under other problems' teaching: INTENTS r0 TEXT (pre-data, 2026-12-07, G3)

Written now as text (A+B 04:35Z); runs straight after (c), on (c)'s form, with fresh seeds. No "combines and
remembers" line goes to Luan until this passes. No live home.

## 1. Threat list: every shared channel into Q's held reads

| # | channel | how it can move Q's answer | held by construction? | tested here |
|---|---|---|---|---|
| T1 | grown units / freeze | another problem's teaching changes unit 40 (w_in, theta, out) if units are shared | YES on this fixture: each actor builds its own population (multi_problem_port off); unit 40 is Q's. Under a shared population (port step 2b) the freeze set gates it | report only (fingerprint of unit 40 before/after) |
| T2 | keyed return rows / Q's freeze mask | rows into unit 40 learn on Q's teaches only (Q's port view) | YES: another actor's teach never applies Q's port; Q's freeze mask (population.frozen) is checked | Q's port weights equal before/after |
| T3 | the pool (THE reservoir) | Q's reader reads pool features; any change to the reservoir's structure or weights changes Q's codes | NO: shared. Each event reads a reset fork (reset_carriers, count 0), so carried state is not a threat; structural change is | YES: Q held reads + reader leads after the other problems' teaching; pool fingerprint before/after reported |
| T4 | the reader's feed (w_feed) | feed rows map unit 40 into pool lines | YES for existing lines (rows fixed at bind); a line joined later takes a zero row (join_fed_unit). Pool growth changes n | report only (feed digest) |
| T5 | the parts' own teaching | continued teaching of ii.xor / ii.twin changes their answers -> delivered answers -> Q's afferents | NO in general (piece 2 refuses plain teaching of a solved part and requires every part solved for a composite solve; the fixture plants part answers) | YES: parts taught further on their real path (planted answers off for the parts' reader) and Q read through the parts' real answers |
| T6 | Q's own reader learner | only Q's teaches deposit on it | YES (per-actor learner) | Q reader snapshot equal before/after |

## 2. Protocol (outline; fixed before seeds after A+B read)

- Phase 1 = (c)'s run to epoch 40 on fresh seeds (S-high; PATH SHOWN required to enter phase 2; others reported).
- Phase 2 (other problems' teaching), Q not taught: (i) bind and teach one unrelated posed problem P (proposed
  i.S0C0, not a part, not Q) for 40 epochs; (ii) continue teaching both parts for 40 epochs on their own path.
- Reads after phase 2: Q's held read on all 4 combos (argmax over ALL labels), reader leads vs m_r, the unit's own
  spikes and polytope; T1-T6 digests.
- Verdict: RETAINED = right x4 with every lead >= m_r and the unit's role polytope still passing; RETAINED BELOW
  FLOOR = right x4, some lead < m_r; NOT RETAINED. Each threat's "held by construction" claim that fails its digest
  = INSTRUMENT FAULT.

## 3. Open for A+B

- P's identity (i.S0C0 proposed) and whether P shares the pool only, or also a population (port step 2b).
- Whether phase 2 (ii) teaches the parts with real readers (then the parts' answers may change, T5) or keeps them
  planted (then T5 is untested).

## 4. r1 (2026-12-07 ~04:55Z, pre-data): A+B 04:37Z answers folded, plus two code facts

Code facts found while folding (both checked on build 52dbc85e, report-only probe, no seeds):

- F1. A composite cannot join a shared population: `PosedActor.__init__` refuses it
  ("composite: no shared-population join (alpha route r1)"). Probe on a Brain built with
  multi_problem_port=True: ii.xor and ii.twin bind under the port; Q's bind is refused.
- F2. There is no Brain-level "normal loop with growth" for a posed problem yet (that is T6's posed
  loop on the one grower, still owed). On a Brain a posed problem grows only through the door's admit
  op (`_g9_apply_source` admit), as test_g9_posed_actor._admit drives it.

Protocol r1 (replaces sec 2 where they differ):

- Home: one throwaway Brain with multi_problem_port=True. ii.xor, ii.twin and P share ONE population
  (port step 2b) and the pool; Q shares the pool and keeps its own population (F1). So for Q, T1 is
  held by construction (refusal), reported as such with unit 40's fingerprint before/after; P's growth
  can reach Q only through the parts' answers (T5) and the pool (T3).
- P by a written rule (A+B: "i.S0C0 if it fits, cited"): P = i.S0C0 if it is registered in
  taught_problems.PROBLEMS (it is), is neither a part nor Q, and binds under the port beside the parts
  (checked in preflight; if the bind is refused the run stops, nothing substituted).
- Parts get REAL taught readers (planted answers off): phase 0 teaches ii.xor and ii.twin on their own
  path until each is solved (their own solved rule), cap E_P = 200 epochs each; a part not solved by
  the cap = run VOID (reported, no Q read). Then phase 1 = (c)'s plain S-high run to epoch 40 with Q
  reading the parts' real answers (out born 0, label_1a_margin, m_r 0.2029078); PATH SHOWN at 40 is
  required to enter phase 2, otherwise the run is reported at its phase-1 tier only.
- Phase 2, Q not taught: P runs 40 epochs of its own teaching, then the parts 40 more epochs each on
  their own path. P's growth (F2): at the end of epochs 10, 20, 30 and 40, if P's held read is not right
  on every item, the posed certificate (P's own posed_keys + capacity certificate) is read; CAPACITY
  admits ONE unit through the door's admit op into the shared population, under the existing admission
  gates (ticket, ledger, band OFF as in every run so far). Candidate = the door's existing constructed
  shape (disclosed: not a learned source). Reported: admissions, retire attempts (none are made by this
  protocol; any made by the code are listed), population size before/after, pool fields
  (fingerprint, n), feed digests. 0 admissions = "T1 not exercised" (never "T1 held").
- Reads after phase 2: Q's held read on all 4 combos through the parts' REAL answers, Q's reader leads
  vs m_r, unit 40's spikes and its role polytope; the parts' own held reads; T1-T6 digests.
- Verdicts (A+B): RETAINED = right x4, every lead >= m_r, role polytope passing; BELOW FLOOR = right x4,
  some lead < m_r; NOT RETAINED = otherwise. A part whose answers changed in phase 2 is reported by
  item with Q's read under it (a Q change caused by a part change is "part moved", named apart). A
  "held by construction" threat whose digest moves = INSTRUMENT FAULT.
- Seeds: 8 fresh, claimed after A+B confirm r1 and after the build sha (if any) is sent (B's rule).

Open for A+B (r1):
- Q1. F1: accept Q in its own population (recommended; lifting the r1 refusal is its own design row)?
- Q2. F2: P's growth through the door admit op with the constructed candidate shape (recommended), or
  hold (a) until T6 gives a Brain loop with growth?
- Q3. i.S0C0 is a SEPARABLE cell on the delayed-cue family, so 0 admissions is likely ("T1 not
  exercised"). Add P' = i.S0C1 (needs capacity) as a second, beside arm so the population actually
  grows? Recommended yes, beside only.

## 5. r1 fold (A+B 2026-12-07 04:50Z)

- Q1 answered: take r1 now. P shares the parts' population and Q's pool; Q keeps its own population.
  Report P's admitted units and every changed pool field (A).
- Scope line (B), carried on every quote: "T1 for Q is held by construction because Q has a private
  population; retention of a composite inside a shared population is untested."
- OWED NEXT after (a): the design row that lifts the r1 refusal (composite inside a shared
  population). Scale line: at millions of neurons a composite cannot keep a private population, so
  this row is required before any scale claim. The (a) read is re-run inside the shared population
  once that row lands.
- Q2/Q3 (door admit op with constructed candidate; beside arm P' = i.S0C1) carried as recommended
  unless A+B say otherwise before the seed claim.
