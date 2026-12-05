---
name: stage-commit
description: "Stage files and create a commit in one step with a message matching existing commit style; optionally push too. Use when the user asks to \"stage and commit\", \"add and commit\", \"commit my changes\", \"commit these changes\", or the push variants \"stage commit and push\" / \"add commit and push\" / \"commit and push my changes\"."
---

# Stage and Commit Changes

## Step 1: Run `/stage` Skill

Run the `/stage` skill.

## Step 2: Run `/commit-staged` Skill

Run the `/commit-staged` skill.

## Step 3: Push (only if the user asked)

If — and only if — the user's request included pushing (e.g. "stage commit and push", "add commit and push", "commit and push my changes"), push to the current branch's remote:

```bash
git push
```

Otherwise stop after the commit; do not push.
