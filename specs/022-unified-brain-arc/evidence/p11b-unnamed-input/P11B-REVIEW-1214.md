# P11b design review record (2026-12-14)

Reviewers: two independent Opus subagents of the cloud thread "Write the P11b G0-route design", lens A (plan and
owner-goal) and lens B (skeptic, code as built; ran read-only probes in a scratch home). Both read d0 at e3339514f.

## Round 1 verdicts on d0

- **Lens A: CONFIRM WITH FOLDS.** R1 implements the settled default (PLAN-FINAL "Owner decisions settled as recommended
  (2026-12-14)", item P11b) and trades nothing the plan requires: the return path projects into the partition that
  posed the problem and the posed door still reads it (`PosedActor._effect`); G9 answers through G5's readout, not
  chat; R1 helps P4b by closing a path that moves a solved actor. R0 and R1' rejections sound.
- **Lens B: CONFIRM WITH FOLDS.** Section 1's leak confirmed by code and by probe (answer flipped after bind; one chat
  teach moved `actor.units` and `factory["units"]`). The restart order-dependence claim is false as built. The build
  is safe: the posed door never reads the chat context; rollback/restart parity unaffected; no production instrument
  reads chat while an actor is bound.

## Folds and where each went (d1)

| fold | text | taken |
|---|---|---|
| A1 / B1 | the return-path test's neutered read used `_g9_publish_context`; under R1 that would make the control vacuous; install the context directly for intact and neutered reads | yes: test and design section 4 |
| A2 | add a production assertion that the return path changes the posed door's own next answer, or record it OWED to G5 | recorded OWED (PD-R4, D2, not run); section 4 |
| A3 | do not lean on the dormancy gate's import-only view; state the three chat-side helpers are dormant in production; re-date the rule census entry | dormancy stated plainly in section 3; census entry NOT edited (it records rule locality for the gradient-claim gate, unchanged by R1); reason in section 3 |
| A4 | G10 drafts (S1 arms, live-retention read) depend on `chat_grown_deposit`; name their context or date against R1 | yes: section 5 |
| A5 | R2 must also cover replay of a chat event | yes: red R2 restarts and checks carriers |
| A6 / B2 | R3 as written was not red on R0; build from checkpoint + restart; withdraw the restart order-dependence claim | yes: section 1 paragraph withdrawn; R3 = parity + no context (red on R0 at the no-context half) |
| A7 | section 6: neuter A/B charge against R1 with a fresh-process red; P4b red on solved actors' held answers | yes: items (f), (g) |
| B3 | a pre-R1 scratch checkpoint can carry a context through boot; clear it at staging | yes: `_g9_stage_registry` clears it |

## Round 2

- **Lens A: CONFIRMED by hash e4b5a4b5d.** Notes taken: the test docstring now points at design section 4; the replay half of red R2 has not been shown failing on its own (R0 fails first at the live half), recorded here, not required.
- **Lens B: CONFIRM WITH FOLDS (e4b5a4b5d), one nit.** The stage-registry clear runs before hydrate (brain.py ~6184 vs ~6192) and before the early return, which is safe and needed. Nit taken: `_g9_publish_context` keeps its `actor` parameter, with a comment saying why. `sync_actor_context` is already listed among the dormant helpers in section 3.
- Fold commit after round 2 changes comments, a docstring and formatting only.
