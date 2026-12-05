# G10 certificate-only screen: result (2026-12-05) — DOES NOT SAY CAPACITY (held lines invisible to the certificate); awaiting both reviewers

UNCERTIFIED draft, not to merge. Amendment 5 r1, Part 2(a). Report only; claims nothing toward G10; no board
seed; no unit admitted; nothing here is growth.

Criteria: `g10-capacity-screen-CRITERIA-2026-12-05.md`, r1 signed by both reviewers (93a5545), reviewer A's
mirror line folded before the run (a77b7c7). Code: PR 44 at 88485f4 (`screen5`, `readscreen5`), committed
and pushed before the run. Fixture seeds 7 (world 0) and 8900 (world 1), positions 1-12, run in parallel,
41 s; no crash, no re-run; read once. Rows: `g10-capacity-screen/` (`rows.jsonl`, `reading.json`).

## Table

Every one of the 24 sittings was slowed at the budget (scorer's cost above B = 2 x fresh), so every one was
diagnosed; every one was solved by the cap.

| Seed | positions | fresh cost | budget B | carried cost (to cap) | verdict |
|---|---|---|---|---|---|
| 7 | 1-12 | 8-12 | 16-24 | 36-96 | SEPARABLE on all 12 |
| 8900 | 1-12 | 4-8 | 8-16 | 24-72 | SEPARABLE on all 12 |

Per position (seed 7 / seed 8900), carried cost at cap: 1: 36/24; 2: 64/48; 3: 84/48; 4: 96/72; 5: 64/68;
6: 68/72; 7: 76/64; 8: 64/52; 9: 80/64; 10: 64/64; 11: 68/52; 12: 52/72.

2 x 2 table (verdict by solved-by-cap): CAPACITY or STATE+CAPACITY: 0 solved, 0 unsolved; any other kind:
24 solved, 0 unsolved. Kinds: SEPARABLE 24; CAPACITY, STATE+CAPACITY, STATE, UNRESOLVED, DATA 0.

Instrument checks: the learner's state digest was identical before and after every diagnosis (24 of 24);
`learner._g9_neuron_mask is None` on every sitting; the static check (the certificate names none of
`_fixture_held`, `_fixture_active`, `put_back`) passes in the build's tests.

## Reading (criteria order)

1. NOT READABLE: no (24 diagnosed sittings, at least 4 required).
2. SAYS CAPACITY: no (0 of 24).
3. DOES NOT SAY CAPACITY: yes. The visibility check found both conditions true (mask None on every sitting;
   the certificate reads none of the protection's line sets), so the sentence is: "the diagnosis as built
   does not see this protection (held lines invisible to the certificate); so a DOES NOT SAY CAPACITY cannot
   clear the protection either."

Consequence as written in the criteria: the rung becomes problems the bare learner fails, placed on stream
B's reused words, waiting on G2's repair and the real binding. Not a null under P8.

## Stated beside it, deciding nothing

- At twice a fresh learner's cost, the certificate found every slowed problem SEPARABLE on the frozen code:
  a weight setting that reads every item right exists without new units. That matches what happened next:
  every sitting went on to solve by the cap without any unit.
- What it does not say: whether the protection that slowed the problem would allow that weight setting to
  be reached; the certificate cannot see the protection (above).

## Sample size (P1)

A fixture screen, not a measurement. measured SD: none. effect: one CAPACITY verdict. target: 2 fixture
seeds x 12 positions. looks: one. spending: none. futility: NOT READABLE below 4 diagnosed sittings (not
met: 24). cap: 2 seeds.
