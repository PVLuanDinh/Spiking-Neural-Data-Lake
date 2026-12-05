---
name: hub
description: Entry-point router for a large skill library. Use at the start of a non-trivial task to pick the skill family, and when overlapping skills could apply (gsd vs speckit, graphify vs map-codebase). Routes; does not execute. Skip for one-line answers, chat turns, and a named skill.
---

## Rules

- Route to ONE family, invoke it, stop. Never do the work here.
- User named a skill -> that wins, no re-route.
- Never emit a skill name that isn't on disk -> report the gap. Existence ground truth is
  the GENERATED `CATALOG.md` beside this file (regenerate:
  `powershell -NoProfile -ExecutionPolicy Bypass -File ~\.claude\hooks\generate-skill-catalog.ps1`);
  `INDEX.md` is the curated routing lens, and where they disagree on existence the
  catalog wins and INDEX owes a fix.
- Ambiguous after S2 -> ask. A confident wrong route costs more than asking.
- Nothing fits -> say so and work directly, but ENUMERATE the rejection (gate-enforced
  since 2026-08-30): the declaration must be ONE line of the form
  `route: <shape> -> direct  rejected: <skill-a>, <skill-b>  (why neither fits)`
  naming at least two real skills. An unenumerated "no family fits" is a default, not a
  finding (observation #17), and the PreToolUse gate refuses it.
- Declare `route: <shape> -> <family> [+ <stack>]  (context: <project>)`. Silent for chat
  turns, one-line answers, a named skill, and work inside a running skill. The gate
  validates <family> against installed skills (name or prefix under ~/.claude/skills,
  plus the plugin families) -- a hallucinated family blocks at the first write.
- ROUTE MEMORY (added 2026-08-30; arXiv 2606.22902: a router's bottleneck is information
  deficit, and a static outcome lookup recovers most of the oracle at near-zero cost):
  when the family is AMBIGUOUS, grep `~/.claude/skill-observations/route-ledger.log` for
  the candidate families and weigh their recorded outcomes before deciding. At each task
  boundary, APPEND one ledger line: `date | project | route | outcome` (vocabulary in the
  ledger header) -- the same write-moment the task-observer boundary gate enforces. A
  project may also ship a `ROUTES.md` (checked at `.claude/ROUTES.md` then
  `docs/ROUTES.md`) declaring its canonical routes per task shape; when present it is
  consulted FIRST and outranks description-matching (data, not policy -- the project's
  own governing docs still outrank it). First shipped instance:
  `D:\AI-project\spiking-neural-data-lake\docs\ROUTES.md`.
- `task-observer` self-starts (SessionStart hook scans its log); yours is to log what a
  skill got wrong and report ids, or "none logged and why", at each task boundary.

## 0. Long-horizon discipline - read first on any multi-session task

- **Re-route when the SHAPE changes**, not once per session. The gate only checks that
  *a* route exists; it cannot catch drift mid-session. You have to.
- **A zero, an empty list, or "no matches" is a claim about your INSTRUMENT first.**
  A narrow grep, a moved file, a dead probe all read as clean. Prove the detector
  fires on a known positive before believing any negative.
- **A metric you authored cannot fail where you did not look.** Three families scored
  100% with 0/24, 0/14, 0/14 unreachable; a 93-byte stub scored 100%. Every gap came
  from an outside question, never the passing test.
- **Resume:** `claude-mem:mem-search` for prior decisions before re-deriving them, then sweep open
  loops - uncommitted files, running gates, half-applied changes.

## 1. Shape

| Signal | Route |
|---|---|
| feature, subsystem, rewrite, multi-file | `spec-kit`/`speckit-*` or `gsd-*` (S2) |
| fix, refactor, few files | `implement` |
| how does X work, architecture, onboarding | `graphify`, `code-tour`, `codebase-onboarding` |
| broken, failing, flaky, wrong output | interactive (owner at the keyboard): `mattpocock-skills:diagnosing-bugs` first; lanes (`AGENT_NAME` set), unattended loops, and `implement`/`polish-code`/`implement-improvements` chains: `investigate`; `.planning/` repos: `gsd-debug`, `gsd-forensics` (S2) |
| review, audit, critique | `code-review`, `review-code`; design: an independent Opus review (Agent tool) or `council` (Codex-backed `peer-review` archived 2026-11-06, D-399) |
| slow, faster, tune, benchmark | `benchmark-optimization-loop` + avo-loop (CLAUDE.md) |
| GPU idle, kernel, tick rate, py-spy, nsys | `snn-kernel-profiling` |
| memory gaps, 0 observations, backfill, worker down | `claude-mem-ops` |
| recall a past session, "what did we decide" | `claude-mem:mem-search` |
| session reload / compaction re-arm in a project with a reload protocol | the protocol's own stack. SNDL (owner directive 2026-08-30; re-affirmed 2026-09-03 "make sure the reasoning skills are fully included to maximize Claude's capability"): declare `route: sndl-reload -> memory + j-space  (context: SNDL)`, then `claude-mem:mem-search` recall, then re-arm ALL SIX reasoning skills (`j-space`, `andrej-karpathy-skills:karpathy-guidelines`, `thinking-pre-mortem`, `thinking-red-team`, `thinking-steel-manning`, `thinking-map-territory`; the reload cost is accepted for capability), then the memory START-HERE file's PROTOCOL section and its ONE CURRENT STATE block, then the plan of record's Part I (`specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`). The repo's `docs/ROUTES.md` carries the same route as a lookup. Hub routes this; the protocol file stays the authority |
| project history narrative, week-by-week digest | `claude-mem:timeline-report`, `claude-mem:weekly-digests` |
| read-only standup across worktrees/branches/PRs | `claude-mem:standup` |
| knowledge base from observations; watch a PR to merge | `claude-mem:knowledge-agent`; `claude-mem:babysit` |
| cluster an issue backlog by root cause | `claude-mem:oh-my-issues` |
| scrape, crawl, get a page, WebFetch blocked | `webgrab` |
| CI, deploy, container, release | `deployment-patterns`, `github-ops`, `docker-patterns` |
| tests to write | stack testing skill (S3) or `create-test-plan` |
| install, set up or configure a third-party tool, runtime or local model on this machine | `implement` + `deployment-patterns` (start/stop entry point, health check, rollback); never `direct` (owner 2026-11-10) |
| is there a skill for X, capability gap | `find-skills` |
| ~/.claude bloat, context pressure | `config-gc`, `context-budget` |

Two shapes -> understand first. None fits -> `INDEX.md` beside this file (stale: its generator `gen-hub-index.js` is not on disk;
`CATALOG.md` is the generated list). `claude-mem:smart-explore` finds a symbol cheaply, `graphify` is for
architecture. NOT routed: `claude-mem:learn-codebase` - OWNER RULE, read the existing digest.

## 1b. Lenses - see `LENSES.md` beside this file

**Reasoning lens** composes WITH the route; load at most one. Triggers:
contradicted claim, pre-mortem, steel-man, red-team, think-harder, half-done work,
go/no-go, roadmap, research-first, acceptance criteria, eval, self-rating, lessons, agent
failure, compaction, retrieval, rollouts, personas, annotation, product-why.

**Process discipline (superpowers).** Decider: `.planning/` or `.specify/` present -> that
family's stage skill wins; methodology-free, or no family skill for this stage ->
superpowers. The 13 routable ones are in `LENSES.md`; `using-superpowers` is Tier 0.

## 2. Project context - overrides S1

- **SNDL** (`spiking-neural-data-lake`): `docs/POLICIES.md` governs; read binding sections
  first. P2/P3/P8 + measurement discipline outrank any skill workflow. `brainstem/` is
  modified only with explicit approval.
- `.planning/` -> `gsd-*` (entry `gsd-plan-phase`, or `gsd-manager`).
  `.specify/` -> `spec-kit` -> `speckit-*`. Parallel methodologies, never mixed.
- Neither -> standalone + stack skills.
- **Directory-scoped skills shadow unscoped ones.** A repo with `.claude/skills/` exposes
  `<repo>:<skill>` variants that WIN inside it - in SNDL use
  `spiking-neural-data-lake:speckit-*` (a session started in `D:\AI-project` lists them only after it reads an SNDL file).

Decides every collision (`map-codebase`/`graphify`, `ship`/`audit`/`ponytail-audit`,
`investigate`/`gsd-debug`, `spec-kit`/`gsd-plan-phase`): **methodology decides, not
phrasing.** No bare `debug` skill exists. One exception is split by MODE (owner
2026-10-18): `investigate` vs `mattpocock-skills:diagnosing-bugs`. Interactive sessions get
diagnosing-bugs: no hypothesis before a red-capable loop, then it fixes and adds a regression test.
Lanes and fix-chains keep `investigate`, which diagnoses only (its former Codex step is now an independent Opus agent, D-399); their
callers apply the fix themselves.

## 3. Stack lens - by manifest, never by guess

`pyproject.toml` `python-patterns`,`python-testing` | `go.mod` `golang-patterns`,
`golang-testing` | `Cargo.toml` `rust-patterns`,`rust-testing` | `package.json`+react
`react-patterns`,`react-testing` | `*.cu`/`CMakeLists` `cpp-coding-standards`,
`cpp-testing` | `Dockerfile` `docker-patterns`

At most one; never a stack the repo lacks.
