---
name: spec-kit
description: Spec-Driven Development (SDD) via GitHub Spec Kit — the default for real builds. Use when starting a new feature, project, subsystem, or rewrite, or any change spanning several files that would want a written plan anyway: spec first, then plan, then tasks, then implement. Not for one-line fixes, config edits, installs, debugging, review, or questions. Also use to bootstrap `.specify/` in a project, to route to the right `speckit-*` skill, or when the user says "spec kit", "speckit", "spec-driven", "specify this feature", or a `/speckit-*` skill reports a missing `.specify/` directory.
user-invocable: true
disable-model-invocation: false
metadata:
  author: github-spec-kit (wrapper by user)
  upstream: https://github.com/github/spec-kit
---

# Spec Kit — Spec-Driven Development

The `speckit-*` skills are installed globally. They need a per-project `.specify/`
directory (templates, scripts, constitution). This skill bootstraps that and routes.

## 1. Check the project is initialized

`.specify/` exists in the repo root → skip to §3.

## 2. Bootstrap (only if `.specify/` is missing)

Run from the project root. Tell the user first: this writes `.specify/` and
`.claude/skills/speckit-*` into their repo.

```bash
specify init --here --force --integration claude --script ps
```

- `--script ps` on Windows, `--script sh` on macOS/Linux.
- `specify` is installed via `uv tool install specify-cli` (already on PATH).
  If missing: `uv tool install specify-cli`. Upgrade: `specify self upgrade`.
- New project instead of current dir: `specify init <name> --integration claude --script ps`.

## 3. Workflow — run in order

| Step | Skill | When |
|---|---|---|
| 1 | `speckit-constitution` | Once per project. Principles/governance. |
| 2 | `speckit-specify` | Per feature. WHAT + WHY, no tech. Creates `specs/NNN-<name>/spec.md`. |
| 3 | `speckit-clarify` | Optional, before plan. De-risks ambiguity. |
| 4 | `speckit-plan` | HOW. Tech stack, architecture, design artifacts. |
| 5 | `speckit-tasks` | Dependency-ordered `tasks.md`. |
| 6 | `speckit-analyze` | Optional. Cross-artifact consistency check before building. |
| 7 | `speckit-checklist` | Optional. Quality checklists for the spec. |
| 8 | `speckit-implement` | Execute `tasks.md`. |
| 9 | `speckit-converge` | Gap-check the codebase vs spec; appends missed work as tasks. |
| — | `speckit-taskstoissues` | Optional. Push tasks to GitHub issues. |

Invoke each with the Skill tool (`speckit-specify`, etc.), never by re-reading its file.

## Scope — real builds only

**Use it**: new features, new projects, rewrites, anything spanning several files or sessions —
work you would want a written plan for anyway.

**Skip it**: one-line and single-file fixes, typos, config edits, installs and wiring,
dependency bumps, debugging an existing bug, review, docs, questions, chat. The chain costs ~7
documents and a full task breakdown; on a fix that is friction, not safety.

Torn? Use it. Explicitly invoked by the user? Run it regardless of size.

Spec first, code last. Do not jump to `speckit-implement` without `tasks.md`.
