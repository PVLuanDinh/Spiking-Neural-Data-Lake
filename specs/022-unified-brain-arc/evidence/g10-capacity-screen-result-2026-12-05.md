# G10 certificate-only screen: result (2026-12-05) — DOES NOT SAY CAPACITY (held lines invisible to the certificate); confirmed by both reviewers 20:21Z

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

## The reviewers' reading (2026-12-05 20:21Z, both, relayed by the coordinator)

Both CONFIRM DOES NOT SAY CAPACITY with the blind-certificate sentence. Signed wording: "On reused words the
bare learner has the capacity: a frozen-code weight setting exists for every slowed problem and every
sitting solved by the cap without units. The cost looks like the protection's, not missing capacity; that
is unproven while the certificate cannot see the protection. As built, the growth loop would never answer
that cost. Not a P8 null."

Decided (both): do not hold; next = the certificate sees the protection (precondition, own criteria), the
Part 2(b) design text in parallel (no run), fixture testbed only.

## Code fact found while writing the next criteria (author, 20:25Z; changes no verdict above)

With no grown units, `diagnose` takes branch 4: the farkas test on the code's keys (CAPACITY), then
`separating_witness` (SEPARABLE). `separating_witness` solves for ANY weight setting, unbounded, from zero,
not from the learner's current weights; it reads neither `_g9_neuron_mask` nor anything else about
protection. The mask the reviewers cited (`capacity_certificate.py` 329, 348) is read only by
`grown_separator`, branch 3, which runs only with grown units and returns nothing when the plasticity stack
is on (the testbed's learner has it on). So each SEPARABLE above means "some frozen-code weight setting reads
every item right", with no claim that teaching from the current weights can reach it.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
