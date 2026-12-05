---
name: gsd-ns-ideate
description: "GSD namespace router for ideation & capture. Routes intent to gsd-explore (explore an idea/opportunity), gsd-sketch (rough design or plan), gsd-spike (time-boxed technical spike), gsd-spec-phase (write a phase spec), or gsd-capture (todo/note/backlog/seed) and invokes it via the Skill tool. Use in a GSD project when the user wants to explore, sketch, spike, spec, or capture an idea without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate exploration / capture skill based on the user's intent.
`gsd-note`, `gsd-add-todo`, `gsd-add-backlog`, and `gsd-plant-seed` were folded
into `gsd-capture` (with `--note`, default, `--backlog`, `--seed` modes) by
#2790. The capture target lists pending todos via `--list`.

| User wants | Invoke |
|---|---|
| Explore an idea or opportunity | gsd-explore |
| Sketch out a rough design or plan | gsd-sketch |
| Time-boxed technical spike | gsd-spike |
| Write a spec for a phase | gsd-spec-phase |
| Capture a thought (todo / note / backlog / seed) | gsd-capture |

Invoke the matched skill directly using the Skill tool.
