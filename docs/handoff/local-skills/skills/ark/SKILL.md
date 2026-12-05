---
name: ark
description: ARK (https://github.com/atripati/ark) is installed as a working agent runtime at ~\ark\. Use it to DELEGATE expensive multi-step agent tasks (tool use, code that needs verification, GitHub research, web search synthesis) so they run on cheap Haiku for tool calls and only escalate to Sonnet for reasoning — typically 3-5× cheaper than running everything in the foreground Claude session. Trigger this skill when the user asks to "run as an ARK agent", "delegate to ARK", or when a task fits ARK's sweet spot (5+ tool calls, code-with-verification, research-with-ranking) AND the user wants cost savings. Also use for ARK source / agent.yaml / governor / memory questions.
---

# ARK as a delegate-able agent runtime

ARK is installed at `~\ark\`. The skill at `~/.claude/skills/ark/` is the reference digest. The actual runtime lives at the install location.

## How ARK saves tokens (the actual mechanism)

ARK is not transparent to this Claude Code session. It is a **separate agent process** Claude can hand work off to. When you delegate to ARK:

1. ARK runs the task in its own process, calling Anthropic API directly
2. Tool-call steps route to **Haiku** (much cheaper)
3. Reasoning / synthesis steps route to **Sonnet** (only when needed)
4. Output is verified before return (compile / test / lint for code)
5. ARK Memory persists across runs so the second invocation is smarter than the first

For a task with N tool calls and one final reasoning pass, ARK's bill is roughly `N × Haiku + 1 × Sonnet`, versus the foreground session's `(N+1) × Sonnet`. At current pricing that's typically a 3-5× reduction for tool-heavy workloads.

**Important:** the savings accrue to your `ANTHROPIC_API_KEY` budget (raw API spend), not to Claude Code subscription usage. ARK calls the API directly.

## When to delegate to ARK

| Task shape | Delegate? | Why |
|---|---|---|
| Multi-step GitHub research ("top N repos that...") | Yes | Search intelligence + ranking + cheap tool calls |
| Code that needs to actually compile and run | Yes | Code verification pipeline catches broken output |
| Web research with synthesis | Yes | Multiple searches at Haiku cost, one Sonnet summary |
| "Find X and explain Y" workflows | Yes | Classic ARK sweet spot |
| Single-shot writing / editing | No | No tools to call; overhead exceeds savings |
| Conversational back-and-forth | No | ARK is batch; doesn't fit chat |
| Anything < 3 expected steps | No | Setup cost not worth it |

## How to invoke

```bash
cd ~\ark
./ark-run.sh "your task here"                              # Runtime + Memory (recommended)
go run ./cmd/ark run agent-anthropic.yaml --task "..."     # Runtime only
go run ./cmd/ark bench|demo|demo-learn                     # Sanity-check ARK works
```

`./ark-run.sh` uses `agent-anthropic.yaml` (Anthropic-configured). Writes require `--allow-write`; `--dry-run` simulates.

Prerequisites verified on first run: Go 1.22+, Python 3.9+, `ANTHROPIC_API_KEY`. Optional: `GITHUB_TOKEN` (GitHub tool rate limits), `BRAVE_API_KEY` (web search).

## Pre-digested reference (when answering ARK questions, not delegating)

### Run
```bash
./ark-run.sh "task"                              # Runtime + Memory
go run ./cmd/ark bench|demo|demo-learn           # demos, no keys needed
go run ./cmd/ark run agent.yaml --task "..."     # runtime only
cd ark-memory && pip install -e . && pytest      # memory package
```

### agent.yaml schema (essentials)

```yaml
model:
  provider: anthropic          # anthropic | openai | ollama
  name: claude-3-5-sonnet-20241022
  max_tokens: 4096
  strategy: cost_optimized      # single | cost_optimized | quality_first
  fast_model: claude-3-5-haiku-20241022
  strong_model: claude-3-5-sonnet-20241022

context:
  total_tokens: 200000
  strategy: adaptive
  tool_budget: 10%
  memory_budget: 10%
  conversation_budget: 35%
  max_steps: 5
  timeout_seconds: 180

memory:
  backend: file
  path: "./ark-memory.json"

tools:
  - name: get_weather
    type: http
    method: GET
    uri: "https://api.openweathermap.org/data/2.5/weather?q={city}&appid=${KEY}"
    params: [city]
    write: false                # true requires --allow-write
```

Working example: `agent.yaml`. Anthropic-configured copy: `agent-anthropic.yaml`. Validation: `pkg/config/config.go`.

### Subsystems (one line + where to dig)

- **Cognitive governor** (`pkg/governor/`) — classifies task, predicts failure, picks model, verifies output. Variable confidence: 88% grounded / 75% pure reasoning / 50% ungrounded; <60% forces strong model next step. Files: `registry.go`, `verifier.go`, `intelligence.go`, `adapter.go`.
- **Per-step router** (`pkg/router/`) — `tool_call` → fast model; reasoning → strong model. Failures permanently promote a step type to strong. State persists in `ark-router-learning.json`.
- **Context engine** (`pkg/context/`) — 6-signal tool ranking: relevance 50%, success 20%, confidence 5% (capped 0.80), cost −10%, latency −5%, memory bonus up to +10%. New tools get +0.15 exploration bonus.
- **Code verification** (`pkg/runtime/verify.go`, `quality.go`) — extract → auto-fix → structural lint → constraint check → compile → execute (10s timeout) → auto smoke tests → lint. Two retries with strong model, then hard fail.
- **Search intelligence** (`pkg/tools/github.go`) — 7 phases: query intelligence, retrieval, language filter, junk filter, 3-tier semantic scoring (2.0× / 0.3× / 0.01×), diversity guard (max 2 per owner), simplify.
- **Cost attribution** (`pkg/cost/`) — every step has a dollar amount; feeds back into tool ranking.
- **ARK Memory** (`ark-memory/ark_memory/`) — Python package. SQLite persistence, cosine semantic search, time decay, namespace isolation, dedup. `agent.py` (remember/recall/context/forget), `store.py`, `embeddings.py`, `experience.py`, `collector.py`, `types.py`.

### Built-in tools

| Category | Tool names | Source |
|---|---|---|
| GitHub | list_repos, get_repo, list_issues, create_issue, list_pulls, get_user, search_repos | `pkg/tools/github.go` |
| Web search | web_search, web_search_news (Brave) | `pkg/tools/websearch.go` |
| Filesystem | file_read, file_write, file_list | `pkg/tools/filesystem.go` |
| Custom HTTP | anything defined in `agent.yaml` | `pkg/tools/custom.go` |

## When NOT to fire this skill

Single-shot writing / editing. Conversational chat. Generic agent/LLM questions where ARK isn't named. Other frameworks (LangChain, LlamaIndex, AutoGen, CrewAI). Tasks under 3 expected steps (delegation overhead > savings).

## Source-of-truth pointers (when this file isn't enough)

| Need | File |
|---|---|
| Full architecture, scoring weights, by-the-numbers, roadmap | `~\ark\README.md` |
| CLI entry + flags | `~\ark\cmd\ark\main.go` |
| Contributing | `~\ark\CONTRIBUTING.md` |

If this file contradicts the README, the README is canonical — this is a digest and may drift on upstream refresh.

## Refresh from upstream

```bash
cd ~\ark && git pull
```

The working install has full git history, so a simple pull updates everything.
