# (c) UNIT-ABLATION READ (A+B 2026-12-07 04:46Z): report-only, no new seeds

Script tests/alpha_vote_ablation.py (this commit). Deterministic replay of the 8 spent plain S-high
runs (50150-50157, build 52dbc85e) to epoch 40 with the (c) driver's own loop; the unit is silenced at
READ TIME only (Q's population fields swapped, restored after). Output ablation-result.json.

Identity red: 8/8 replays equal the recorded end state through JSON (out, keyed rows x, 4 reads,
4 reader leads). Restore red: 8/8 re-reads after restoring equal the pre-ablation reads and drives.

## Result: UNIT NEEDED 8/8 (A's expectation held)

| ablation | reads (GG, GR, RG, RR) | reader drives spread across combos |
|---|---|---|
| none (recorded) | GOAL, GREET, GREET, GREET 8/8 | 0.258-0.331 |
| A1 out AND feed zeroed | GOAL x4 on 8/8 (3 of 4 wrong) | 0.0 exactly (4 codes identical) |
| A2 out zeroed only (vote cut) | right x4 on 8/8, reader leads unchanged (0.203-0.400) | 0.258-0.331 |
| A3 feed zeroed only | right x4 on 7/8 (vote alone); 50150 GOAL x4 | 0.0 exactly |

Facts:
- With the unit silenced the reader's code does not depend on the parts' answers at all: the 4
  codes are byte-identical (spread 0.0). The parts' answers reach Q's reader ONLY through the unit.
  "Reader solves Q directly" is ruled out on this fixture.
- Two channels carry the unit to the answer. The FEED path alone (A2) gives the full read with every
  reader lead >= m_r (this is what label_1a_margin taught). The learned VOTE alone (A3) gives the read
  where the reader's GOAL bias on the identical code (0.207-0.268) is below the out term 0.344; on
  50150 the bias is 0.3999 > 0.344, so the vote alone fails there. In the normal read the vote is
  redundant on 8/8.
- Correct wording: "Q's answer comes from the unit (silencing it fails 3 of 4 combos); the unit reaches
  the answer mainly through the reader's feed path; the learned vote alone carries it on 7 of 8."

Recorded beside (B, 04:46Z): in all 6 1a failures out ends at exactly s = 0.01339 = m_out/2: 1a takes
one deposit, then its gate stops paying while the reader keeps stepping (1a x m_out=2s near-deadlock).
Why-look owed only if 1a is ever needed; plain unaffected.

Labels as the (c) reading, plus the full scope line: parts' answers presented in this process; one
level, two parts, AND family, window 12, exact delivery, guard OFF; GR, RG and RR share one reader code
(order-blind); WITH error-gated label teaching on Q's reader; deterministic per seed; retention under
other problems' teaching owed (row (a)). Not yet "combines and remembers".

## Signed wording (A+B 2026-12-07 04:50Z, union)

"Q's answer comes from the unit (silencing it fails 3 of 4 combos, and the reader's codes become
identical). The unit reaches the answer mainly through the reader's feed. The learned vote's main job
is choosing the unit's role (which pattern it learns to fire on); on its own it also carries the read
on 7 of 8. On 50150 the vote alone falls short (reader bias 0.400 against out term 0.344)."
B: A1 earns "combines earlier answers (parts presented separately)" on this fixture, with the
existing labels. Retention (row (a)) still owed before "combines and remembers".
