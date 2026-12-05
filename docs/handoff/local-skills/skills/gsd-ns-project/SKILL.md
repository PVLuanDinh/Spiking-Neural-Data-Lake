---
name: gsd-ns-project
description: "GSD namespace router for project & milestone lifecycle. Routes intent to gsd-new-project, gsd-new-milestone, gsd-complete-milestone, gsd-audit-milestone, or gsd-milestone-summary and invokes it via the Skill tool. Use in a GSD project when the user wants to start a project or create, complete, audit, or summarize a milestone, without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate project / milestone skill based on the user's intent.
`gsd-plan-milestone-gaps` was deleted by #2790 — gap planning now happens
inline as part of `gsd-audit-milestone`'s output.

| User wants | Invoke |
|---|---|
| Start a new project | gsd-new-project |
| Create a new milestone | gsd-new-milestone |
| Complete the current milestone | gsd-complete-milestone |
| Audit a milestone for issues | gsd-audit-milestone |
| Summarize milestone status | gsd-milestone-summary |

Invoke the matched skill directly using the Skill tool.
