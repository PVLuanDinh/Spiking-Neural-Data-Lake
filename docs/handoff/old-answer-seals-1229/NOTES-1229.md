# The night's look at sealed recipes: what was built, 2026-12-29

Text: old-answers-AMENDMENT-1227.md section 6 (signed by A and B). `night_practice(..., seals=True)`, off by default, throwaway homes only,
gone by 2027-02-28 unless a list run uses it. **No test has run** (Luan, 01:41Z: "Skip tests for now until 9PM" = 03:00Z).

**What a night does.** For each solved problem it works out the seal of its recipe. Where the seal is another one than when the problem was
last asked (or it never was), the problem's saved texts are asked again, learning off, by the same read the pose of a later problem makes
(`held_items`). Two of the others are asked at random. Then the night goes on to its problem. One small lake record keeps seal and answers.

**For the reviewers to accept or change**
1. **A and B: the seal stands around `held_digest`, not inside it.** The text says "extend `held_digest` ... no second digest". Put inside it, the
   source version would make every solve record and every carrier read as "moved" after each landing (`relearn_posed`, `held_digest_check`
   and the solve snapshots compare it across versions). So `answer_seal` = `held_digest` + the reader's code + source version + `platform_key` + the
   parts' seals. `held_digest`'s own form and the `held_out.v1` rows stay as they are.
2. **C and D: the list of files** (the text gives it to you): `_source_receipt`'s twelve and `SEAL_FILES`' thirteen (seven of them named by E), in posed_problem.py. They are read
   once, when the practice is made as the process starts, so a pull under a running brain isn't taken as asked (E). Not in it: engine/brain.py
   and growth/growth_loop.py. They call the reads and hold none of the arithmetic, and nearly every landing touches them.
3. **What a lost answer does:** practice stops by name (`OLD_ANSWERS_LOST`), as at other faults, and nothing is repaired. The next problem's pose
   refuses such a brain anyway. `OLD_ANSWERS_SEAL` = other answers under the same seal: the seal then misses something.
   A problem that moved or lost an answer under its seal is marked in the record and asked every night until its answers agree or its seal changes (B).
4. "A few at random" is two problems (`SEAL_SPOT`), a builder's figure. With 20 solved problems each comes about every ten nights.
5. A solved problem without a solve record isn't asked: nothing says what it had right. The record and `state()` name it (B).
6. A night that learns a lost problem again (`relearn=True`) does nothing else, so it doesn't look either.

Cost, not measured: a night after a join or a landing asks everything, about one exam's time per solved problem. In pieces the brain lives on between texts.
On a night that teaches something new the look comes on top, because the pose of the new problem asks every solved one anyway. It is of use on
nights that teach nothing, and later with the limited check.

A (02:28Z) and B (02:25Z), Dec 29: points 1, 3, 4, 5, 6 accepted with the two changes marked (B). **Dated line for section 6 of the amendment, 2026-12-29:** `held_digest` and
`held_out.v1` keep their form; the seal stands around them. (The signed file itself is never edited.)
Owed: tests/test_old_answer_seals.py, then the night-practice, shared-home and combined-skill files; a red with one planted change per file kind.
