---
name: gsd-ns-review
description: "GSD namespace router for quality, review & debugging. Routes intent to gsd-code-review (+ --fix), gsd-audit-uat, gsd-secure-phase, gsd-eval-review, gsd-ui-review, gsd-validate-phase, gsd-debug, or gsd-forensics and invokes it via the Skill tool. Use in a GSD project when the user wants to review code, auto-fix findings, audit UAT, run a security/eval/UI review, validate phase outputs, or debug/forensically investigate a failure, without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate quality / review skill based on the user's intent.
`gsd-code-review-fix` was absorbed by `gsd-code-review --fix` in #2790.

| User wants | Invoke |
|---|---|
| Review code for quality and correctness | gsd-code-review |
| Auto-fix code review findings | gsd-code-review --fix |
| Audit UAT / acceptance testing | gsd-audit-uat |
| Security review of a phase | gsd-secure-phase |
| Evaluate AI response quality | gsd-eval-review |
| Review UI for design and accessibility | gsd-ui-review |
| Validate phase outputs | gsd-validate-phase |
| Debug a failing feature or error | gsd-debug |
| Forensic investigation of a broken system | gsd-forensics |

Invoke the matched skill directly using the Skill tool.
