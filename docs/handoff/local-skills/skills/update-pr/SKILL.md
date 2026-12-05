---
name: update-pr
description: "Update an existing GitHub pull request's title and description to reflect the current state of the branch. Use when the user asks to \"update the PR\", \"update PR description\", \"update PR title\", \"refresh PR description\", or \"sync PR with changes\"."
---

# Update PR Title and Description

Read the current PR title and body, analyze what changed in the session, and draft an updated title and description that preserves the original writing style.

## Step 1: Fetch Current PR

Fetch the current PR details:

```bash
gh pr view [PR_NUMBER] --json number,title,body,baseRefName,headRefName,commits
```

Omit PR_NUMBER to auto-detect from current branch.

Then fetch when the body was last written. `gh pr view` has no body-edit field. Its `updatedAt` moves on any PR activity, including pushes, comments, labels and reviews, so it is not usable here. Ask GraphQL instead, passing the `number` from the call above (`{owner}` and `{repo}` are filled in from the current repo):

```bash
gh api graphql -F owner='{owner}' -F name='{repo}' -F n=<number> -f query='query($owner:String!,$name:String!,$n:Int!){repository(owner:$owner,name:$name){pullRequest(number:$n){lastEditedAt createdAt}}}' --jq '.data.repository.pullRequest | .lastEditedAt // .createdAt'
```

The output is `<body_last_changed>`. It is `lastEditedAt`, or `createdAt` when the body was never edited.

## Step 2: Analyze the Existing Style

Before drafting, study the current title and body to identify:

- **Title format** — length, prefix conventions (e.g., `feat:`, `fix:`), capitalization
- **Body structure** — headings, bullet points, sections, line length
- **Tone** — formal vs. casual, terse vs. detailed
- **Content patterns** — does it explain the "why", list changes, include test plans?
- **Diagrams** — does the body contain Mermaid code blocks (sequence, state, or other)?

## Step 3: Evaluate Whether an Update Is Needed

Count the commits added after `<body_last_changed>` (from Step 1):

```bash
git rev-list --count --since="<body_last_changed>" origin/<base>..HEAD
```

This count is `commits_since_body_change`. If it is 0, the description is already up to date — say so and stop.

`--since` compares committer dates, not push times. A commit made locally before the body edit and pushed after it is not counted. If the user says the PR changed but the count is 0, check `git log origin/<base>..HEAD` by hand before stopping.

If it is non-zero, list the files those commits touched, then check the incremental diff on exactly those files to assess significance:

```bash
git log --since="<body_last_changed>" --format= --name-only origin/<base>..HEAD | sort -u
git diff origin/<base>...HEAD --diff-filter=d --stat -- <files from the list above>
```

Run the diff only with a non-empty file list: `--` followed by no paths is the whole PR diff. If the list equals the full PR's file list, say so: every file changed since the body was written, so the incremental view adds nothing.

Skip the update if the incremental changes are trivial (formatting, typos, config-only). Proceed if they add, remove, or modify meaningful behavior.

## Step 4: Analyze the Full Diff

Derive the PR description from the full diff, not from individual commits. The description should reflect the net change — what the code looks like now vs. the base — not the development journey. Intermediate bug fixes, reverted approaches, and implementation pivots that happened during development are not relevant to the reader.

1. Check `git diff origin/<base>...HEAD` for the full scope of changes — this is the primary source of truth
2. Use the incremental diff (since last body edit) to understand what's new, but frame everything in the context of the whole PR
3. Check if the changes introduce runtime flows or state transitions that warrant diagrams (see Diagrams section below)

## Step 5: Draft Updated Title and Description

Run `/github-voice` to load writing style rules before drafting.

Write an updated title and body that:

- **Matches the original style** — same structure, tone, formatting, and level of detail
- **Reflects the net change** — describe what the full diff shows, not the development history
- **Preserves what still applies** — keep existing text that remains accurate
- **Adds what's new** — integrate new changes naturally into the existing structure
- **Removes what's stale** — drop descriptions of work that was reverted or replaced
- **Updates diagrams** — if existing Mermaid diagrams are present, update them to reflect the current state; if they describe reverted code, remove them; if new changes warrant diagrams, add them

## Step 6: Confirm with User

Output the drafted title and description as text, alongside the original for comparison. Then use `AskUserQuestion` for confirmation.

## Step 7: Apply the Update

After confirmation, write the drafted body to `.turbo/pr/<PR_NUMBER>-body.md` with the Write tool, then update the PR:

```bash
gh pr edit <PR_NUMBER> --title "<TITLE>" --body-file .turbo/pr/<PR_NUMBER>-body.md
```

## Diagrams

GitHub renders Mermaid natively in PR descriptions via ` ```mermaid ` code blocks. Include diagrams only when they add clarity a text description can't.

### Sequence Diagram

Include when the changes introduce or modify a clear runtime flow: API endpoints, event handlers, pipelines, multi-service interactions, webhook flows.

````markdown
```mermaid
sequenceDiagram
  Client->>API: POST /payments
  API->>PaymentService: processPayment()
  PaymentService->>StripeClient: charge()
  StripeClient-->>PaymentService: confirmation
  PaymentService->>DB: save()
```
````

### State Diagram

Include when the changes add or modify entity states, status enums, workflow transitions, or lifecycle hooks.

````markdown
```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Pending: submit()
  Pending --> Approved: approve()
  Pending --> Rejected: reject()
  Approved --> [*]
```
````

### Rules

- Keep diagrams focused — max ~10 nodes/transitions
- Use descriptive labels on arrows (method names, HTTP verbs)
- Place diagrams after the summary paragraph under a `## Flow` or `## State Machine` heading
- One diagram per type max — don't include both unless the PR truly has both patterns

## Rules

- If the existing body is empty or minimal, infer a style from the title and commit messages
- Keep titles under 72 characters
- Preserve any existing sections the user clearly cares about (test plans, checklists, links)
- Don't reference `.turbo/` content (filenames, requirement IDs, shell references, headings) in the title or body. `.turbo/` is gitignored, so these references would be opaque to anyone reading without local copies.
