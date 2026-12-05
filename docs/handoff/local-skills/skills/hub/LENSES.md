# hub lenses

Lookup tables split out of `SKILL.md` so the router stays a router. The **deciders**
stay in SKILL.md — this file is the catalog they point at.

Read this when SKILL.md's decider says a lens applies and you need the specific skill.

---

## Reasoning lens — composes WITH a route, never replaces it

Orthogonal to task shape: these change *how* the work is done. Load at most one.

| Signal | Lens |
|---|---|
| claim/doc/test/metric contradicts observed behavior | `thinking-map-territory` |
| before committing to a plan, launch, or migration | `thinking-pre-mortem` |
| about to reject a proposal, or reflexively agreeing | `thinking-steel-manning` |
| authorized security review of code you control | `thinking-red-team` |
| multi-step reasoning, long-horizon, "think harder" | `j-space` |
| long multi-part task, work returned half-done, gates | `unlazy` |
| ambiguous decision, tradeoff, go/no-go | `council` |
| multi-session multi-PR roadmap | `blueprint` |
| before writing custom code | `search-first` |
| thorough cited research | `deep-research` |
| ambiguous/high-impact change needs acceptance criteria | `intent-driven-development` |
| a workflow needs a formal eval before it is trusted | `eval-harness` |
| after a non-trivial task, rate the output | `agent-self-evaluation` |
| after a complex task or failure, extract reusable patterns | `growth-log` |
| an agent run failed and needs diagnosis, not a retry | `agent-introspection-debugging` |
| session approaching a phase boundary, compact deliberately | `strategic-compact` |
| a subagent lacks context; retrieval must be refined | `iterative-retrieval` |
| repeated rollouts, stochastic search, local optima | `recursive-decision-ledger` |
| capture session lessons as instincts, promote to skills | `continuous-learning-v2` |
| one problem, want PM/architect/dev/QA perspectives at once | `dev-team` |
| human should annotate a plan or HTML artifact in a browser | `plan-canvas` |
| validate the "why" before building; product diagnostics | `product-lens` |

**Deliberately unrouted:** `ponytail` (Tier 0 hook, always on, not selectable) and
`council-multi-model` (archived 2026-11-06, D-399: it called Codex). Do not "fix" these.

---

## Process discipline — superpowers

**Decider (also in SKILL.md):** `.planning/` or `.specify/` present -> that family's
stage skill wins. Methodology-free, or the family has no skill for this stage ->
superpowers.

| Signal | Skill |
|---|---|
| explore the problem before building | `superpowers:brainstorming` |
| write a plan | `superpowers:writing-plans` |
| execute an approved plan | `superpowers:executing-plans` |
| debug methodically (vs ad-hoc) | `superpowers:systematic-debugging` |
| test-first | `superpowers:test-driven-development` |
| confirm done before claiming done | `superpowers:verification-before-completion` |
| request / act on review | `superpowers:requesting-code-review`, `superpowers:receiving-code-review` |
| fan out subagents | `superpowers:dispatching-parallel-agents`, `superpowers:subagent-driven-development` |
| isolate work in a git worktree | `superpowers:using-git-worktrees` |
| wrap up a branch | `superpowers:finishing-a-development-branch` |
| author a new skill | `superpowers:writing-skills` |

`using-superpowers` is Tier 0 (hook-injected into every subagent), not routable.
