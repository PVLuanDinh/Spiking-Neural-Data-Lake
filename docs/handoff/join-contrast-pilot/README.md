# Join contrast FEED-only pilot records (dev seeds 9960-9967)

**RE-LABEL (2026-12-06 ~02:00Z; plan reviewers A+B ruling on the G3 finding, PR 23 9df4b061 / design
row 0295aebf; re-label, never delete).** Every certificate reading below is a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10". Sites, from this
branch's code: attempts 2 and 3 diagnosed through `feed_readout._pilot_bind` ->
`CanonicalGrowthAdapter.for_brain`, which binds the certificate to `brain._ixn` (the 52-input chat
learner), and their `certificate_with_units_a` reads `adapter.learner`, the same learner; the A3 screen
(`feed_readout.screen_candidate`) calls `capacity_certificate.diagnose` directly on `owner.brain._ixn`,
so its CAPACITY / SEPARABLE / INELIGIBLE rows, its lift-witness fields and the `screen_pick` result
("c1d", B = ac1d) were read on the chat learner too. Posed teaching teaches the actor's own Part D learner
on its reservoir fork, so none of these readings is a diagnosis of the taught learner. The outcomes do not
change: the pilot was already REFUSED, attempt 4 was killed unread, and the pick drove no counted result.
The jsonl rows are kept as written.

## Attempt 2 (7a507ad, population code = PR 23 dda8fe07, frozen-only licence): disclosed pre-fix pilot, superseded for sizing

Per-seed rows: attempt2-7a507ad.jsonl. Superseded for sizing by reviewers A and B (10:22Z): its populations came from the
frozen-only licence. Kept as a record only.

| seed | A ended | units admitted | batches | certificate with units (report only; chat learner, see RE-LABEL) | expected out-degree +1/-1 |
|---|---|---|---|---|---|
| 9960 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.02 / 7.91 |
| 9961 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.11 / 7.83 |
| 9962 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.06 / 7.88 |
| 9963 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.18 / 7.76 |
| 9964 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.97 / 7.97 |
| 9965 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.12 / 7.82 |
| 9966 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.09 / 7.84 |
| 9967 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.88 / 8.06 |

Reading under the frozen rules (A1): A (ii.twin) was solved on 0 of 8 seeds, fewer than half, so the contrast is
REFUSED as unreadable on the posed path ("no grown population"). It is NOT a null for the join and writes no
NULL-RECORD. No B read and no A guard read exist (the driver returns before them). No admission happened on any seed:
the frozen 52-rank code already reads SEPARABLE on ii.twin, so the loop never licensed growth and ended
LEARNING_RULE_DEFICIT. This matches the earlier PR 23 finding: the canonical learner with its plasticity stack does
not learn ii.twin in 400 epochs. The frozen-only licence disclosure was moot here (zero admissions). Wall time is
about 9.5 min per seed, 4 in parallel.

## Attempt 3 (a0fe9fe, population build = PR 23 9e00246c, frozen + grown segment licence): the sizing pilot

Per-seed rows: attempt3-a0fe9fe.jsonl. Every seed 9960-9967: A (ii.twin) ended **LEARNING_RULE_DEFICIT**, 0 units
admitted, 0 admission batches, certificate with units SEPARABLE, no void units, no feed-structure exclusion. Wall time
is 516-556 s per seed.

Reading under the frozen rules (A1, re-dated plan): A was solved on 0 of 8 seeds, fewer than half, so the contrast
is **REFUSED as unreadable on the posed path ("no grown population")**. It is not a null for the join: no
NULL-RECORD, no B read, no A guard read. No sizing is possible: solve rate 0, so 0 x 64 deciding seeds cannot cover
any P1 target. The deciding seeds 772000-772063 are not spent. Under A1, V-A goes back to the debate: another A, or a
learner setting the pilot shows solvable.

Why, from the labels (not a result): the frozen 52-rank code already separates ii.twin, so neither licence (frozen-only
or frozen + grown) ever admits a unit, while the canonical learner with its plasticity stack does not learn ii.twin
within the schedule (as on dev seed 9000 in PR 23). The contrast needs a problem A that growth actually solves on
the posed path.

## Certificate-only screen (A3 r2, run once at 705bc9a, 2026-12-05 ~11:05Z)

Per-row file: screen-705bc9a.jsonl (32 rows: 4 candidates x 9960-9967; each a fresh throwaway home, no teaching, no
growth, no read). It took 38 s, 4 in parallel.

| candidate | 9960-9967 kinds | lift witness | note |
|---|---|---|---|
| c1d | CAPACITY x 8 | yes x 8 (path "rational") | **picked** |
| i.S0C1 | INELIGIBLE x 8 | - | the adapter's item checks fail (reason in rows) |
| ac1d | SEPARABLE x 8 | - | report only; it is c1d's B |
| aii | SEPARABLE x 8 | - | report only |

