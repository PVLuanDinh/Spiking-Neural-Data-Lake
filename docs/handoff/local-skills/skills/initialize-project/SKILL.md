---
name: initialize-project
description: "Analyze a project's codebase and documentation to generate three profile docs — CODING_STANDARDS.md, ARCHITECTURE.md, and DEVELOPMENT_PRACTICES.md — saved to .claude-os/project-profile/ and optionally ingested into the Claude OS project_profile knowledge base. Use when the user asks to \"initialize project\", \"analyze this project\", \"generate coding standards\", \"document the architecture and practices\", or says \"analyze-project: <path or Claude OS id>\"."
allowed-tools: Read, Write, Bash, Glob, Grep
---

# Project Analysis Skill

## Purpose

Analyze a project's codebase and documentation and generate three profile documents that ground future AI-assisted work:

- **CODING_STANDARDS.md** — conventions, naming patterns, style
- **ARCHITECTURE.md** — design principles, structure, key decisions
- **DEVELOPMENT_PRACTICES.md** — workflows, testing, deployment

The docs are always saved locally inside the analyzed project at `.claude-os/project-profile/`. When Claude OS is installed and reachable, they are additionally ingested into its `project_profile` knowledge base (Claude OS stores its copy under `mcp/kb/{project-name}-project-profile/` and keeps it synced via its file watcher).

## Invocation

Two argument forms are accepted. Disambiguate by shape:

1. **Path form (primary — works without Claude OS):** `analyze-project: /path/to/project`, or a natural request like "initialize project at <path>". If no argument is given, propose the current working directory and confirm with the user before scanning.
2. **Claude OS ID form (only when Claude OS is available):** `analyze-project: 4` — a bare integer is a Claude OS project database ID. Resolve the ID to the project's filesystem path via Claude OS, then proceed as in the path form. If Claude OS is not installed or not responding, say so and ask the user for the project path. Do not guess a directory from the number.

**Optional focus suffix:** a trailing keyword after the path — `architecture`, `standards`, or `practices` — limits generation to the matching document only (e.g. `analyze-project: /path/to/project architecture` generates just ARCHITECTURE.md). With no suffix, generate all three.

## Steps

1. **Validate the target.** Confirm the directory exists and contains source files or documentation. If it does not, stop and report — do not scan the wrong directory.
2. **Scan the project.** Read, in order of signal value:
   - Manifests and lockfiles (`package.json`, `pyproject.toml`, `Gemfile`, `go.mod`, `pom.xml`, `build.gradle`, etc.) for stack and dependencies
   - Tool configs (linter, formatter, tsconfig, CI workflows, pre-commit) for enforced standards
   - Directory layout and module organization
   - A representative sample of source files across modules — on large repos cap at roughly 30 files chosen for coverage, not the whole tree
   - Test files and test configuration
   - `README`, `docs/`, ADRs, spec files
   - Git history style (`git log --oneline -20`) for commit conventions
3. **Derive each document from evidence only.** Record patterns actually observed in the code. Where the project establishes no convention for a section, write "Not established — no observed convention" rather than inventing a standard.
4. **Write the docs** to `<project>/.claude-os/project-profile/`, creating the directory if needed. Re-running the skill overwrites the existing docs with a fresh analysis (useful after major refactoring).
5. **Ingest to Claude OS (optional).** Only if Claude OS is installed and its API responds: ingest the generated docs into the `{project-name}-project-profile` knowledge base so they are available through the project_profile MCP. Do not register or load MCPs into the current context — just note that the project's profile MCP can be loaded on demand. If Claude OS is absent, skip this step with a one-line note; the local docs in step 4 are the deliverable.
6. **Summarize.** Output a concise summary block — project name, detected type/stack, paths of the generated docs, and 3-5 notable findings — and offer to save it to memory for future sessions.

## Document Structure

### CODING_STANDARDS.md
- Naming conventions (variables, functions, classes)
- Code style and formatting
- File organization
- Import/require patterns
- Comment and documentation style
- Linting/formatting rules

### ARCHITECTURE.md
- High-level design patterns
- Module organization
- Data flow and dependencies
- Database schema (if applicable)
- Key architectural decisions
- Technology stack

### DEVELOPMENT_PRACTICES.md
- Development workflow
- Testing strategy and patterns
- Git workflow (branching, commits)
- Code review process
- Deployment and release process
- Build and deployment pipelines
- Common debugging approaches

## Edge Cases

- **Bare integer argument, Claude OS unreachable** — ask for the path; never treat the integer as a directory name.
- **Monorepo** — ask which package to profile, or generate a top-level profile that names the packages and notes where their conventions diverge.
- **Sparse project (no tests, little documentation)** — generate what the code evidences and explicitly mark the gaps; do not fabricate a testing strategy or workflow.
- **Mixed conventions** — document the dominant convention, note the variance and where it occurs; do not "fix" or normalize the project's code.
- **Write boundary** — this skill never modifies project source. It writes only under `.claude-os/project-profile/` (and the Claude OS KB in step 5).

## Supported Project Types

Rails, Python (Django/FastAPI/Flask), Node.js (Express/NestJS/Next.js), Java (Spring Boot, Maven/Gradle), Go, React, and generic codebases. The analysis is evidence-driven, so any project with source code or documentation works.
