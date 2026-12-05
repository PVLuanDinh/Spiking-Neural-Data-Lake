---
name: gsd-ns-workflow
description: "GSD namespace router for the phase pipeline. Routes intent to gsd-discuss-phase, gsd-spec-phase, gsd-plan-phase, gsd-execute-phase, gsd-verify-work, gsd-phase (add/insert/remove/edit a phase), gsd-progress (advance to the next step), gsd-ultraplan-phase, or gsd-plan-review-convergence and invokes it via the Skill tool. Use in a GSD project when the user wants to discuss, spec, plan, execute, verify, or advance a phase, without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate phase-pipeline skill based on the user's intent.
Sub-skill names below are post-#2790 consolidated targets — `gsd-phase`
absorbs the former add/insert/remove/edit-phase commands and `gsd-progress`
absorbs the former next/do commands.

| User wants | Invoke |
|---|---|
| Gather context before planning | gsd-discuss-phase |
| Clarify what a phase delivers | gsd-spec-phase |
| Create a PLAN.md | gsd-plan-phase |
| Execute plans in a phase | gsd-execute-phase |
| Verify built features through UAT | gsd-verify-work |
| Add / insert / remove / edit a phase | gsd-phase |
| Advance to the next logical step | gsd-progress |
| Offload planning to the ultraplan cloud | gsd-ultraplan-phase |
| Cross-AI plan review convergence loop | gsd-plan-review-convergence |

Invoke the matched skill directly using the Skill tool.
