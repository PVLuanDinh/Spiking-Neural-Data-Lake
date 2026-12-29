# G3 for G10 N40: rate lever across the port join, and B7 retention read (2026-12-15)

Asks (G10 via coordinator 16:50Z; docs PR 92 51d28fcf4 sec 29, N40.5-N40.6). A+B joint ruling (Opus lenses,
read-only, at cf7cdd8b0), under Luan's standing rule. Nothing measured.

## 1. Rate lever: BUILD WITH CONDITIONS
Found: the shared return port deposits at the population factory's rule lr (grown_code.py apply :666, :711,
:762), i.e. the FOUNDER's rate (generation 0); each actor's reader uses its own stamped reader_lr
(set_reader_rate). Dropping lr from the join's rule compare breaks no mechanism; making the port follow the
actor's rate would expose earlier solved ids' shared rows (P4b). Design:
1. `_join` compares the rule apart from lr; a_plus, a_minus, tau_*, tau_e, signs, wiring, vocabulary exact.
2. A differing lr is accepted only when the joining factory carries a stamped `reader_lr` (READER_LR_SOURCE);
   unstamped = full equality.
3. The population rule is immutable: the port rate stays the founder's, disclosed as fixed, not a lever.
4. `reader_witness` adds `port_rule_lr` beside `examinee_reader_lr` (recorded per generation).
5. Condition (i) to G10 becomes an explicit refusal: the sitting's bound reader rate equals that generation's
   TRAIN bind reader_lr, and port_rule_lr equals the founder's; both on the receipt.
6. Ruling text: "a rate change is not a new rule; the rate lever is the reader's rate; the return port's rate
   is fixed."
Reds: lr-only differ + stamp accepted / other field refused / unstamped refused; post-join deposit at founder
lr; population factory digest unchanged by the join; restore with mixed stamped rates; fork after a rate
change; sitting rate != generation TRAIN rate refused; P4b: kept rate change then a TRAIN admit with teaching
leaves earlier solved ids' held items intact.

## 2. B7 retention read: BUILD WITH CONDITIONS (sound under P4b only while the commit read binds)
Found: `_guard_retention` (grower.py ~1937-2050) is installed whenever `held` is non-empty and refuses a
trial that flips any baseline-right held item; assert_silent=False turns off only `_backstop`. The shared-admit
judge reads every SOLVED non-served actor (TRAIN binds are not scorer_v1). "On a Brain a held pose without the
assertion is refused" is docstring only (grower.py ~1212). UNCONFIRMED: the door's gate-10 `held_silence` may
already refuse unscoped TRAIN units that may fire on a solved sharing actor's texts (then B7 alone does not
unblock carry) - pinned by a red before any ruling on carry.
Lost without the assertion: the structural guarantee that new units add no cold drive on earlier ids' texts;
retention becomes behavioural (margin erosion, held_out drift after admit not caught by the grower read;
baseline-wrong items unprotected).
Design: named mode `retention_read_v1` (Held assert_silent=False via as_held); allowed only on port TRAIN poses
on a non-live home, refused elsewhere (the docstring line becomes code); held = earlier SOLVED TRAIN ids with
report= and a solve snapshot each; binding guards `_guard_retention` at every commit + the shared-admit judge at
every admit. Label "retention guard ON, read-only (B7 retention_read_v1: no silence assertion; solved ids
only)"; unsolved earlier ids disclosed unprotected.
Reds: mode refused off port TRAIN / on live home; a unit firing on an earlier id's text writes no backstop row
but a trial flipping a baseline-right item is refused, state byte-equal; after_attempt not None with a solved
predecessor; baseline = recorded snapshot across restart/re-pose; judge's `judged` includes earlier solved TRAIN
ids and a staged loss refuses; gate-10 on unscoped TRAIN units pinned; label on every cap4d row.

## 1 as built (A+B as-built lens: A pass with disclosures, B pass; re-pin SIGNED)
Reds' intents cb139d449; build = RATE_LEVER_EXEMPT ("lr",) + `_rule_matches` in `PosedActor._join` (exempt only
when the JOINING factory carries a stamped reader_lr); the population rule is never rewritten (`_join` writes
only targets/births/attachments/new sources+signs; `population_prefix_holds` pins the rule on shared admits).
Re-pin (signed): tests/test_g3_n39_unitless_join.py R3-rate "mismatched reader_lr refused" -> "a stamped rate
differing from TRAIN's joins with the port rate fixed". Exact-dict re-pin in test_g3_served_sitting (receipt
adds `port_rule_lr`). Mutants: always-exempt, rewrite pop lr, exempt a_plus killed; receipt-uses-reader-lr
killed by the stub receipt red (0.37 vs 0.02). Disclosures:
- Condition (i) is enforced by the G10 DRIVER, not the examinee (the copy holds every generation's TRAIN actors;
  READER_LR_SOURCE already ties the sitting's stamp to the examinee's settings rate). OWED TO G10: refuse when
  receipt `examinee_reader_lr` != the `readout.learning_rate` generation g trained under, or `port_rule_lr` !=
  generation 0's recorded `port_rule_lr`. No such driver code exists yet.
- Design item 4 deviation: `port_rule_lr` is in `served_receipt_fields`, not `reader_witness` (keeps the N37
  pin); None when the actor has no port.
- Owed: a fork red after a rate change (before G10's first fork selection with a rate setting); the P4b red
  (kept rate then TRAIN admit with teaching) ships with B7, not the lever (the lever adds no shared-row
  exposure: rows still deposit at the founder's rate).
