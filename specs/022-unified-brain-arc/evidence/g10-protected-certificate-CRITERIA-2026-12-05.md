# G10 the certificate sees the protection: criteria (2026-12-05, DRAFT r0 for both reviewers; nothing built or run)

UNCERTIFIED draft, not to merge. Precondition (a) of the next piece after amendment 5's screen
(`g10-capacity-screen-result-2026-12-05.md`). Report only; fixture testbed; no board seed; no unit admitted;
nothing here is growth. Any change to the live brain's growth trigger stays the owner's own yes.

## The question

Under `combined`'s protection, is there still a frozen-code weight setting that reads every item of the
slowed problem right? Asked on the screen's same 24 fixture sittings (seeds 7 and 8900, positions 1-12, the
same fork at the same budget), no new seeds.

## What the code allows (read before writing this; see the screen result's code fact)

- With no units, `diagnose` decides CAPACITY by the farkas test on the code's KEYS (structure only; no
  weights enter it), then SEPARABLE by `separating_witness` (free weights, unbounded, from zero), else
  UNRESOLVED. On all 24 sittings the farkas test found nothing (no CAPACITY) and `separating_witness` found a
  setting (SEPARABLE).
- Protection can only enter the weight step. So under protection the verdict can move from SEPARABLE to
  UNRESOLVED, never to CAPACITY: the CAPACITY test is decided before, on structure. Reviewer A's second
  outcome ("CAPACITY under protection") therefore cannot occur as built. Its intent (no frozen-code solution
  is left under the protection) is the UNRESOLVED outcome below, and the criteria say what that means for the
  loop: as built the loop does not grow on UNRESOLVED either.
- The one mechanism that already carries protection into a certificate is `_g9_neuron_mask`, read only by
  `grown_separator` (branch 3: grown units present, plasticity stack OFF). It is per LABEL NEURON (a held
  neuron's teaching variables fixed at 0). `combined`'s protection is per INPUT LINE on every neuron.

## Proposed build (extend one mechanism, P2; for both reviewers to rule before any code)

- `separating_witness` gains bounds from the learner: lines named by ONE learner field are held at the
  learner's current weight on every label neuron; every other line stays free. Field unset (default None,
  as every learner in src today) = today's behaviour byte for byte (a red pins that).
- Which field. Author's proposal: a per-line field beside `_g9_neuron_mask` (`_g9_line_mask`, set only by a
  harness), read by `separating_witness` and, for one rule, by `grown_separator` too (a held line's
  eligibility entries are zeroed there), so both certificate paths read the same protection. The
  alternative (generalise `_g9_neuron_mask` to a neuron-by-line mask) changes the type every current reader
  of the mask sees; the author leans against it. Both reviewers rule.
- What the testbed sets it to, on the fork only: the held lines (`_fixture_held`) and every line that is
  idle on every item of the problem (no word on any of its teach texts; the filler lines among them), since
  `combined` restores idle lines after every deposit and a line idle on every item can never move while this
  problem is taught. Limit, stated: a line active on some items and not held is left free, so the witness
  is still over-permissive about which settings teaching can reach (reachability is not this witness's
  question).
- The engine file `growth/capacity_certificate.py` is changed (default-off read); no call site in the live
  brain sets the field.

## What runs

- The screen's same 24 sittings, rebuilt deterministically (seeds 7 and 8900, positions 1-12, budget 2 x
  fresh, the fork at the budget, bare of the instrument's switches).
- On each fork: the field set as above; one `diagnose(fork, texts, labels)`. Also recorded: the unprotected
  verdict (must equal the screen's, a check), the number of lines held and of lines left free.
- Red: the sitting's learner digest identical before and after (as the screen).

## Outcomes, fixed now

- SEPARABLE UNDER PROTECTION (on at least 21 of the 24 sittings, the 7/8 share this testbed uses): "growth
  as built is the wrong tool for this cost"; the route is a learning-side fix or a separate "grow when slow"
  row (each its own design row and review).
- NOT SEPARABLE UNDER PROTECTION (UNRESOLVED on at least 21 of 24): "under the protection no frozen-code
  setting is left: capacity is missing where the protection holds"; Part 2(b) growth is justified on reused
  words and its design has a target. Stated with it: the loop as built does not grow on UNRESOLVED, so 2(b)
  still needs its own trigger (that design is 2(b)'s, and any live trigger change is the owner's).
- MIXED (neither share met): both counts reported per position; NOT RESOLVED; the positions where the
  protection removes every setting are listed.
- CHECK FAILED: any unprotected verdict differs from the screen's, or any digest differs: the run is
  REFUSED and the record says why.
- Reported beside, deciding nothing: verdict per sitting under and without protection; held and free line
  counts; the LP status where UNRESOLVED.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a verdict change on a sitting. target: the 24
screen sittings. looks: one. spending: none. futility: MIXED reads NOT RESOLVED. cap: 2 seeds, 24 sittings.
