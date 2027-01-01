# The never-forget check covers how a neuron is heard: DESIGN r3

Dec 28, 2026. For reviewers A and B. Both signed r1 with the lines marked (A) and (B), which are in. Owed by section 5 of the signed text `two-answers-group-DESIGN-1227.md` (by 2027-02-28).
No counted run follows from this text and no seed is claimed. Tests use hand-placed units on throwaway homes.

## 1. What was wrong
`held_digest` stands for "everything a held read's answer depends on". It hashed the units, the feed, the reader and the
reservoir, but not the two things the population keeps beside the units: the **pulse** (`equal_pulse`: a unit that fired
delivers 1, not a fading value) and the **scope** (`scopes`: which problems hear the unit).

Reproduced (`tests/test_held_digest_pulse.py`, red on the old code): three hand-placed units under the equal pulse, saved and
restored. The restored problem has no pulse. The drives of its held read differ, and in a separate look all 4 of its 4 answers
did. The digest was the same. A lost scope does the same.

**Who is hit.** Units placed by hand on a problem with a population of its own. Born units get both back from their birth rows,
a shared population saves both, and `pairs.v1` states its pulse in the form.

**What was already right.** The other seal, `held_out.v1`, records answers and drives. A lost pulse moves it, where a unit
fires on one of its texts (tested). It does not change here.

## 2. The change (`readout/posed_problem.py` only)
- `held_digest` also hashes, for each unit there is, whether it has the pulse and which scope. Numbers of units that are gone
  don't count, so a retire followed by a rebuild is no false alarm.
- The digest now begins with its form: `v2:` and the 64 characters.
- `held_digest_check(actor, stored)` judges a stored digest with the words `held_out_check` already uses:

| Stored seal | Everything it covers is the same | Something differs |
| --- | --- | --- |
| `v2:` | held | moved |
| old, no form in front | **unread** | moved |
| a form this build doesn't know | unread | unread |

**Why "unread" for an old seal.** It holds no trace of the pulse, so nobody can tell from it whether a pulse was lost since. "Held"
would be the silent pass, "moved" the false alarm.

**What "unread" leads to (A).** It is never counted as held. The problem is asked again. All answers right: a new seal is
written. Any answer wrong: no new seal, and it is reported as moved. Otherwise a wrong problem would stay "unread" for ever
and look harmless.

**The old form ends (A).** `held_digest(old=True)` is removed once no home with an old seal has to be opened. Looked at by
2027-02-28, by the architecture thread.

## 3. Brains saved before
- They open as before. No row or saved state changes, and no reader of a row asks for 64 characters (they ask for a text).
- A solve row on the lake keeps its old digests (tested over a restart: both parts read "unread", their `held_out.v1` records
  "held"). An older build opens rows with the new form too, by the same rule.
- No code in the engine compares a digest from the lake today, but one: the practice list of the web lookup (off, not on main)
  compares the group's digest with the one on an old answer. After this change each such answer is worked out again once.
  That is harmless, and we leave that code alone.
- An older build knows no form mark. Where it compares a `v2:` digest with its own, it finds them different. That is the safe
  direction (F).
- `part_reads` on a lesson's row keeps the first 16 characters of a part's digest: now `v2:` and 13 characters. Nobody compares
  them. Such a short piece can't be judged by `held_digest_check` and is never compared across builds (A).
- `composite_held_digest` (`engine/brain.py`), the digest over a group's and its parts' digests, changes with this too and has
  no form in front. It is never stored: only tests call it. Whoever stores it first gives it a form mark (B).
- A run that is stopped and goes on under a newer build must not compare the two forms with `==`. Runs are pinned to one
  commit, so none does.

## 4. Limits
- It notices. It doesn't give the pulse back: hand-placed units still lose it at a restart, unless their form states it.
- The check has no caller in the engine yet, like `held_out_check`. The first is meant to be the nightly look of the signed
  old-answers text (section 6), which must use `held_digest_check` and not `==`.
- Not covered: the problem's bound description (`factory`). It is saved whole and the restore compares units and feed with it.

## 5. Questions to A and B (both: yes to all three)
1. Is "unread" right for every old seal that otherwise agrees, also where the pulse can't have been lost (born units)?
2. The scope is beyond what was asked. We put it in because a second change of form would make every seal unread again. Yes?
3. Is one more working out of old web answers acceptable, instead of touching that code?
