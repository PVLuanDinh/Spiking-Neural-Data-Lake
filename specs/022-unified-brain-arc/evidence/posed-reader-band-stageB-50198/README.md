# POSED-READER BAND stage B: seeds 50198-50205 (fresh, claimed e08dd850), one read

- Driver `tests/posed_reader_band_stageB.py` at 9e1f753d. Build: PR 23 at 9e1f753d (band 426f8504, PR 57's rule
  and cap, cap fix 633b3492).
- 88/88 jobs ran in one pass with no restart. Intents are design sec 12, 12.1, 12.2 and 12.3.
- Reading: `tests/posed_reader_band_stageB_read.py out` gives `summary.json`. Raw rows are in `jobs.tar.gz`.
- Seeds 50198-50205 are SPENT.

## 1. Faults, read first

There are none. The script checked:
- L2: max |w| <= 4.0 through epoch 400; clipping present; exactly one POSED_TEACH_CAP at 1,600; the report row;
  the boot line after a fresh-process reopen, with fault None.
- L1: 1,600 teaches at epoch 400; on every solved job the freeze refusal names G9_SOLVED_FROZEN; held_out is
  byte-identical, and held_out_check reads "held".
- No INSTRUMENT FAULT row, which means no POSED_TEACH_CAP inside any L1 judged/held teaching or any RR2 job.

## 2. Outcomes against the dev-informed expectations (sec 12)

- **L1 twin:** "SOLVED-HELD by 360" on 16/16 jobs, 8/8 seeds per arm (expectation: at least 7/8). First floor
  at epochs 202-267.
  - Max |w| is 4.0 on 6 seeds, which clipped 140-1,948 synapse writes.
  - The other 2 seeds never reached the band and were never clipped: 50199 peaked at 3.66 and 50205 at 2.44.
  - The freeze tail is clean on 16/16. The two arms give identical rows (no arm contrast, as stated).
- **L2 xor, judged at 200:** NOT SOLVED, BOUNDED AT BAND on 16/16, with max |w| = 4.0.
  - Max sum |w| per label neuron is 119.9, against the ceiling of 1,024.
  - Saturated share is 0.0009-0.0017.
  - The old GROWTH test (more than 1.8025) holds on all 16, reported beside the label under its old name.
- **L2 tail (201-400, never re-judged):**
  - max |w| stays at 4.0;
  - max sum |w| is 140.2 at 400;
  - saturated share is 0.0035-0.0039 at 400;
  - no job floors in the tail;
  - the cap tail is clean on 16/16: exactly one POSED_TEACH_CAP at 1,600, the report row, and the boot line
    after reopen.
- **L3:** PATH SHOWN-HELD 16/16, never clipped (max |w| 1.64).
- **C1:** CONSTANT 2/4 16/16.
- **RR2:** held 16/16, with zero loss after xor and c1d teaching.
- **RR3:** held 8/8.

Hypothesis label: "band removes the pair-mate runaway". On these seeds the band holds every marked reader's
|w| at or under 4.0, and twin still solves and holds on all of them. xor is not solved with or without the band.
The band bounds xor; it does not fix it.

## 3. Signed (reviewer A, 15:31Z, relayed; reviewer B, 15:33Z, below)

"On 8 fresh seeds, the label_margin_v1 reader with the ratchet band at 4.0 and the per-problem teach cap: solved
the twin task solidly by epoch 360 on 16/16 jobs; kept the composite path on 16/16 without ever clipping; lost
nothing on any retention read (RR2 16/16, RR3 8/8, freeze tail 16/16); on xor, the task it cannot solve, stayed
within the band at every epoch (max|w| 4.0, sum|w| at most 140 against a ceiling of 1,024) and stopped at its
teach cap with the stop named in the report and at boot. The band bounds the unsolvable case; it does not make
it solvable. Not claimed: live use, any problem beyond these fixtures, any contrast between the two arms."

Record note (A): xor's sum |w| still rises from 120 to 140 between epochs 200 and 400. The band caps each
weight; it is the band and the teach cap TOGETHER that bound the total, not the band alone. Next step: the code
lands dormant via PR 23. Live use needs Luan's yes in the restart ask.

### Reviewer B (signed 15:33Z; committed by reviewer B with Luan's 15:51Z yes)

"On 8 fresh seeds (16 jobs per problem, both arms identical), the posed reader under error-gated label teaching
with a weight band at 4.0 solved the twin fixture to the D1 floor by epoch 360 on all 16 jobs and held it through
the freeze and through other problems' teaching (RR2 16/16, zero loss; RR3 8/8). The xor fixture it cannot
separate stayed unsolved, with weights bounded at the band at every epoch (max|w| 4.0, sum|w| at most 140 of
1,024 by epoch 400) and the teach cap stopping it exactly once, by name, across a restart. The band bounds an
unsolvable problem's cost but does not solve it; xor still needs a unit. Fixtures at 256 lines, cloud platform,
unclipped-reader results superseded only for banded binds; not live, not composition."

Record notes (B):
- The band binds where it should: 6 of 8 seeds clipped on L1 and still reached the floor; L3 never clipped
  (max 1.64), so the band costs nothing on problems the reader can solve.
- The old GROWTH test is still "true" on all 16 xor jobs (shown beside, as pinned). Under the band that means
  only that the bounded sum still rises slowly (119.9 at 200, 140.2 at 400), not unbounded growth. A's note
  stands: the band and the teach cap together bound the total.
- Rule plus band, teach cap and freeze tail are now measured together, which is the combination a live posed bind
  must carry. First live use stays Luan's.
