---
name: gsd-ns-context
description: "GSD namespace router for codebase intelligence. Routes intent to gsd-map-codebase (full map, --fast scan, --query), gsd-graphify (knowledge graph), gsd-docs-update, or gsd-extract-learnings and invokes it via the Skill tool. Use in a GSD project when the user asks to map or scan the codebase, query mapped intel, build the project graph, update docs, or extract learnings without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate codebase-intelligence skill based on the user's intent.
`gsd-scan` and `gsd-intel` were folded into `gsd-map-codebase` flags by #2790.

| User wants | Invoke |
|---|---|
| Map the full codebase structure | gsd-map-codebase |
| Quick lightweight codebase scan | gsd-map-codebase --fast |
| Query mapped intelligence files | gsd-map-codebase --query |
| Generate a knowledge graph | gsd-graphify |
| Update project documentation | gsd-docs-update |
| Extract learnings from a completed phase | gsd-extract-learnings |

Invoke the matched skill directly using the Skill tool.
