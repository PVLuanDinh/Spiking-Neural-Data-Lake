# G10 alpha (c) learned vote: run reading (read once)

Intents: g10-alpha-learned-vote-INTENTS-1207.md (r1 e97d5e02, seed claim sec 7 ed27709f).
Build 52dbc85e (no new code). Driver tests/alpha_learned_vote.py at 9cd62eaa.
Seeds 50150-50157 (8), cloud, 32 runs (2 arms x 2 starts x 8 seeds). SPENT.
Board line owed via coordinator: "50150-50157 (8): G10 alpha (c) learned vote run,
PR 23 intents e97d5e02, owner G3, cloud, claimed 2026-12-07".

Instrument: preflight ok (baseline EXPLORE, planted reads GOAL/GREET right, unit fired),
B red 0 mismatches over 12,826 grown terms. No faults.

## Verdicts (per-run tiers, role-aware co-judged)

| arm | start | tiers | learned role |
|---|---|---|---|
| plain | S-high | PATH SHOWN 8/8 | GREET 8/8 |
| 1a | S-high | PATH SHOWN 2/8 (50155, 50157), NOT SHOWN 6/8 | GOAL 2, none 6 |
| plain | S-low | DEADLOCK 8/8 (required) | - |
| 1a | S-low | DEADLOCK 8/8 (required) | - |

read_without_role = 0 in both arms (no run read all four right without a learned role).

## First epochs (role, separated, read all right) and min lead at epoch 40

plain: (1,5,13,0.2048) (1,6,20,0.2045) (1,6,12,0.2072) (1,6,16,0.2030) (1,6,15,0.2104)
(1,6,17,0.2100) (1,5,18,0.2080) (2,5,16,0.2094). Every min lead >= m_r 0.2029078.
1a with role: 50155 (3,12,24,0.2036), 50157 (8,11,23,0.2036).

## Facts beside

- plain end state: out GREET ~1.54; keyed rows x = (0.535, 0.535, 0.8, 0.8); out term 0.344
  on GR/RG/RR, 0 on GG (the GG -> GOAL answer is the reader's own, not the vote's).
- 1a no-role runs (6): out stays on one label at ~0.0134 = s, below m_out 0.0268; x stays
  0.8 on all rows so the unit fires on all 4 items and the codes are identical; the reader
  keeps stepping (1-3 steps per epoch at the end) and reads one label for all items.
  This is B's named risk realized: the reader steps repeatedly before the unit separates,
  and out ping-pongs within one step below m_out.

## Predictions scored

- A: plain learns GREET role: HELD 8/8.
- B: 1a learns GOAL role: HELD 2/8 (6/8 no role, by the mechanism above).
- G3: PATH SHOWN wherever a role is learned: HELD 10/10.

## Labels (carry with every quote)

Out vote LEARNED (born 0, nothing planted); WITH error-gated label teaching on Q's reader
(label_1a_margin, m_r 0.2029078); parts presented in this process; one level, two parts,
AND family, window 12, exact delivery, guard OFF; deterministic end points per seed (not a
reliability estimate); retention under other problems' teaching owed separately (row (a)).
Not "combines and remembers".
