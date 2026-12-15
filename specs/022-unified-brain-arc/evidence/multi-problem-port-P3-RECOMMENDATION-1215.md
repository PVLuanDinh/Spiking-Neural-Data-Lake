# Multi-problem port flag, P3 disposition: A and B joint recommendation (2026-12-15)

Status: under Luan's standing rule (Dec 11 09:31Z, "I approve of any decision as recommended"), owner decisions settle on the reviewers' joint recommendation and are reported to Luan afterwards. The coordinator asked for this record (15:07Z), because G10 prereg N39 B3 needs a served sitting on a port-on copy.

## Question

The port flag `Brain(multi_problem_port=...)` has a P3 disposition at brain.py:787-797. It expires "at Luan's answer or 2026-12-31".
- If adopted: the port is turned on for live homes and the per-actor path is retired.
- If declined or lapsed: the True path is removed.

There is no reviewer re-date clause. With the port off, nothing carries between problems, so N36.2's carry cannot be tested. The cap4d stream would stay BLOCKED.

## Joint recommendation (A and B agree)

**Keep the port's True path, for scratch and instrument homes only, and re-date its P3 line. Do NOT adopt it for live homes now. Live adoption, including retiring the per-actor path and migrating homes bound without the port, stays Luan's own separate yes.**

### Reasons

From lens A (claim integrity):
- A lapse would block the only path that can carry growth between problems. It would settle Luan's composition goal ("combine the knowledge from previously solved problems") without any evidence.
- Adopting now would mean migrating live lake rows (P4b) with no carry evidence yet. That is a claim-integrity problem.

From lens B (mechanism):
- The port is mature on scratch homes. 81 port tests pass at ccaaa2976 with no xfails. They cover: join, shared admit, shared retire, keyed restore, refusal of a damaged carrier one actor at a time, the composite one-way door, and the mismatch refusal both ways.
- Live adoption has hard gaps:
  - No migration step exists. Every live home with posed actors would refuse to boot with MULTI_PROBLEM_PORT_MISMATCH.
  - Chat-leg retire is refused until the fixed-probe read is built.
  - COMPOSITE_PART_TRIAL is refused.
  - Refused-join counts last for the session only.
  - The density and ruling-H goldens still need checking on Luan's machine.
  - Every admit is refused while any actor is refused, which is a liveness hazard on a live home.
- Retiring the per-actor path now would leave live homes with no working path.

### Conditions

1. **Re-date.** The P3 text in brain.py and `EXPIRY` in tests/test_multi_problem_port_2b.py are re-dated together, in one dated amendment. The new expiry is whichever comes first:
   - Luan's answer;
   - G10's cap4d carry verdict (end of the stream);
   - 2027-03-31.

   If N37.8's carry red shows the port changes no outcome, it lapses: the True path is removed and its history kept. The rule "only one path survives" still governs at expiry. This re-date is made under Luan's standing rule.
2. **No live home with the port on.**
   - Add a check inside the Brain itself: `multi_problem_port=True` refuses at boot when `_g9_on_live_home()` is true.
   - Add a red: a live home with a planted `.multi_problem_port`="1" still refuses.
3. **Wording of G10 write-ups.** Every G10 write-up says its results come from port-on discarded copies, with `judge_skipped` reported. None is presented as the live brain combining knowledge, because the live brain runs with the port off.
4. **Open ruling, owed by A and B before the first sitting.** Does scratch instrument use count as "the first Brain use of the multi-problem port"? That phrase is the trigger in brain.py:792, and also the expiry in docs/handoff/BATTERY-OWED-f32.md:37.
5. **Before live adoption:** the migration step, the chat-leg retire read, persisted port counts, and the on-machine re-check.

## Sign-off on the G3 instrument boot sites (B3 design r2): A SIGNS, B SIGNS, with conditions

- **What the census allows.** Exactly `multi_problem_port=home_port(...)`, with the callee resolved to `engine_generation.home_port`, at exactly 3 sites:
  - `CarriedLakeEngine._boot`;
  - the `_CHILD` script text;
  - the examinee boot.

  Location and count are pinned. Any other form or site stays red. The `_CHILD` text scan gets a planted-positive control.
- **The marker.**
  - `home_port` asserts the home is not live.
  - `CarriedLakeEngine` is the only writer of `.multi_problem_port`. A static red pins this, the same way the `.exam_copy` writer is pinned.
  - An absent marker reads as off, with the replay mismatch check as the backstop. This deviation is disclosed and accepted.
- **Recording.** The amendment is dated, written into both the test and the brain.py P3 text, and expires with the re-dated disposition. It states that it is NOT "Adopted".
