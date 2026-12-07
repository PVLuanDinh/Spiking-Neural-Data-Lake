# G10 alpha (c) LEARNED VOTE run: INTENTS r0 (pre-data, 2026-12-07, G3)

Asked by A+B (relay 04:35Z): (c) first. Own commit before seeds and driver. No live home.

## 1. Form (all built; no new code expected)

- Learned out (P-OUT): Q's factory `"answer": "out_v1"`, out born 0 on every label, `"m_out"` = 0.0267756 (path
  intents sec 3, derived), out deposit through `out_arm_d` with the canonical band (`out_w_max` added at bind). B1:
  no row (b) credit while no out is positive; should = out_role(out, m_out) == taught label.
- Feed path + the (iii) floor on Q's reader: `"reader_teach": "label_1a_margin"`, `"m_r"` = 0.2029078 (reader margin
  design sec 7). The reader margin is the reader's own drives (out term excluded); the answer the gate checks is the
  pre-teach posed read WITH the out term (out_v1).
- Build: PR 23 52dbc85e (no change expected; if the driver finds a needed change, it goes to A+B as a build sha
  before any run). Driver checks after bind: credit, trace, answer out_v1, m_out, out_rule, out_w_max canonical,
  reader_teach label_1a_margin, m_r (any miss = INSTRUMENT FAULT).
- Fixture otherwise the feed-path run's (parts planted and presented in this process, delivery (2, 2), unit 40,
  window 12, starts S-high 0.80 / S-low 0.40, E = 40, order rule crc32("{seed}:alpha-order:{epoch}")).

## 2. Arms (same 8 seeds)

PRIMARY out_rule "plain" + band (A, as ruled before); BESIDE "1a" (B). 8 seeds x 2 starts x 2 arms = 32 runs.

## 3. Verdict (S-high judged; S-low reported)

- DEADLOCK: max(out) <= 0 at the end of epoch E_D = 10 (not judged). Every S-low run must be DEADLOCK (out born 0,
  the unit never fires at 0.40); anything else = INSTRUMENT FAULT.
- Role at 40 = out_role(out, m_out); None = NOT SHOWN. Judged on the role's polytope at exact (2, 2) (AND for
  GOAL, NOT_AND for GREET; m 0.031, tol 1e-9) with the unit's own spikes right for that role (disagreement = FAULT),
  AND the read co-judged: Q right on all 4 combos (argmax over ALL labels, out term included).
- Tiers: PATH SHOWN (role polytope + spikes + read right x4 + every reader lead >= m_r); PATH SHOWN, FLOOR NOT
  REACHED (right x4, some lead < m_r); UNIT LEARNABLE, PATH NOT SHOWN (role polytope + spikes, read wrong);
  NOT SHOWN; DEADLOCK. Per arm: the weakest over its 8 S-high runs.
- Faults also: the 14 other keyed rows moved; a part's held digest changed; B's in-run out-term red (recorded
  grown term = out x PSP) mismatched.
- Wording: "should-fire planted" is dropped ONLY if every S-high run of the arm learns a role; otherwise the count of
  seeds with a learned role is reported. Labels kept: "WITH error-gated label teaching on Q's reader with margin
  floor m_r", "parts presented in this process", one level, two parts, AND family, window 12, exact delivery, guard
  OFF if so, part order not readable (GR/RG/RR share one reader code), "retention under other problems' teaching
  owed ((a))".

## 4. Predictions (pre-data)

- A (plain): GREET (NOT-AND) leads, from the sign table (the path run: GREET 8/8 under plain).
- B (1a): GOAL role (the path run: 5/8).
- G3: with the reader now learning (feed path + floor), the GG miss of the path run is repaired by the reader in
  both roles, so PATH SHOWN on every S-high run that learns a role; the role per seed as in the path run.
- Reported per seed: role, first-positive epoch, out per label at 40, reader GG lead trajectory, label steps per
  epoch, out-term contribution vs reader lead per combo at 40.

## 5. Seeds

8 fresh, claimed by G3 after A+B confirm these intents and have the build sha; board line via the coordinator.
Read ONCE, then SPENT.

## 6. r1 folds (A+B CONFIRMED for the run, relay 2026-12-07 04:37Z; pre-data, before the claim)

- Label (A): nothing is planted (out born 0). "should-fire planted" is DROPPED with its every-seed condition. Each
  run is tiered on its own: a learned role is judged as a learned vote; no role at 40 = UNIT ONLY / NOT SHOWN for
  that seed (UNIT ONLY cannot occur without a role, so no role = NOT SHOWN unless DEADLOCK).
- Prediction (B), refined: under 1a, GG read errors continue while the unit fires on all four; the 1a out deposits
  push out[GOAL] past m_out (GOAL role); then row (b) shapes the unit and the reader follows. Named risk: the reader
  steps repeatedly before the unit separates. Seeds where the read is right x4 with NO role are counted separately
  as "read without role" (the unit was not needed).
- Reported per run (B): the epoch the role is first learned (out_role not None at an epoch end), the epoch the unit
  first separates (inside its role's polytope at an epoch end), and the epoch the read is first all right (the four
  pre-teach answers of an epoch all right).

## 7. Seed claim (dated 2026-12-07 04:45Z)

SEEDS 50150-50157 (8): G10 alpha (c) learned vote run, intents r1 e97d5e02, build PR 23 52dbc85e, owner G3, cloud.
Checked: no seed use on any origin branch; follows 50142-50149 (SPENT); clear of 9800-9899, 9920/9921, 9400-9415.
Used ONCE for 32 runs, then SPENT.
