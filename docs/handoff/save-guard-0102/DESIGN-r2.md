# A damaged answer never replaces the good one in a save: design r2

2027-01-01, thread "Connect all built engine parts", after A's yes (23:47Z) and B's yes (23:46Z) to r1 (e3e4ab960613), with B's four changes [B1-B4] and A's three [A1-A3]. Read on batch 32, 9b4c30470. This is the text that gets built.
Why: planted-0101/RESTART-0101.md (d1d1ca9864bf): a clean stop saves damaged answer weights, and the next start takes them without a word.

## 1. What may move a solved problem's answer weights
From the code: `correct`, `correct_rule`, `correct_rule_undo`, and `relearn` (which makes the actor anew). A teach is refused (G9_SOLVED_FROZEN), and so is the night's
install (CONSOLIDATE_SOLVED). A `*_held` row, a reservoir join, a leave and a births' row change no answer weight.
**Measured:** every save of 29 test files was watched (all pass). Results, over 726 saves that held a solved problem seen in the save before:

| digest | moved on healthy days |
|---|---|
| `state_mark` (B's first wording) | **305 times**: it holds the shared return weights, which grow with every problem. A was right; it can't be used |
| **`_learner_mark`** (the learner's whole snapshot) | **0** (1 entry was my probe mixing two brains) |
| `reader_weights_digest` (the answer weights alone) | 0. 14 entries: 7 are damage that a test planted on purpose, 2 are a `correct_rule` row, 5 were my probe mixing two brains in `test_g3_shared_home` (repaired probe, run again with `test_set_aside`: none) |

**[A1] The guard compares the whole learner**, what `_learner_mark` covers. The ridge reader vrls160 answers from `_vrls`, which the weights' digest doesn't see: with `_vrls["w"]` turned
around the answer changed and that digest did not. The same content is hashed as raw bytes of its numbers, not as JSON text; every bit, type and key counts. No vrls160 problem was in a save the probe watched, so test 1 runs on one too.

The probe and its rows: probe/ beside this file. Not watched: the rest of the suite, and the living brain. The build runs every posed test with the guard on.

## 2. The guard, at the save (`Brain._flush_interaction_learner`, under its lock)
- The brain keeps one digest per solved problem, in memory: taken at the start, right after the solve, and again right after each of the four acts above [A1].
  **[B1]** No act gets an extra save. Damage between an act and the next save finds a last save without the kept digest: learning closes, and the next start takes that save and does the act again from the journal.
- Before each save the live digests are compared. Equal for all: today's save, byte for byte.
- One differs: **its learner is put back from the last save, in the live brain**, its digest is checked against the kept one, and then the save runs as always. Everything else that
  the brain learned is saved. The fault is named, `ANSWERS_PUT_BACK`, in `state()`, in the log, and in a small saved state of its own, `answers_put_back.json` **[A2]**:
  no new row in the posed journal, whose reader (a receipt file) refuses unknown ones. **[B3]** It holds both digests, how many numbers moved and the largest change.
- **[B2]** After the first time night practice stops until the next start. The same problem a second time in one run closes learning.
- The last save doesn't have the kept digest either: nothing is overwritten. Learning closes by the latch that exists (`_r2_close`), and the last save stays.

Putting the learner back in the live brain first is allowed (A and B, question 1).

## 3. What the guard doesn't see
Damaged grown units, pool or return weights; damage from before the first digest; a wrong act that came with a row. For these:
- **A kept save.** Every eighth night `home._prune_state_history` drops every save but the newest, so looking back reaches eight nights at most. New: after a night's look that found every
  answer (`seals=True`), the brain saves and writes a small record with that save's number. The clean-up never drops the save that this record names. One extra save on disk,
  4.5 MB with three problems. No second copy is written.
- **The way back.** When answers are lost, the kept save is opened beside the brain, never in it, and the problem's saved texts are asked there. **[A3]** Its pool is built fresh from the seed and the joins (`reservoir_pool.json`), never the running one. **[B4]** `set_aside` asks, which
  the owner's line calls between two ticks; no tick and no night does. Its memory is measured on the 25-rules brain; if it is large, a program of its own asks, after a stop, from a copy. So the night's fault doesn't
  hold the result; the answer to `set_aside` does: "the save of night N still has every answer" or "it lost them too". Bringing it back is bringing back the whole home, because units and pool are shared; that is the PC session's step, from a copy, after Luan read what
  would be lost (B, Dec 29).
- **`set_aside`** of a problem that lost answers while live is refused (`ASIDE_KEPT_SAVE`) while the kept save still has its answers. **[A3]** A text corrected since is named, and the kept save still counts as whole.
  Where no kept save exists, or it is from before this problem's solve, today's rule stays and the row says so: else such a problem could never be set aside. A problem refused at a start, and a group that broke by itself, keep today's rule.

## 4. Tests that must be red first
1. Damage at three moments (A): before the night; after its question; right before the stop. Each: clean stop, start, all answers right, the fault named. Also on a vrls160 problem, with the damage in `_vrls["w"]` [A1]. Red today.
2. A correction, a corrected rule, its undo, a relearn: save, start, the new answers stay. And damage right after a correction, before any save: learning closes, and the next start has the corrected answers [B1].
3. Another problem's lessons of the same day are in the save that put one back (B).
4. A healthy home: saves byte for byte as without the guard.
5. The last save is damaged too: learning closes, the file isn't overwritten.
6. Eight nights later the kept save is still in the file, and a second kept save lets the first one go.
7. A unit's weight turned around: the night names it, the try finds the kept save whole, `set_aside` is refused; with the kept save damaged too it is allowed. With none, or one from before the solve: allowed, and the row says so [A3].
8. The same problem put back twice in one run closes learning; after the first time no night practises until the next start [B2].
9. The full-size run of today again, once: without the owner's line, the answers are right after a normal stop. With it the guard's time on the 25-rules brain.

## 5. Cost
The save already makes every learner's snapshot, so the guard only hashes it. Measured: 3 ms for a vrls160 reader with 256 lines, 8 ms with 355 (JSON text: 36 and 67 ms). That is 0.6 to 1.7 s at 200 such problems. The
run of test 9 measures it in a real save.
In memory 64 bytes a problem. The one extra save is the kept one, after a clean look.

## 6. Limits
It protects what was right at the last save. It doesn't find out what does the damage. A wrong weight that comes with a row is the act's own check. It is no evidence on forgetting by learning. The chat's own learner isn't covered [B].

## 7. How it lands
engine/brain.py, substrate/home.py (the clean-up) and one call in instruments/shared_home.py (after the clean look). None is a receipt file, so no saved problem refuses. `set_aside` gets its check in brain.py. Draft pull request on batch 32, seat in the first batch after 33, by 2027-03-31;
read by E and F, then C and D. On for every home, no switch (A and B, question 2).
The living brain has no taught problem, so nothing changes there. No live night before it is in.
