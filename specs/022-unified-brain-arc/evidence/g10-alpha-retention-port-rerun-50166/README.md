# G10 (a) retention re-run on the port Brain, seeds 50166-50173 (read once, 2026-12-07 ~07:57Z)

Driver tests/alpha_retention_port.py 405575eb (unchanged). A container restart at ~07:25Z cut the run after
9 of 16 jobs. The resume (tests/alpha_retention_port_resume.py ed51adbf, A+B 07:49Z) first re-ran 50166 i.S0C0,
which was byte-identical to its stored line (`check.txt`). It then ran only the 7 missing jobs and read once over
all 16 (`result.json`; `result.jsonl` = every row; `partial-9-of-16.jsonl` = the 9 seen before the read,
disclosed). Label: "one part real (twin, label arm), one planted (xor); T5 tested for twin only".
"T1 via forced admits not exercisable on the port Brain (shared-admit step unbuilt)".

| arm | Q outcome | P outcome |
|---|---|---|
| i.S0C0 (primary) | RETAINED 4, held by refusing P 4 | joined but unsolved 4 (4/8 items), refused at bind 4 |
| i.S0C1 (beside) | RETAINED 6, held by refusing P 2 | joined but unsolved 6 (4/8 items), refused at bind 2 |

- `unqualified_retained` = false: some runs refused P at bind, and P was never solved.
- 0 VOID. Phase 1 PATH SHOWN on 16/16. Twin was solved at epoch 116 by the loop's own predicate on every seed.
  Twin's taught part does not depend on the seed here, so T5 for twin is one draw seen 16 times, not 16
  independent draws.
- Joined runs: Q's min lead after phase 2 equals its phase 1 value exactly (0.2032-0.2106). Q's carrier fields
  T1, T2, T4 and T6 are unchanged. 0 part answers moved; Q's compose reads are identical.
  F5: Q's unit crossed 0 times in P's events.
- Pressure:
  - all 6 bind refusals name composite c1d's held items (P's grower-draw unit 50 fires on them);
  - all 40 forced admits were refused by the door rule "admit on a shared population waits for its own step";
  - the composite silence counter at admit was 0.
- src digest: 0 alarms. The only src held_digest calls were `_g9_composite_solved` at Q's solve (record only).

Reading (A+B's wording rule): on this fixture, Q's composite answer and both parts are held while a new problem
is taught beside them. The hold comes from refusing P where its unit fires on Q's items (bind) and from the
unbuilt shared-admit step (growth). Where P joined, it stayed unsolved at 4/8. This is "held by refusing P" on
6 of 16 runs and RETAINED with P joined but unsolved on 10 of 16. It is NOT "combines and remembers": P never
learned, and T1 growth was not exercised.

## SIGNED by A+B (08:03Z, relayed by the coordinator); the label to quote

"Q HELD on 16/16 (min lead exactly unchanged, carrier unchanged, 0 part answers moved, F5 0). In no run did the
new problem P learn: refused at bind 6/16, joined but stuck at 4/8 in 10/16. Growth (T1) not exercised (40/40
forced admits refused by the unbuilt shared-admit door). NOT combines and remembers."

Beside it (B):
1. Retention was not under pressure. No teaching reached Q and the T1 guard was never exercised. This is not
   evidence of retention while another problem is being taught.
2. Twin T5 is n = 1, not 16.
3. The 6 cue refusals confirm the join-silence starvation finding. Open design line: a composite cue with no
   tokens shared with other actors.

Finding (A): on the port Brain today, a new problem near a solved composite cannot grow, so retention is bought
by stopping P. This raises the priority of the shared-admit row and the unit-source row.

## DATED NOTE (2026-12-07 ~09:25Z)

Grown units had zero feed (fixture): no bound or admitted unit could reach P's read in this re-run. See
g10-alpha-retention-INTENTS-1207.md sec 6.6. The retention reading stands, and nothing here tested growth.
