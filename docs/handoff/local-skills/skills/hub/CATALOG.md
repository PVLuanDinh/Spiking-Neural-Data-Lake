# CATALOG -- generated skill inventory (user scope)

**GENERATED FILE. Do not hand-edit.** Regenerate:
`powershell -NoProfile -ExecutionPolicy Bypass -File ~\.claude\hooks\generate-skill-catalog.ps1`
Derived from the `name:`/`description:` frontmatter of every `SKILL.md` under
`~/.claude/skills` at generation time -- this file is the EXISTENCE ground truth the
router's family validation agrees with by construction. `INDEX.md` stays the curated
routing lens; where they disagree on whether a skill exists, THIS file wins and INDEX
owes a fix. Plugin-scope skills are not enumerated here; the route gate carries the
plugin-family allowlist.

Generated: 2026-11-30 09:43 -- 357 skills.

| skill | description (first sentence) |
|---|---|
| `accessibility` | Design, implement, and audit inclusive digital products using WCAG 2.2 Level AA. |
| `agent-architecture-audit` | Full-stack diagnostic for agent and LLM applications. |
| `agent-desktop` | Operate desktop applications on macOS, Windows and Linux through native accessibility trees, using the agent-desktop CLI. |
| `agent-desktop-windows` | Windows platform guide for the agent-desktop CLI. |
| `agent-eval` | Head-to-head comparison of coding agents (Claude Code, Aider, Codex, etc.) on custom tasks with pass rate, cost, time, and consistency metrics. |
| `agent-fleet` | Run and coordinate many coding agents at once. |
| `agent-harness-construction` | Design and optimize AI agent action spaces, tool definitions, and observation formatting for higher completion rates. |
| `agentic-engineering` | Operate as an agentic engineer using eval-first execution, decomposition, and cost-aware model routing. |
| `agentic-os` | Build persistent multi-agent operating systems on Claude Code. |
| `agent-introspection-debugging` | Structured self-debugging workflow for AI agent failures using capture, diagnosis, contained recovery, and introspection reports. |
| `agent-reach` | MUST USE when user wants to 调研/research/搜索/search/查/找/look up anything on the internet — e.g. |
| `agent-self-evaluation` | Use after completing any non-trivial task. |
| `agent-sort` | Build an evidence-backed ECC install plan for a specific repo by sorting skills, commands, rules, hooks, and extras into DAILY vs LIBRARY buckets using paral... |
| `ai-first-engineering` | Engineering operating model for teams where AI agents generate a large share of implementation output. |
| `ai-regression-testing` | Regression testing strategies for AI-assisted development. |
| `answer-reviewer-questions` | For each reviewer question on a PR, recall implementation reasoning and compose a raw answer. |
| `api-connector-builder` | Build a new API connector or provider by matching the target repo's existing integration pattern exactly. |
| `api-design` | REST API design patterns including resource naming, status codes, pagination, filtering, error responses, versioning, and rate limiting for production APIs. |
| `apply-findings` | Apply findings by making the suggested code changes. |
| `architecture-decision-records` | Capture architectural decisions made during Claude Code sessions as structured ADRs. |
| `ark` | ARK (https://github.com/atripati/ark) is installed as a working agent runtime at ~\ark\. |
| `article-writing` | Write articles, guides, blog posts, tutorials, newsletter issues, and other long-form content in a distinctive voice derived from supplied examples or brand ... |
| `assess-technical-debt` | Assess project-wide structural technical debt: complexity hotspots, deprecated API usage, duplication clusters, and architecture rot. |
| `audit` | Project-wide health audit pipeline that fans out to all analysis skills in parallel, evaluates findings, and produces a unified report at .turbo/audit.md. |
| `automation-audit-ops` | Evidence-first automation inventory and overlap audit workflow for ECC. |
| `autonomous-agent-harness` | Transform Claude Code into a fully autonomous agent system with persistent memory, scheduled operations, computer use, and task queuing. |
| `autonomous-loops` | Patterns and architectures for autonomous Claude Code loops — from simple sequential pipelines to RFC-driven multi-agent DAG systems. |
| `backend-patterns` | Backend architecture patterns, API design, database optimization, and server-side best practices for Node.js, Express, and Next.js API routes. |
| `benchmark` | Use this skill to measure performance baselines, detect regressions before/after PRs, and compare stack alternatives. |
| `benchmark-methodology` | Turn a scoped competitor set into comparable, defensible scores. |
| `benchmark-optimization-loop` | Use when the user asks to make something faster, try many variants, run recursive optimization, benchmark latency/throughput/cost, or choose the best impleme... |
| `blueprint` | Turn a one-line objective into a step-by-step construction plan for multi-session, multi-agent engineering projects. |
| `brand-discovery` | Use when a brand needs to discover or articulate its identity through structured multi-session interviews. |
| `brand-voice` | Build a source-derived writing style profile from real posts, essays, launch notes, docs, or site copy, then reuse that profile across content, outreach, and... |
| `browser-qa` | Use this skill to automate visual testing and UI interaction verification using browser automation after deploying features. |
| `bun-runtime` | Bun as runtime, package manager, bundler, and test runner. |
| `canary-watch` | Use this skill to monitor and verify a deployed URL after releases — checks HTTP endpoints, SSE streams, static assets, console errors, and performance regre... |
| `career-ops` | AI job search command center (third-party, career-ops-hq/career-ops v1.35.0, MIT) -- evaluate offers, generate CVs, scan portals, track applications. |
| `changelog-rules` | Shared changelog conventions and formatting rules referenced by /create-changelog and /update-changelog. |
| `ck` | Persistent per-project memory for Claude Code. |
| `claude-code-best-practice` | Community best-practice corpus for the Claude Code harness — settings.json keys and hierarchy, slash commands, SKILL.md authoring, subagents, CLAUDE.md and m... |
| `claude-devfleet` | Orchestrate multi-agent coding tasks via Claude DevFleet — plan projects, dispatch parallel agents in isolated worktrees, monitor progress, and read structur... |
| `claude-mem-ops` | Diagnose and repair the claude-mem memory system, and backfill historical sessions into it. |
| `click-path-audit` | Trace every user-facing button/touchpoint through its full state change sequence to find bugs where functions individually work but cancel each other out, pr... |
| `codebase-onboarding` | Analyze an unfamiliar codebase and generate a structured onboarding guide with architecture map, key entry points, conventions, and a starter CLAUDE.md. |
| `codehealth-mcp` | Real-time structural Code Health via CodeScene MCP — review before edits, verify score deltas after changes, gate commits and PRs. |
| `code-style` | Shared code-style rules: mirror the surrounding code, reuse existing patterns and helpers, keep symmetry, order logically, default to no comments. |
| `code-tour` | Create CodeTour `.tour` files — persona-targeted, step-by-step walkthroughs with real file and line anchors. |
| `coding-standards` | Baseline cross-project coding conventions for naming, readability, immutability, and code-quality review. |
| `commit-rules` | Shared commit message rules and technical constraints referenced by /stage-commit and /commit-staged. |
| `commit-staged` | Commit already-staged changes with a message matching existing commit style; optionally push too. |
| `competitive-platform-analysis` | Scope a competitive landscape: identify candidate competitors, categorise them into tiers, score-filter the set, and choose which sources to mine. |
| `competitive-report-structure` | Assemble scored competitor profiles into a decision-grade report: landscape map, profile cards, benchmarking matrix, white-space analysis, strategic recommen... |
| `config-gc` | Garbage collection for your Claude Code configuration. |
| `configure-ecc` | Guide ECC installation, update, or reconfiguration from inside Claude Code, Codex, or Kimi while respecting each harness's real plugin, scope, and hook capab... |
| `consult-oracle` | Consult ChatGPT Pro via ChatGPT browser automation for problems that resist standard approaches. |
| `content-engine` | Create platform-native content systems for X, LinkedIn, TikTok, YouTube, newsletters, and repurposed multi-platform campaigns. |
| `content-hash-cache-pattern` | Cache expensive file processing results using SHA-256 content hashes — path-independent, auto-invalidating, with service layer separation. |
| `context-budget` | Audits Claude Code context window consumption across agents, skills, MCP servers, and rules. |
| `continuous-agent-loop` | Patterns for continuous autonomous agent loops with quality gates, evals, and recovery controls. |
| `continuous-learning` | [DEPRECATED - use continuous-learning-v2] Legacy v1 stop-hook skill extractor. |
| `continuous-learning-v2` | Instinct-based learning system that observes sessions via hooks, creates atomic instincts with confidence scoring, and evolves them into skills/commands/agents. |
| `contract-first` | Use when multiple consumers and providers must evolve an API or event schema without field drift, integration surprises, or one side silently redefining the ... |
| `cost-aware-llm-pipeline` | Cost optimization patterns for LLM API usage — model routing by task complexity, budget tracking, retry logic, and prompt caching. |
| `cost-tracking` | Track and report Claude Code token usage, spending, and budgets from the local ECC cost-tracker metrics log. |
| `council` | Convene a four-voice council for ambiguous decisions, tradeoffs, and go/no-go calls. |
| `cpp-coding-standards` | C++ coding standards based on the C++ Core Guidelines (isocpp.github.io). |
| `cpp-testing` | Use only when writing/updating/fixing C++ tests, configuring GoogleTest/CTest, diagnosing failing or flaky tests, or adding coverage/sanitizers. |
| `create-changelog` | Create a CHANGELOG.md following keepachangelog.com conventions with version history backfilled from GitHub releases or git tags. |
| `create-handoff` | Write a handoff file at .turbo/handoff/<YYYY-MM-DD>-<slug>.md capturing current session state — task, status, open decisions, in-flight changes, next step — ... |
| `create-pr` | Create a GitHub pull request with a drafted title and description. |
| `create-project-skills` | Scans an existing codebase and generates project-specific skills that capture inferred conventions such as naming, file organization, framework usage, data a... |
| `create-skill` | Create a new skill or update an existing skill that extends Claude's capabilities with specialized knowledge, workflows, or tool integrations. |
| `create-test-plan` | Analyze what changed and generate a structured test plan at .turbo/test-plan.md covering four escalating levels: basic functionality, complex operations, adv... |
| `create-threat-model` | Analyze a codebase and produce a structured threat model at .turbo/threat-model.md covering assets, trust boundaries, attack surfaces with existing mitigatio... |
| `cv-screener` | Brutally honest CV screening against a specific job description. |
| `dashboard-builder` | Build monitoring dashboards that answer real operator questions for Grafana, SigNoz, and similar platforms. |
| `database-migrations` | Database migration best practices for schema changes, data migrations, rollbacks, and zero-downtime deployments across PostgreSQL, MySQL, and common ORMs (Pr... |
| `data-scraper-agent` | Build a fully automated AI-powered data collection agent for any public source — job boards, prices, news, GitHub, sports, anything. |
| `data-throughput-accelerator` | Use when large data ingestion, backfill, export, ETL, warehouse loading, manifest catch-up, or table synchronization needs to become much faster while preser... |
| `deep-research` | Multi-source deep research using the webgrab CLI (web search + tiered page fetch). |
| `delivery-gate` | Stop hook that blocks Claude from finishing until quality checks pass. |
| `deployment-patterns` | Deployment workflows, CI/CD pipeline patterns, Docker containerization, health checks, rollback strategies, and production readiness checklists for web appli... |
| `design-system` | Use this skill to generate or audit design systems, check visual consistency, and review PRs that touch styling. |
| `dev-team` | Simulate a collaborative dev team session where multiple role-based personas (PM, Architect, Developer, QA) respond to the same problem together in one session. |
| `dmux-workflows` | Multi-agent orchestration using dmux (tmux pane manager for AI agents). |
| `docker-patterns` | Docker and Docker Compose patterns for local development, hardened CLI installer harnesses, container security, networking, volumes, and multi-service orches... |
| `documentation-lookup` | Use up-to-date library and framework docs via Context7 MCP instead of training data. |
| `draft-plan` | Produce an implementation plan at .turbo/plans/<slug>.md. |
| `draft-shells` | Decompose a specification file into shells with YAML frontmatter. |
| `draft-spec` | Guide a collaborative discussion that produces a specification document at .turbo/specs/<slug>.md. |
| `dynamic-workflow-mode` | Design task-local harnesses, eval gates, and reusable skill extraction for Claude dynamic workflow mode and other adaptive agent harnesses. |
| `e2e-testing` | Playwright E2E testing patterns, Page Object Model, configuration, CI/CD integration, artifact management, and flaky test strategies. |
| `ecc-guide` | Guide users through ECC's current agents, skills, commands, hooks, rules, install profiles, and project onboarding by reading the live repository surface bef... |
| `ecc-recipes` | Map a described workflow to the right ECC command-GROUP with run-order and stop condition, and browse all command-group recipe families. |
| `ecc-tools-cost-audit` | Evidence-first ECC Tools burn and billing audit workflow. |
| `enterprise-agent-ops` | Operate long-lived agent workloads with observability, security boundaries, and lifecycle management. |
| `error-handling` | Patterns for robust error handling across TypeScript, Python, and Go. |
| `eval-harness` | Formal evaluation framework for Claude Code sessions implementing eval-driven development (EDD) principles. |
| `evaluate-findings` | Critically assess external feedback (code reviews, AI reviewers, PR comments) and decide which suggestions to apply using adversarial verification. |
| `exa-search` | Neural search via Exa MCP for web, code, and company research. |
| `expand-shell` | Expand a shell into a full implementation plan. |
| `explain-this` | Explain whatever the user is pointing at right now in plain language: a pending question, a piece of code, an error, a command output, or an artifact like a ... |
| `exploratory-test` | Execute multi-level exploratory testing of the app covering basic functionality, complex operations, adversarial testing, and cross-cutting scenarios, plus u... |
| `fal-ai-media` | Unified media generation via fal.ai MCP — image, video, and audio. |
| `fastapi-patterns` | FastAPI best practices covering project structure, Pydantic v2 schemas, dependency injection, async handlers, authentication, authorization, transactional se... |
| `fetch-pr-comments` | Fetch and summarize review feedback and conversation from a GitHub PR (unresolved review threads, review bodies, and PR conversation comments) without making... |
| `ffmpeg-local-video` | Inspect, sample, and cut video LOCALLY with ffmpeg/ffprobe -- no API key, no upload, nothing leaves the machine; Claude reads the extracted frames itself wit... |
| `finalize` | Run the post-implementation quality assurance workflow including tests, code polishing, review, and commit. |
| `find-dead-code` | Find dead code using parallel subagent analysis and optional CLI tools, treating code only referenced from tests as dead. |
| `find-skills` | Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express ... |
| `flox-environments` | Create reproducible, cross-platform (macOS/Linux) development environments with Flox, a declarative Nix-based environment manager. |
| `frontend-a11y` | Accessibility patterns for React and Next.js - semantic HTML, ARIA attributes, form labelling, keyboard navigation, focus management and screen-reader support. |
| `frontend-design` | Create distinctive, production-grade frontend interfaces with high design quality. |
| `frontend-design-direction` | Set an ECC-specific frontend design direction for production UI work. |
| `frontend-patterns` | Frontend development patterns for React, Next.js, state management, performance optimization, and UI best practices. |
| `frontend-slides` | Create stunning, animation-rich HTML presentations from scratch or by converting PowerPoint files. |
| `gateguard` | Fact-forcing gate that blocks Edit/Write/Bash (including MultiEdit) and demands concrete investigation (importers, data schemas, user instruction) before all... |
| `generating-python-installer` | Commercial-grade Python installer expert for Windows: Nuitka extreme compilation, dist slimming, DLL footprint analysis, and Inno Setup packaging to ship the... |
| `github-ops` | GitHub repository operations, automation, and management. |
| `github-voice` | Shared writing style rules for GitHub-facing output (PR comments, PR descriptions, PR titles). |
| `git-workflow` | Git workflow patterns including branching strategies, commit conventions, merge vs rebase, conflict resolution, and collaborative development best practices ... |
| `golang-patterns` | Idiomatic Go patterns, best practices, and conventions for building robust, efficient, and maintainable Go applications. |
| `golang-testing` | Go testing patterns including table-driven tests, subtests, benchmarks, fuzzing, and test coverage. |
| `graphify` | Use for any question about a codebase, its architecture, file relationships, or project content — especially when graphify-out/ exists, where the question sh... |
| `growth-log` | Use after a complex task, failure, or when reviewing what was learned. |
| `gsd-add-tests` | Generate tests for a completed phase based on UAT criteria and implementation |
| `gsd-ai-integration-phase` | Generate an AI-SPEC.md design contract for phases that involve building AI systems. |
| `gsd-audit-fix` | Autonomous audit-to-fix pipeline — find issues, classify, fix, test, commit |
| `gsd-audit-milestone` | Audit milestone completion against original intent before archiving |
| `gsd-audit-uat` | Cross-phase audit of all outstanding UAT and verification items |
| `gsd-autonomous` | Run all remaining phases autonomously — discuss→plan→execute per phase |
| `gsd-capture` | Capture ideas, tasks, notes, and seeds to their destination |
| `gsd-cleanup` | Archive accumulated phase directories from completed milestones |
| `gsd-code-review` | Review source files changed during a phase for bugs, security issues, and code quality problems |
| `gsd-complete-milestone` | Archive completed milestone and prepare for next version |
| `gsd-config` | Configure GSD settings — workflow toggles, advanced knobs, integrations, and model profile |
| `gsd-debug` | Systematic debugging with persistent state across context resets |
| `gsd-discuss-phase` | Gather phase context through adaptive questioning before planning. |
| `gsd-docs-update` | Generate or update project documentation verified against the codebase |
| `gsd-eval-review` | Audit an executed AI phase's evaluation coverage and produce an EVAL-REVIEW.md remediation plan. |
| `gsd-execute-phase` | Execute all plans in a phase with wave-based parallelization |
| `gsd-explore` | Socratic ideation and idea routing — think through ideas before committing to plans |
| `gsd-extract-learnings` | Extract decisions, lessons, patterns, and surprises from completed phase artifacts |
| `gsd-forensics` | Post-mortem investigation for failed GSD workflows — diagnoses what went wrong. |
| `gsd-graphify` | Build, query, and inspect the project knowledge graph in .planning/graphs/ |
| `gsd-health` | Diagnose planning directory health and optionally repair issues |
| `gsd-help` | Show available GSD commands and usage guide |
| `gsd-import` | Ingest external plans with conflict detection against project decisions before writing anything. |
| `gsd-inbox` | Triage and review open GitHub issues and PRs against project templates and contribution guidelines. |
| `gsd-ingest-docs` | Bootstrap or merge a .planning/ setup from existing ADRs, PRDs, SPECs, and docs in a repo. |
| `gsd-manager` | Interactive command center for managing multiple phases from one terminal |
| `gsd-map-codebase` | Analyze codebase with parallel mapper agents to produce .planning/codebase/ documents |
| `gsd-milestone-summary` | Generate a comprehensive project summary from milestone artifacts for team onboarding and review |
| `gsd-mvp-phase` | Plan a phase as a vertical MVP slice — user story, SPIDR splitting, then plan-phase |
| `gsd-new-milestone` | Start a new milestone cycle — update PROJECT.md and route to requirements |
| `gsd-new-project` | Initialize a new project with deep context gathering and PROJECT.md |
| `gsd-ns-context` | GSD namespace router for codebase intelligence. |
| `gsd-ns-ideate` | GSD namespace router for ideation & capture. |
| `gsd-ns-manage` | GSD namespace router for project management & session control. |
| `gsd-ns-project` | GSD namespace router for project & milestone lifecycle. |
| `gsd-ns-review` | GSD namespace router for quality, review & debugging. |
| `gsd-ns-workflow` | GSD namespace router for the phase pipeline. |
| `gsd-pause-work` | Create context handoff when pausing work mid-phase |
| `gsd-phase` | CRUD for phases in ROADMAP.md — add, insert, remove, or edit phases |
| `gsd-plan-phase` | Create detailed phase plan (PLAN.md) with verification loop |
| `gsd-plan-review-convergence` | Cross-AI plan convergence loop — replan with review feedback until no HIGH concerns remain. |
| `gsd-pr-branch` | Create a clean PR branch by filtering out .planning/ commits — ready for code review |
| `gsd-profile-user` | Generate developer behavioral profile and create Claude-discoverable artifacts |
| `gsd-progress` | Check progress, advance workflow, or dispatch freeform intent — the unified GSD situational command |
| `gsd-quick` | Execute a quick task with GSD guarantees (atomic commits, state tracking) but skip optional agents; add --inline for a trivial one-sentence task that needs n... |
| `gsd-resume-work` | Resume work from previous session with full context restoration |
| `gsd-review` | Request cross-AI peer review of phase plans from external AI CLIs |
| `gsd-review-backlog` | Review and promote backlog items to active milestone |
| `gsd-secure-phase` | Retroactively verify threat mitigations for a completed phase |
| `gsd-ship` | Create PR, run review, and prepare for merge after verification passes |
| `gsd-sketch` | Sketch UI/design ideas with throwaway HTML mockups, or propose what to sketch next (frontier mode) |
| `gsd-spec-phase` | Clarify WHAT a phase delivers with ambiguity scoring; produces a SPEC.md before discuss-phase. |
| `gsd-spike` | Spike an idea through experiential exploration, or propose what to spike next (frontier mode) |
| `gsd-stats` | Display project statistics — phases, plans, requirements, git metrics, and timeline |
| `gsd-surface` | Toggle which skills are surfaced — apply a profile, list, or disable a cluster without reinstall |
| `gsd-thread` | Manage persistent context threads for cross-session work |
| `gsd-ui-phase` | Generate UI design contract (UI-SPEC.md) for frontend phases |
| `gsd-ui-review` | Retroactive 6-pillar visual audit of implemented frontend code |
| `gsd-ultraplan-phase` | [BETA] Offload plan phase to Claude Code's ultraplan cloud; review in browser and import back. |
| `gsd-undo` | Safe git revert. |
| `gsd-update` | Update GSD to latest version with changelog display |
| `gsd-validate-phase` | Retroactively audit and fill Nyquist validation gaps for a completed phase |
| `gsd-verify-work` | Validate built features through conversational UAT |
| `gsd-workspace` | Manage GSD workspaces — create, list, or remove isolated workspace environments |
| `gsd-workstreams` | Manage parallel workstreams — list, create, switch, status, progress, complete, and resume |
| `hermes-imports` | Convert local Hermes operator workflows into sanitized ECC skills and release-pack artifacts. |
| `hexagonal-architecture` | Design, implement, and refactor Ports & Adapters systems with clear domain boundaries, dependency inversion, and testable use-case orchestration across TypeS... |
| `hookify-rules` | This skill should be used when the user asks to create a hookify rule, write a hook rule, configure hookify, add a hookify rule, or needs guidance on hookify... |
| `hub` | Entry-point router for a large skill library. |
| `humanizer` | Rewrite AI-sounding text so it reads like the writer without changing what it says. |
| `impeccable` | Use when the user wants to design, redesign, shape, critique, audit, polish, clarify, distill, harden, optimize, adapt, animate, colorize, extract, or otherw... |
| `implement` | Load code-style and task-specific skills, make the change described by the current context, then run /finalize for QA and commit. |
| `implement-improvements` | Validate improvements from .turbo/improvements.md, recommend a working set tailored to what's in the backlog, and run one lane: direct fixes, investigation, ... |
| `implement-plan` | Execute an implementation plan file produced by /draft-plan, /turboplan, or /expand-shell. |
| `inherit-legacy-style` | Legacy-project style inheritance skill. |
| `initialize-project` | Analyze a project's codebase and documentation to generate three profile docs — CODING_STANDARDS.md, ARCHITECTURE.md, and DEVELOPMENT_PRACTICES.md — saved to... |
| `intent-driven-development` | Turn ambiguous or high-impact product and engineering changes into scoped, verifiable acceptance criteria before or alongside implementation. |
| `interpret-feedback` | Interpret third-party feedback by running parallel internal and peer interpretations to surface intent, correctness concerns, and ambiguities. |
| `investigate` | Systematically investigate bugs, test failures, build errors, performance issues, or unexpected behavior by cycling through characterize-isolate-hypothesize-... |
| `iterative-retrieval` | Pattern for progressively refining context retrieval to solve the subagent context problem. |
| `j-space` | Use this skill to establish and operate the model's inner workspace — the J-space — for any task that needs more than fluent output: multi-step or chained re... |
| `knowledge-ops` | Knowledge base management, ingestion, sync, and retrieval across multiple storage layers (local files, MCP memory, vector stores, Git repos). |
| `kubernetes-patterns` | Kubernetes workload patterns, resource management, RBAC, probes, autoscaling, ConfigMap/Secret handling, and kubectl debugging for production-grade deployments. |
| `latency-critical-systems` | Use for latency-sensitive systems such as realtime dashboards, market data, streaming agents, execution gateways, queues, caches, or HFT-like infrastructure ... |
| `living-docs-governance` | Keep a long-lived project's documentation from rotting by assigning existing project docs clear constitution, map, status, and history roles, then wiring the... |
| `loop-design-check` | Design a goal-oriented agent loop, and review it for the ways loops go wrong — spinning and burning tokens, Goodhart-gaming the verifier, or running a wrong ... |
| `make-interfaces-feel-better` | Apply concrete design-engineering details that make interfaces feel polished. |
| `map-codebase` | Deep architecture report that fans out parallel inspections across different aspects of the codebase (structure, tech stack, APIs, patterns, data flow, depen... |
| `market-research` | Conduct market research, competitive analysis, investor due diligence, and industry intelligence with source attribution and decision-oriented summaries. |
| `mcp-server-patterns` | Build MCP servers with Node/TypeScript SDK — tools, resources, prompts, Zod validation, stdio vs Streamable HTTP. |
| `memory` | Save and recall information across sessions. |
| `migrate-turbo-files` | Migrate legacy files in .turbo/ to current formats. |
| `ml-adoption-playbook` | End-to-end methodology for AI agents and software engineers to add machine learning algorithms to existing non-ML codebases. |
| `mle-workflow` | Production machine-learning engineering workflow for data contracts, reproducible training, model evaluation, deployment, monitoring, and rollback. |
| `motion-advanced` | Advanced motion patterns for React / Next.js — drag & drop, gestures, text animations, SVG path drawing, custom hooks, imperative sequences (useAnimate), loa... |
| `motion-foundations` | Motion tokens, spring presets, performance rules, device adaptation, accessibility enforcement, and SSR safety for React / Next.js using motion/react. |
| `motion-patterns` | Production-ready animation patterns for React / Next.js — button, modal, toast, stagger, page transitions, exit animations, scroll, and layout — built on mot... |
| `motion-ui` | Production-ready UI motion system for React/Next.js. |
| `nanoclaw-repl` | Operate and extend NanoClaw v2, ECC's zero-dependency session-aware REPL built on claude -p. |
| `nextjs-turbopack` | Next.js 16+ and Turbopack — incremental bundling, FS caching, dev speed, and when to use Turbopack vs webpack. |
| `note-improvement` | Capture an out-of-scope improvement opportunity so it doesn't get lost. |
| `nutrient-document-processing` | Process, convert, OCR, extract, redact, sign, and fill documents using the Nutrient DWS API. |
| `odysseus` | Use when the user asks Claude Code to read or write Odysseus data (todos, email, calendar, memory, documents) or to launch/monitor/stop a Cookbook model-serv... |
| `onboard` | Developer onboarding guide that composes architecture mapping, tooling review, and agentic setup review with setup, troubleshooting, and next-steps agents to... |
| `opensource-pipeline` | Open-source pipeline: fork, sanitize, and package private projects for safe public release. |
| `orch-add-feature` | Orchestrate building a brand-new feature end to end — research, plan, TDD implementation, review, and gated commit — by delegating each phase to the matching... |
| `orch-build-mvp` | Orchestrate bootstrapping a working MVP from a design or spec document — ingest the doc, plan thin vertical slices, scaffold the first end-to-end slice, then... |
| `orch-change-feature` | Orchestrate altering an existing, working feature to new desired behavior — update its tests to the new spec, change the implementation to match, review, and... |
| `orch-fix-defect` | Orchestrate fixing a bug — reproduce it as a failing regression test, fix to green, review, and gated commit — by delegating each phase to the matching ECC a... |
| `orch-pipeline` | Shared orchestration engine for the orch-* skill family. |
| `orch-refine-code` | Orchestrate a behavior-preserving refactor — confirm tests are green, restructure without changing behavior, keep tests green, review, and gated commit. |
| `parallel-execution-optimizer` | Use when the user wants a task done much faster through parallel work, concurrent agents, batched tool calls, isolated worktrees, or many independent verific... |
| `pick-next-issue` | Fetch and rank open GitHub issues by community engagement, present the top 3 candidates, and plan implementation for the selected issue. |
| `pick-next-shell` | Pick the next shell whose dependencies are satisfied and carry it through planning: expand, refine, self-improve, halt. |
| `plan-canvas` | Open plans and HTML artifacts in a local browser canvas where the human annotates elements, chats, and approves or requests changes without leaving the page. |
| `plankton-code-quality` | Write-time code quality enforcement using Plankton — auto-formatting, linting, and Claude-powered fixes on every file edit via hooks. |
| `plan-orchestrate` | Read a plan document, decompose it into steps, design a per-step agent chain from the ECC catalogue, and emit ready-to-paste /orchestrate custom prompts. |
| `polish-code` | Stage, format, lint, test, review, smoke test, and re-run itself until stable. |
| `ponytail` | Forces the laziest solution that actually works, simplest, shortest, most minimal. |
| `ponytail-audit` | Whole-repo audit for over-engineering. |
| `ponytail-debt` | Harvest every `ponytail:` comment in the codebase into a debt ledger, so the deliberate shortcuts and deferrals ponytail leaves behind get tracked instead of... |
| `ponytail-gain` | Show ponytail's measured impact as a compact scoreboard: less code, less cost, more speed, from the benchmark medians. |
| `ponytail-help` | Quick-reference card for all ponytail modes, skills, and commands. |
| `ponytail-review` | Code review focused exclusively on over-engineering. |
| `postgres-patterns` | PostgreSQL database patterns for query optimization, schema design, indexing, and security. |
| `preview` | Stand up the project's live app and hand it to the user to try a change firsthand, then gate on their verdict before continuing. |
| `prisma-patterns` | Prisma ORM patterns for TypeScript backends — schema design, query optimization, transactions, pagination, and critical traps like updateMany returning count... |
| `product-capability` | Translate PRD intent, roadmap asks, or product discussions into an implementation-ready capability plan that exposes constraints, invariants, interfaces, and... |
| `production-audit` | Local-evidence production readiness audit for shipped apps, pre-launch reviews, post-merge checks, and "what breaks in prod?" questions without sending repo ... |
| `product-lens` | Use this skill to validate the "why" before building, run product diagnostics, and pressure-test product direction before the request becomes an implementati... |
| `project-flow-ops` | Operate execution flow across GitHub and Linear by triaging issues and pull requests, linking active work, and keeping GitHub public-facing while Linear rema... |
| `prompt-master` | Generates optimized prompts for AI tools. |
| `prompt-optimizer` | Analyze a draft prompt, critique it, match it to available skills, commands and agents, and output a complete optimized prompt ready to paste and run. |
| `pxpipe` | Reduce Claude Code input-token usage via the pxpipe local proxy, which re-renders bulky request context (system prompt, tool docs, old collapsed history, lar... |
| `python-patterns` | Pythonic idioms, PEP 8 standards, type hints, and best practices for building robust, efficient, and maintainable Python applications. |
| `python-testing` | Python testing strategies using pytest, TDD methodology, fixtures, mocking, parametrization, and coverage requirements. |
| `pytorch-patterns` | PyTorch deep learning patterns and best practices for building robust, efficient, and reproducible training pipelines, model architectures, and data loading. |
| `raising-ambition` | Use when the user asks to be more ambitious, think bigger, aim higher, or level up a task or prompt they are about to hand to a model or agent - including "w... |
| `ralphinho-rfc-pipeline` | RFC-driven multi-agent DAG execution pattern with quality gates, merge queues, and work unit orchestration. |
| `react-native-patterns` | React Native and Expo app patterns — Expo Router navigation, state separation (server/client/route/form), TanStack Query data fetching with Zod, performant l... |
| `react-patterns` | React 18/19 patterns including hooks discipline, server/client component boundaries, Suspense + error boundaries, form actions, data fetching, state manageme... |
| `react-performance` | React and Next.js performance optimization patterns adapted from Vercel Engineering's React Best Practices (https://github.com/vercel-labs/agent-skills). |
| `react-testing` | React component testing with React Testing Library, Vitest/Jest, MSW for network mocking, accessibility assertions with axe, and the decision boundary betwee... |
| `recall-reasoning` | Recall the reasoning behind a past change by locating the Claude Code transcript that produced it. |
| `recsys-pipeline-architect` | Design composable recommendation, ranking, and feed pipelines using the six-stage Source→Hydrator→Filter→Scorer→Selector→SideEffect framework popularized by ... |
| `recursive-decision-ledger` | Use when the user asks for repeated rollouts, marked decision processes, high-dimensional search, stochastic optimization, local-optima exploration, ensemble... |
| `redis-patterns` | Redis data structure patterns, caching strategies, distributed locks, rate limiting, pub/sub, and connection management for production applications. |
| `refine-plan` | Iteratively review and revise a planning artifact until no new findings survive evaluation. |
| `regex-vs-llm-structured-text` | Decision framework for choosing between regex and LLM when parsing structured text — start with regex, add LLM only for low-confidence edge cases. |
| `reply-to-pr-conversation` | Draft, confirm, and post a single conversational reply to GitHub PR conversation comments (issue comments). |
| `reply-to-pr-threads` | Draft, confirm, and post replies to GitHub PR review threads. |
| `repo-cleanup` | Use when a repository needs cleanup of dead code, build artifacts, unused dependencies, outdated docs, or stale tests - provides safe cleanup workflows, vali... |
| `repo-scan` | Bootstrap pointer that installs the external repo-scan skill from a pinned, reviewable commit. |
| `research-ops` | Evidence-first current-state research workflow for ECC. |
| `resolve-findings` | Choose an implementation path (direct or plan) for evaluated findings and dispatch it. |
| `resolve-pr-comments` | Evaluate, fix, answer, and reply to GitHub pull request review comments and conversation comments. |
| `reverse-engineer-anything` | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA. |
| `review-agentic-setup` | Detect agentic coding infrastructure in a project: CLAUDE.md, AGENTS.md, installed skills, MCP servers, hooks, and cross-tool compatibility (Claude Code and ... |
| `review-code` | Review code for bugs, security vulnerabilities, API misuse, consistency issues, simplicity problems, or test coverage gaps by running internal reviews and a ... |
| `review-dependencies` | Detect package managers and discover outdated or vulnerable dependencies. |
| `review-plan` | Review a planning artifact (plan, shells, or spec) by running internal and peer reviews in parallel and returning combined findings. |
| `review-pr` | Review a pull request by fetching PR comments, running a comprehensive code review, evaluating findings, and dispatching to implementation. |
| `review-tooling` | Detect what dev tooling infrastructure a project has and flag gaps across linters, formatters, pre-commit hooks, test runners, and CI/CD pipelines. |
| `ruflo` | Ruflo is a multi-agent orchestration platform for AI coding agents (Claude Code, Cursor, Codex, Copilot, Gemini, Amp, +12 more). |
| `rules-distill` | Scan skills to extract cross-cutting principles and distill them into rules — append, revise, or create new rule files. |
| `rust-patterns` | Idiomatic Rust patterns, ownership, error handling, traits, concurrency, and best practices for building safe, performant applications. |
| `rust-testing` | Rust testing patterns including unit tests, integration tests, async testing, property-based testing, mocking, and coverage. |
| `safety-guard` | Use this skill to prevent destructive operations when working on production systems or running agents autonomously. |
| `scientific-pkg-gget` | gget CLI and Python workflow for quick genomic database queries, sequence lookup, BLAST-style searches, enrichment checks, and reproducible bioinformatics ev... |
| `scientific-thinking-literature-review` | Systematic literature-review workflow for academic, biomedical, technical, and scientific topics, including search planning, source screening, synthesis, cit... |
| `scientific-thinking-scholar-evaluation` | Structured scholarly-work evaluation for papers, proposals, literature reviews, methods sections, evidence quality, citation support, and research-writing fe... |
| `search-first` | Research-before-coding workflow. |
| `security-bounty-hunter` | Hunt for exploitable, bounty-worthy security issues in repositories. |
| `security-review` | Use this skill when adding authentication, handling user input, working with secrets, creating API endpoints, or implementing payment/sensitive features. |
| `security-scan` | Scan your Claude Code configuration (.claude/ directory) for security vulnerabilities, misconfigurations, and injection risks using AgentShield. |
| `self-improve` | Extract lessons from the current session and route them to the appropriate knowledge layer (project AGENTS.md, auto memory, existing skills, or new skills). |
| `ship` | Commit, push, and optionally create or update a PR for the current staged changes. |
| `simplify-code` | Run a multi-agent review of changed files for reuse, quality, efficiency, clarity, and altitude issues followed by automated fixes. |
| `simplify-docs` | Run a multi-agent review of code comments and markdown documentation for unnecessary content, then fix the issues. |
| `skill-comply` | Visualize whether skills, rules, and agent definitions are actually followed — auto-generates scenarios at 3 prompt strictness levels, runs agents, classifie... |
| `skill-scout` | Search existing local, marketplace, GitHub, and web skill sources before creating a new skill. |
| `skill-stocktake` | Use when auditing Claude skills and commands for quality. |
| `smoke-test` | Launch the app and hands-on verify that it works by interacting with it. |
| `snn-kernel-profiling` | Profile the SNDL spiking-neural-data-lake stack — GeNN/pygenn CUDA kernels, torch NORD_GPU paths, and the live brain daemon — to find where time actually goes. |
| `spec-kit` | Spec-Driven Development (SDD) via GitHub Spec Kit — the default for real builds. |
| `speckit-analyze` | Non-destructive cross-artifact consistency and quality analysis across spec.md, plan.md and tasks.md. |
| `speckit-checklist` | Generate a requirements-quality checklist for the current feature - \"unit tests for English\". |
| `speckit-clarify` | Identify underspecified areas in the current feature spec by asking up to 5 highly targeted clarification questions and encoding answers back into the spec. |
| `speckit-constitution` | Create or update the project constitution from interactive or provided principle inputs, ensuring all dependent templates stay in sync. |
| `speckit-converge` | Assess the current codebase against the feature's spec, plan, and tasks, then append any remaining unbuilt work as new tasks to tasks.md so implement can com... |
| `speckit-implement` | Execute the implementation plan by working through every task in tasks.md phase by phase, respecting dependencies and [P] parallel markers, and marking each ... |
| `speckit-plan` | Execute the implementation planning workflow using the plan template to generate design artifacts. |
| `speckit-specify` | Create or update the feature specification from a natural language feature description. |
| `speckit-tasks` | Generate an actionable, dependency-ordered tasks.md from the feature's existing design artifacts (spec, plan, data-model, contracts). |
| `speckit-taskstoissues` | Convert existing tasks into actionable, dependency-ordered GitHub issues for the feature based on available design artifacts. |
| `split-and-ship` | Execute an approved split plan, shipping each change group separately as its own branch and PR or as sequential commits on the current branch. |
| `stage` | Stage implementation changes for commit with precise file selection. |
| `stage-commit` | Stage files and create a commit in one step with a message matching existing commit style; optionally push too. |
| `strategic-compact` | Suggests manual context compaction at logical intervals to preserve context through task phases rather than arbitrary auto-compaction. |
| `survey-patterns` | Survey the codebase for analogous features, reusable utilities, and existing patterns relevant to a proposed change. |
| `system-prompt-archive` | Reference library of real, extracted system prompts and tool definitions from shipping AI products (Claude, ChatGPT/GPT, Gemini, Grok, Cursor, Windsurf, Devi... |
| `task-observer` | Monitors task execution for skill improvement opportunities. |
| `tdd-workflow` | Use this skill when writing new features, fixing bugs, or refactoring code. |
| `team-agent-orchestration` | Run team-based orchestration for agent squads using work items, ownership, agent Kanban, merge gates, and control pane handoffs. |
| `team-builder` | Interactive agent picker for composing and dispatching parallel teams. |
| `terminal-opener` | Open an executable and its argument array in a visible terminal window through a reusable, shell-free launch plan with dry-run, JSON, capability detection, d... |
| `terminal-ops` | Evidence-first repo execution workflow for ECC. |
| `thinking-map-territory` | When a claim, doc, test, metric, or assumption conflicts with observed behavior, stop theorizing from the map and verify the live code or data; let territory... |
| `thinking-pre-mortem` | Before committing to a plan or launch, assume it already failed and reason backward through concrete causes â€” convert failure paths into mitigations, gates... |
| `thinking-red-team` | For authorized security review of code, auth, or APIs you control, model the attacker, map the attack surface, and report only findings with a reproducible e... |
| `thinking-steel-manning` | Before rejecting a proposal or reflexively agreeing, build the strongest faithful opposing case, state agreement conditions, then update or reaffirm. |
| `token-budget-advisor` | Offers the user an informed choice about how much response depth to consume before answering. |
| `turboplan` | Analyze task complexity and route to a mode by artifact: direct fix for clear-scope changes, plan file when the approach needs to be written down, or spec an... |
| `ui-demo` | Record polished UI demo videos using Playwright. |
| `uncloud` | Use when managing an Uncloud cluster — deploying services, configuring Caddy ingress, adding static proxy routes for non-cluster devices, publishing ports, s... |
| `understand-change` | Teach the user to deeply understand a change through interactive tutoring: restating understanding, drilling into why/what/how, and quizzing until mastery. |
| `unified-memory` | Share durable, inspectable context and handoffs between Claude, Codex, Hermes, Cursor, OpenCode, and other agents through the local ECC Memory Vault. |
| `unlazy` | Enforces completion discipline for substantial autonomous work by writing acceptance gates before execution, decomposing work with the Depth Tree, running ap... |
| `update-changelog` | Update the Unreleased section of CHANGELOG.md based on current changes. |
| `update-dependencies` | Upgrade project dependencies with breaking change research for major version updates. |
| `update-pr` | Update an existing GitHub pull request's title and description to reflect the current state of the branch. |
| `update-turbo` | Update installed Turbo skills from the local repo with a dynamic changelog, conflict resolution for customized skills, and guided user experience. |
| `user-experience` | Apply a UX lens to a user-facing change: whether it serves the user's real goal and whether the path through it holds together, using the Understanding, Brid... |
| `verification-loop` | A comprehensive verification system for Claude Code sessions. |
| `video-analysis` | CLOUD video understanding via the Volcengine ARK API. |
| `video-editing` | AI-assisted video editing workflows for cutting, structuring, and augmenting real footage. |
| `vite-patterns` | Vite build tool patterns including config, plugins, HMR, env variables, proxy setup, SSR, library mode, dependency pre-bundling, and build optimization. |
| `webgrab` | ALL web retrieval and scraping, in one skill (scrapling-official merged in 2026-10-25). |
| `windows-desktop-e2e` | E2E testing for Windows native desktop apps (WPF, WinForms, Win32/MFC, Qt) using pywinauto and Windows UI Automation. |
| `workspace-surface-audit` | Audit the active repo, MCP servers, plugins, connectors, env surfaces, and harness setup, then recommend the highest-value ECC-native skills, hooks, agents, ... |
| `x-api` | X/Twitter API integration for posting tweets, threads, reading timelines, search, and analytics. |
