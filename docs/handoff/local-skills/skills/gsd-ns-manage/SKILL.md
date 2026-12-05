---
name: gsd-ns-manage
description: "GSD namespace router for project management & session control. Routes intent to gsd-config, gsd-workspace, gsd-workstreams, gsd-thread, gsd-pause-work / gsd-resume-work, gsd-update, gsd-ship, gsd-inbox, gsd-pr-branch, or gsd-undo and invokes it via the Skill tool. Use in a GSD project when the user wants to configure settings, manage workspaces/workstreams/threads, pause or resume work, ship, process the inbox, make a PR branch, or undo the last GSD action, without naming a specific gsd command."
allowed-tools:
  - Read
  - Skill
---


Route to the appropriate management skill based on the user's intent.
`gsd-config` (settings + advanced + integrations + profile) and `gsd-workspace`
(new + list + remove) are post-#2790 consolidated entries.

| User wants | Invoke |
|---|---|
| Configure GSD settings (basic / advanced / integrations / profile) | gsd-config |
| Manage workspaces (create / list / remove) | gsd-workspace |
| Manage parallel workstreams | gsd-workstreams |
| Continue work in a fresh context thread | gsd-thread |
| Pause current work | gsd-pause-work |
| Resume paused work | gsd-resume-work |
| Update the GSD installation | gsd-update |
| Ship completed work | gsd-ship |
| Process inbox items | gsd-inbox |
| Create a clean PR branch | gsd-pr-branch |
| Undo the last GSD action | gsd-undo |

Invoke the matched skill directly using the Skill tool.