Pick (`screen_pick`): **("c1d", port_control_owed=False)**. B by the rule is **ac1d**, screened above: SEPARABLE on all
eight (report only; the band rule on attempt 4 is B's test). i.S0C1 never reached the certificate: with
history=False its probe texts are not a complete distinct item set (the delayed cue rides on earlier turns), so it is
an ineligible row, not a contradiction in the problem. Nothing else ran; attempt 4 waits on G3's adapter commit
(accepts c1d and S0C1) read by reviewers A and B.

## Attempt 4 (21b526d, population build PR 23 6213f824, A = c1d, B = ac1d): STOPPED by the cloud runner, no result

Launched 2026-12-05 11:06Z on 9960-9967, 4 in parallel, each in a fresh throwaway home. At 13:06Z the cloud session's
background-command limit (2 h, the maximum allowed) killed the batch. The first wave (9960-9963) was still running at
full CPU, its lakes growing (about 8.5 MB each). The second wave (9964-9967) never started. No seed wrote a result
file. Nothing was read or opened: no solve state, unit count, B accuracy or guard. Under the one-attempt cap (A3 r2
item 6) this attempt is aborted by infrastructure, not failed. Whether it counts as the one attempt, and where a
re-run may execute (a host without a 2 h limit), is for reviewers C and D.

Cost seen: attempts 2-3 (no growth) took about 9 min per seed. c1d grows, and a seed takes more than 2 h, so at 4 in
parallel the eight seeds need more than 4 h of wall time.

### Ruling on attempt 4 (reviewers C and D, relayed 16:45Z) and the pilot's sizing purpose CLOSED (dated 2026-12-05)

- **Attempt 4 does NOT count as the one attempt.** It was killed by infrastructure, with nothing written or read. Its
  four throwaway homes (/tmp/selfcheck_home_*, about 9.7 MB each, last written 13:06Z) and its four empty log files
  were discarded unread at about 16:50Z, logged here.
- **The pilot's sizing purpose is CLOSED.** The FEED-only pilot's sizing and band outputs had one consumer: the JOIN vs
  FEED contrast on c1d. Under the C+D decision of 11:33Z that contrast is not run on one-turn posed problems. So the
  8-seed pilot is not re-run, and no sizing, band or deciding-block read follows from it. 772000-772063 stay unspent.
- **Finding for G9's budget, by name:** one c1d seed on the posed path (stack on, population build 6213f824, 400
  epochs, B taught after) costs **more than 2 hours** of one core in the cloud. Attempts 2-3, where nothing grew,
  cost about 9 minutes per seed.

## G9 dev check: does posed-path growth form a population that solves c1d? (for a device thread)

What remains is one fact that G9 and G10 need. It runs under G9's name on Luan's machine, under the heavy-run lock,
with no sizing. Seeds **9960 and 9961** run first. 9962-9963 run only if the G9 owners ask for a rate.

Pinned build: PR 31 branch `claude/project-thread-a4e6s9` at **21b526d**. Population build = PR 23 **6213f824**
(growth_loop.py byte-identical; capacity_certificate.py, grown_feed.py and placement.py identical there).

Invocation, one process per seed, from the repo root at 21b526d with the project venv. Every seed gets its own
throwaway home: the driver calls `home.throwaway_home()` itself, so never point it at the live home.

```
git checkout 21b526d
set OMP_NUM_THREADS=1   (bash: export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1)
python -c "import json,sys,time; from snn_data_lake.growth import feed_readout as fr; from snn_data_lake.readout.taught_problems import PROBLEMS; s=int(sys.argv[1]); t=time.time(); o=fr.run_feed_pilot_seed(s, feed_column=fr.join_law_feed_column, return_rows=fr.zero_return_rows, problem_a=PROBLEMS['c1d'], problem_b=PROBLEMS['ac1d']); o['wall_s']=round(time.time()-t,1); o['commit']='21b526d'; open(f'g9-c1d-{s}.json','w').write(json.dumps(o, default=str, sort_keys=True))" 9960
```

Repeat with 9961. Expected output: one file per seed, `g9-c1d-<seed>.json`. It holds one JSON object:
- `seed`, `commit`, `wall_s`;
- `solved_a` and `state_a`: A = c1d's terminal state, e.g. SOLVED / LEARNING_RULE_DEFICIT / UNRESOLVED / paused;
- `units_a` and `admission_batches_a`: the population size and its batches;
- `certificate_with_units_a`: report only;
- `expected_out_degree`, `targets_per_unit`, `void_units`, `void_for_feed`, `feed_records`: the A2 feed law;
- only when A is solved: `b_future_by_budget` and `a_future` (B = ac1d held-out accuracy per grid budget, and A's
  held-out accuracy).

A structure refusal returns `{"seed", "excluded": "feed_structure", "reason"}`.

Report for G9: per seed, the solve state, units admitted and wall time. **No sizing** is read, and the B fields are
recorded but carry no claim (the contrast they served is closed). Wall time: expect more than 2 h per seed.
Commit the files under docs/handoff/join-contrast-pilot/ on PR 31, or report them to the coordinator.
