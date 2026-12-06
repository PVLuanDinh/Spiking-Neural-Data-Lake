# G10 capacity family, why-not-learned look N-B: RESULT (2026-12-06; SIGNED by A+B 08:28Z with one correction, folded: box contact 29 of 42)

**Label: "why-not-learned look N-B, arm path, not positive control B, not engine binding; cell `a`, unprotected;
fixture seeds".** REPORT ONLY. UNCERTIFIED. Criteria r1 (PR 28 c5859a18, seed claim aaef11ed). Build PR 44
c3c461e5 (`g10_why_not_learned.py` blob 7ccadbc0dcc06fbb4a72f02db6526561e54d56aa). Nothing here goes to Luan
before A+B sign.

## Run (once)

- 2026-12-06 07:34-08:20Z on PR 44 c3c461e5, one process per seed:
  `python -m snn_data_lake.instruments.g10_why_not_learned nb 9922 rows-9922.jsonl` (w0, ended 08:08Z) and
  `... nb 9923 rows-9923.jsonl` (w1, ended 08:20Z). Board line SEEDS.md 109. Seeds 9922/9923 now SPENT.
- 64 runs (32 per world: every served cap4r + cap4 id), TARGETED, cell `a`. No crash, no NOT READ row.
- Rows: g10-capacity-why-not-learned-nb/rows-9922.jsonl (sha256 8a5dd6c2cbf701d4f03726d8ffb62125c66fe1fe3270d25f6c671a37b0cc24a9),
  rows-9923.jsonl (sha256 d9d8a2ea48695565f2de512a8cdc31c37e2151ef2ef609eb707128587b241c79), reading.json (all
  counts below, plus every lifting unit's out trajectory; sha256 062689dc2c700a8c9a5e9deae3c8df09970732fb1c89bc95fc2426b5755eed55 after the 08:28Z fix; was f5bbf1c1).
  reading.json was made by a throwaway script kept outside the repo (P4c: no .py under specs/); every number in
  it is a count over the rows, and a re-run of the script gives the same bytes. The rows were left out of the
  first push (45827451) by mistake and added in the fold commit.

## Read integrity [A2]

- 562 reads (220 admission, 342 attempt-end), all on a detached copy. Cascade digest unchanged on all 562;
  `stack_stale` False on all 342 attempt-end reads. **Refused reads: 0.**

## The loop's path on the merged tree

| | w0 (9922) | w1 (9923) | pooled |
|---|---|---|---|
| runs | 32 | 32 | 64 |
| runs where a lift appears | 23 | 19 | **42** |
| first lift at admission index (0-based) 0/1/2/3/4 | 6/12/1/2/2 | 2/4/4/8/1 | 8/16/5/10/3 |
| lift appears at the run's LAST admission | 23 of 23 | 19 of 19 | **42 of 42** |
| growth continues after the lift | 0 | 0 | **0** |
| runs that solve after a lift | 2 | 0 | **2** |
| first form: latency / firing set / same admission | 21/0/2 | 18/0/1 | 39/0/3 |
| lifting units / later-lifting units | 28 / 0 | 22 / 0 | 50 / 0 |
| stop: A_MAX idle (all lift runs that do not solve) | 21 | 19 | 40 |
| stop: solved | 2 | 0 | 2 |
| stop: budget spent (no lift, 5 admissions, 45 units) | 9 | 13 | 22 |

- Units at run end: lift runs 9-45 (9 x the admission count), no-lift runs 45 every time.
- Certificate at the admissions: all 178 admissions before a lift read CAPACITY; **all 42 lift admissions read
  SEPARABLE** with the label "a separator exists in the stack-ON reachable superset, not reached". **Box
  contact on 29 of 42** (19 of 19 on w1; 10 of 23 on w0; the other 13, all w0, have no box contact). **Box
  qualifier on the 29: SEPARABLE only with box-sized values: deficit not shown until band_margin.** On the 13
  the margin is still capped and its size is not read. (A+B correction 08:28Z: the first draft and reading.json
  said all 42; the throwaway script counted every non-None box_contact value, including False, as contact.
  Script fixed, reading.json regenerated.)
- So on the merged tree the lift admission no longer reads UNRESOLVED (the baseline's stack-ON refusal); it reads
  SEPARABLE, the loop admits nothing more, and the run idles to A_MAX. The path differs; where growth stops does
  not.
- **Finding (A+B): the growth loop now stops on a SEPARABLE read that has no band on grown outputs** (box contact
  on 29 of 42). Grown outputs are free up to the LP box, so the stop rests on a separator the learner may not be
  able to reach; the learner already had max |grown out| above w_max 4.0 at 41 of 42 lift admissions. **Owed
  design row:** the loop's stop decision keys on band_margin (an in-band read), not on any box SEPARABLE. No
  claim of this look that the separator is out of reach.
- Attempt-end reads after the lift: 164 SEPARABLE (112 with box contact, 52 without); w_max 4.0 on every one.
  No margin size is read (band_margin precondition). The row field `state` reads LEARNING_RULE_DEFICIT on those
  runs; that is the instrument's state name, not a claim of this look.
- The 2 solves (w0 cap4r i40, i170) have 18 units, lifts at the same admission in both forms (3 and 4 lifting
  units), max |grown out| 27.4 and 26.5 at run end.

## Lift runs that do not solve (40 runs, 43 lifting units): descriptive only

- **Out weights grow over the attempts:** each lifting unit is read at 4 attempt ends (all after its admission).
  Its max |out| rises from the first to the last read on 39 of 43, falls on 3, stays flat on 1. The rise is
  steady (e.g. 9.6 -> 21.3 -> 36.0 -> 51.8). Run-end max |out| of a lifting unit: min 0.01, median 37.1, max 61.5;
  37 of 43 above w_max 4.0. The growth sits on two labels' rows together (both rise).
- **Share of the margin at run end [A1], raw numbers first:** on every one of the 43, the unit's raw contribution
  is positive on the two items of one answer and negative on the two items of the other (sign pattern over
  items 0-3: `+--+` 25, `-++-` 17, `+0-+` 1). The magnitudes are nearly equal: on 42 of 43 the four |raw| values
  are {0.882, 0.882, 0.882, 1.0} or {0.882, 1.0, 1.0, 1.0} times the largest (the 43rd has one zero). Raw values
  run up to +/-45.4 drive units; total margins from -0.62 to +45.6. Shares (not bounded): median 0.13, range
  -190 to +512, blowing up near zero margins as A1 warns; 54 of 160 item reads are "n/a" (item read wrong).
- Items read right at the last read of the run: 3 of 4 on 20 runs, 2 of 4 on 17, 4 of 4 on 3 (those 3 not
  counted solved by the loop's rule; their last epoch reads right, the ones before do not).
- Plain reading (descriptive, no threshold, no "why"): at run end each lifting unit acts close to an answer bias.
  It pushes one answer up on both of that answer's items and down on the other answer's items.
- **Mechanism, named descriptively (B's fold 2):** 0.882 = exp(-1/8) to three places, i.e. one latency step at
  tau 8 (the learner's PSP tau, `InteractionLearner` default 8.0). So each lifting unit fires on all four items,
  and its only item-specific content is a ~12% timing difference on one or three items. A separator built on a
  12% contrast needs large output weights, which fits the box contact (29 of 42) and the 39 of 43 rising weights.
  **Prediction for band_margin, not a finding:** with outputs bounded by w_max, these runs read negative in-band
  margins. Why the rule puts the weight where it does is not read (later look, after band_margin).

## max |grown out| against w_max (4.0)

- Run end, all 64 runs: min 10.1, median 35.1, max 90.0; **64 of 64 above w_max**. Lift runs that do not solve:
  median 52.0.
- Attempt ends: 311 of 342 above w_max (min 2.0, median 15.9, max 90.0).

## Baseline beside (context only, NOT pooled; dd835f59, seeds 9920/9921 SPENT, other draws)

- TARGETED: lift in 51 of 64; 3 solved; growth stopped at the lift (CAPACITY -> UNRESOLVED -> A_MAX idle); run-end
  max |grown out| min 11.4, median 30.4, max 72.2, 64 of 64 above w_max.
- N-B: lift in 42 of 64; 2 solved; growth stopped at the lift (CAPACITY -> SEPARABLE, box contact on 29 of 42 -> A_MAX
  idle); run-end max |grown out| min 10.1, median 35.1, max 90.0, 64 of 64 above w_max.

## Label (signed by A+B 08:28Z, B's wording)

**PATH CHANGED, STOP UNCHANGED (now on a SEPARABLE read with no band on grown outputs; box contact on 29 of
42):** on the merged tree the certificate reads the lift admission as SEPARABLE instead of refusing, and growth still stops there on 42 of 42, on a
separator the learner may not reach; the rule then grows the
lifting units' out weights on 39 of 43 to a near-mirror answer bias, and 2 of 42 lift runs solve.

## May not say

- Any margin size, "deficit", "too small", or "the rule cannot" (band_margin precondition; box contact).
- Why the rule makes a bias of the lifting unit; fragility; anything about `combined`, the engine, the chat
  learner, PC-B or the judged rung. Nothing pooled with the baseline.

## Platform

- Platform key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; numpy 2.5.5 / scipy 1.18.1 with
  scipy-openblas 0.3.34.237.2; native module sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601.
- The lifts are one-step latencies and are platform-exposed (see the baseline note); the certificate LP margin
  is capped, so the SEPARABLE labels would not move with an LP difference.
