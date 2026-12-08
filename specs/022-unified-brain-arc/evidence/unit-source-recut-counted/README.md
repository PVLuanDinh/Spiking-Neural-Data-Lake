# Unit-source re-cut, counted run, seeds 50190-50197 (2026-12-08)

Pin 89d6019ee (driver head a9c518670 + fix), intents r1 + 9.8-9.15, rerun whole from 02:09Z to ~11:05Z
(the 01:52Z launch is VOID, 9.14). 24 jobs (GROWTH / SHAM / BARE x 8 seeds), 3 at a time, all rc 0. No
VOID-RESUME, no INVALID, no re-run besides the whole rerun. One read with `tests/unit_source_recut_read.py`
at db9426fdf: `READ.json`. Per-job results `SEED-ARM.json`; fsynced rows gzipped in `rows/`; job end
times in `done.txt`. Raw copy at /mnt/project-files/g3/usr-counted-1208/.

Guard label: fixture plants by live identity: the solved set's ii.xor answers are planted on its live
learner and reach c1d as a part answer, so GUARD_OTHERS proves byte-equality of ii.xor's and c1d's
held_out against planted answers; ii.twin's is a learned answer.

## The read (as the script reports it; the reviewers' signed sentence goes here, by their own commit)
- Resume check: all 24 results consistent with their rows. Faults: none. Precondition: all 8 seeds
  licensed CAPACITY at the first checkpoint on every arm (n = 8, bar 6, SHAM bound 2).
- counted_solve: GROWTH 8/8, SHAM 5/8, BARE 0/8.
- Paired sign rule: vs BARE 8 for, 0 against = GROWTH BEATS. vs SHAM 3 for, 0 against = INCONCLUSIVE
  (fewer than 6 discordant pairs).
- SHAM counted 5/8 > 2 (raw SHAM installs 1): no comparative "selective beats random" claim.
- Script reading: INCONCLUSIVE (GROWTH meets the bar and beats BARE; the SHAM comparison is
  inconclusive).
- Installs: GROWTH 8 raw, 8 counted (every ablation robust CAPACITY_IN_BAND), 0 cone-moved, all on night 1
  (82-109 s each). SHAM 1 raw install (50190, counted), 4 learned-only solves (teach phase, epochs 50-100,
  after an admit). BARE 0 installs; every BARE night read CAPACITY_IN_BAND and stopped early at night 2.
  Cone-moved headline row: 0 / 0 / 0. BARE cone-moved rate 0.
- Harm (admits - k*, k* = 1): GROWTH 0 on 6 seeds, 1 on 2 (50191, 50194); SHAM 0 to 3.

## Observations (report only, not part of the reading)
- Every GROWTH seed reached a judged lift (robust jitter) with 1-2 admits; SHAM reached a judged lift on
  7 of 8 seeds, after 1-4 admits.
- Of the 3 SHAM seeds that ended NOT SOLVED: 50191 never lifted in 4 admits (nights CAPACITY_IN_BAND);
  50194 lifted, but its nights refused CONSOLIDATE_SENSITIVE; 50197 lifted, but its nights refused
  CONSOLIDATE_KIND (UNRESOLVED).
- No GROWTH seed solved in the teach phase after its lift; 4 SHAM seeds did. Not explained here.
- One SHAM seed (50196) ended with max |w| 1.747; every other run reached the band (4.0).

## Reviewers' signatures (by pointer; each reviewer wrote its own file)
- Reviewer A signed INCONCLUSIVE, as read: /mnt/project-files/reviews/A-sign-unit-source-counted-1208.md
  (sha256 prefix d163bb30), with its signed sentence and a report-only next-row finding (GROWTH vs SHAM
  certified margin and max |w|).
- Reviewer B signed INCONCLUSIVE, as read: branch claude/project-thread-t7m6uy at 22f01cf2, copy at
  /mnt/project-files/reviews/REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md. B: a learned-route question needs a
  pre-registered learned-only comparison of the two unit sets, not a re-read.
- First live use of the sleep install stays Luan's (CONSOLIDATE_LIVE).

## Dated lines
- 2026-12-08 (learnability look, report-only; g3-learnability-look-1208.md): P was bound without
  `teach_key` (tests/unit_source_recut.py `_bind_p`; 0 of the stored rows carry `cold_v1`), so every teach
  in this record ran on the warm key, which carries what earlier episodes left in the port. On 50193
  GROWTH the teach gate saw only right answers after epoch 32 while the held read stayed wrong on two
  items. The online-learning half above (4 SHAM seeds solved in teaching, 0 GROWTH) is therefore
  confounded by warm-key teaching. The INCONCLUSIVE verdict, the install counts and the signatures
  are unaffected. A cold-key replay (report-only) is the next measurement.
- 2026-12-08 (digest masking, report-only): `state_digest` masks repr addresses with lowercase hex only. All 24
  records ran on x86_64 Linux (lowercase reprs, fully masked), so the night early-stop compares (11 records) and the
  never-used resume compare were on address-free content; no record is void. On Windows the digest is unstable run
  to run, so a Windows resume needs the case-insensitive mask and a red first. Details:
  g3-learnability-look-1208.md, Round 3.
