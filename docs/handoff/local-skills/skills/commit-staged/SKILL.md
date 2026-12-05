---
name: commit-staged
description: "Commit already-staged changes with a message matching existing commit style; optionally push too. Use when the user asks to \"commit staged changes\", \"commit what's staged\", or the push variants \"commit and push staged changes\" / \"commit staged and push\" / \"commit and push what's staged\"."
---

# Commit Staged Changes

## Step 1: Run `/commit-rules` Skill

Run `/commit-rules` to load commit message rules and technical constraints.

## Step 2: Commit

- Changes are already staged and ready to commit
- Do not stage any files

## Step 3: Push (only if the user asked)

If — and only if — the user's request included pushing (e.g. "commit and push staged changes", "commit staged and push"), push to the current branch's remote:

```bash
git push
```

Otherwise stop after the commit; do not push.
