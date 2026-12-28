# Result of the ext-only twin's harm read, 2026-12-28 (signed by A and B, confirmed by D)

Plan: `TWIN-HARM-PREDATA-1228.md` r1, signed by A and B, code confirmed by C, run at PR 34 adc26bdc9 in one cloud container,
04:26Z to 04:28Z, 4 processes. Seeds 54500-54515, now SPENT. Every seed started once and finished; none was repeated. The
reader ran once; a separate recount gave the same numbers. Rows, start log and output: `twin_harm_rows/`.

**VERDICT: HARM.** On an evened-out stream set to the brain's spread W, at gain 1, the twin with its calibrated constant
99416 is harmful. This is not the brain's own input (D).

| Cells | Twin minus constant 1.0 | Line |
|---|---|---|
| multi, strength evened out, spread W 0.0423, gain 1 | **-1.094 [-1.223, -0.964]**, sd 0.243, all 16 seeds between -1.54 and -0.63 | upper bound below -0.10 |
| control: rank1, gain 1 | +1.058 [+1.019, +1.098] | lower bound above 0 |

Mean memory at W: twin 1.288, constant 1.0 2.382.

**Closing sentence (B).** The twin is worse than constant 1.0 where every tick's strength is nearly even, and better where the
input's strength carries the answer (C4 of the re-test: both streams, all five gains, +0.30 to +2.94).

**Disclosed late: the twin on a brain's own wake stream (D).** D asked for these numbers in the pre-data text and for A and B to
weigh them before the seeds ran. D's note was sent at 04:28:51Z, after all 16 seeds had finished (04:28:28Z by the container's clock), and was read
after the result was open. So they stand here, and A and B decide on the deletion with them in front:
- Four seeds, 256 units (`e1_wake4800_twin.jsonl`, 362-365), twin minus 1.0: +7.96, +3.24, +0.26, -1.09, -1.50 at gains 0.1,
  0.3, 1, 3, 10. At gain 1, 3 of 4 seeds are above zero.
- The powered read on that stream (66 seeds, `D3-A14-DRAFT-1205.md`, WAKE READ RESULT and 17:31Z): +7.99, +3.05, -0.19, -0.76,
  -1.01. So at gain 1 the four seeds' small plus became -0.189 [-0.306, -0.072].
- C and D ruled then that memory on this stream reads the input passing through, not memory: with all recurrence zeroed the
  score rises by 0.57. It is evidence neither of help nor of harm.
- The large plus at low gain comes from the threshold's level, not from adapting (A). In the four-seed file a fixed threshold
  matched to the twin's firing rate does as well: 14.3 and 15.7 at gains 0.1 and 0.3, against 14.1 and 15.9 for the twin.

**Why it loses (C).** The loss belongs to the threshold's level, not to the adapting: in the re-test a fixed threshold at the
twin's mean (5.09) lost as much (1.053 against 2.395).

**It reopens** on real recorded input whose strength carries information, or with another constant. Another constant needs its
own text, which says why that constant and names the plain fixed threshold at the same level as the rival (B).

**What follows (A and B signed with the wake numbers in front of them):** both rules go in one commit, by the full list in section 4 of
`RETEST-2560-PREDATA-1228.md`: the per-tick rule on its repeated null, the twin on this harm (P8 amendment item 4). The restore
refusal in `engine/brain.py` stays. C and D read that commit.
