# D2 line 1: registered harm read of w 0.8125 on f16, r0 draft (2026-12-29)
**Not signed, not run.** It follows `WG-LINE1-LOOK-RESULT-1229.md`, whose scores were seen before this text.
- **Question:** on fresh seeds, does w 0.8125 make the pool worse than w 0.25 at `i.S1C0.f16`?
- **Run:** `wg_line1_look_1229/look.py.txt run i.S1C0.f16 SEED OUT`, unchanged, once a seed, both arms on the same seed and lessons. Pool alone, 256 neurons, no brain, no live home.
- **Seeds:** 24 fresh ones, from the keeper's board line only (the seeds go in here before the run). Spent once started; nothing is repeated.
- **Figure:** held score, w 0.8125 minus w 0.25, paired by seed; one-sided 95% t bound (23 df, 1.714).
- **Words:** HARM = the upper bound is below 0 after 200 lessons AND after 1,600. NOT SHOWN = anything else. VOID = a missing row, or w 0.25 solving fewer than 20 of 24 seeds after 1,600 (96 of 96 before).
- **What follows:** HARM closes the raise of w (P8), with lines 5 and 6 and the heavy-drive read as far as they serve it. NOT SHOWN or VOID: parked to 2027-02-28, no second read before A and B rule. TUNED changes in no case.

## Sample size (P1)
- From the look: -0.159 (SD 0.089) after 200 lessons, -0.030 (SD 0.039) after 1,600. The second one sets the size.
- 24 seeds: power about 0.97 for the seen effect at 1,600 and about 0.55 for half of it. One look, no early stop. False HARM at most 0.05.
- Smallest effect visible with power 0.8: 0.021 at 1,600 lessons.
- Cost: about 15 seconds a seed on one core.
