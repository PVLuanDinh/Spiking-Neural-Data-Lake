---
name: claude-mem-ops
description: Diagnose and repair the claude-mem memory system, and backfill historical sessions into it. Use when memory is not being captured, observations stay at zero, the worker is down or unreachable, a session reports "no memory yet", the provider fails to authenticate, or history needs distilling into observations. Covers fix, repair, restart, status, backfill, distill, stuck port, dead worker, and provider/auth failures. Not for searching existing memories — that is mem-search.
---

# claude-mem-ops

Operating and repairing claude-mem. The plugin's own skills cover *searching*
memories; this covers keeping the thing alive and filling it.

Everything below was measured against a live install on 2026-08-29, not inferred.

## The one rule that matters

**HTTP 200 does not mean an observation was generated.** Every ingestion endpoint
accepts POSTs and returns success while producing nothing — a dead provider, a
context-starved generator, and a healthy pipeline are indistinguishable from the
response. Always verify against the count:

```bash
curl -s http://127.0.0.1:37777/api/stats     # database.observations must RISE
```

A repair that does not move that number has not worked, however green it looks.

## Diagnostic order

Work top-down; each step is cheap and rules out the one below.

1. **Worker reachable?** `GET /api/health` on the configured port.
2. **Counts moving?** `GET /api/stats` → `database.observations`,
   `firstObservationAt`. `null` means the install has *never* produced one.
3. **Provider actually working?** Tail `~/.claude-mem/logs/claude-mem-<date>.log`.
   The SDK response is printed verbatim — auth errors, quota errors, and the
   generator legitimately declining all look different there.
4. **Settings sane?** `~/.claude-mem/settings.json` — see the fault table.

## Faults seen in the wild

| Symptom | Cause | Fix |
|---|---|---|
| 0 observations, ever | `CLAUDE_MEM_RUNTIME=server-beta` pointing at a dead backend | set `worker` (the default) |
| Beta backend up but idle | its `generationWorkerManager` disabled without bullmq | abandon server-beta; use worker |
| Model setting ignored | key written as `OPENROUTER_MODEL` | correct key is `CLAUDE_MEM_OPENROUTER_MODEL` |
| 404 "No endpoints found" | stale model slug | verify against `GET https://openrouter.ai/api/v1/models` |
| 402 on every call | OpenRouter credits exhausted | `GET /api/v1/credits`; `total_credits: 0` is the answer |
| "OAuth session expired and could not be refreshed" | the **CLI** credential store is empty | see below — restarting the app does not fix it |
| Worker will not start, "port in use", owner PID gone | an orphaned `chroma-mcp` child inherited the listening socket | kill the chroma tree, then start |

### The OAuth split that wastes the most time

The desktop app and the CLI keep **separate** credentials:

- app → `%APPDATA%\Claude\config.json` (`oauth:tokenCacheV2`)
- CLI → `~/.claude/.credentials.json` (`claudeAiOauth`)

claude-mem generates by spawning `claude --print`, which reads the **CLI** store.
Signing into the app, or restarting it, does not populate that store. The fix is
`/login` inside a terminal `claude` session. Verify by capability, not by file:

```bash
claude --print --model claude-haiku-4-5-20251001 "say OK"
```

`accessToken` present as an empty string is the tell — the key exists, the value
is gone, and nothing can refresh it.

### Stuck port

A dead worker can leave its listener held by a surviving child. `netstat -ano`
shows a PID that no longer exists. Kill the `chroma-mcp` process tree, confirm the
port binds, then start. Moving to a new port works but leaves the old one poisoned
until reboot.

## Backfilling history

Replaying past sessions into the live pipeline works, with two hard constraints
found by measurement.

**Pace at ~4s per step.** At 120ms the SDK session poisons after 3 non-XML replies,
gets SIGKILLed mid-flight, and respawns (~19s) without ever emitting. Measured on
identical input:

| step delay | steps | observations |
|---|---|---|
| 120 ms | 60 | **0** |
| 4000 ms | 30 | **14** |

**Replay prompts, not just tool calls.** Live capture posts each user prompt to
`/api/sessions/init` and then the tool events that followed it. Bare tool events
make the generator answer *"insufficient tool execution data"*. Rebuild the real
interleaving: prompt → its tools → next prompt.

Endpoints: `POST /api/sessions/init` `{contentSessionId, project, prompt,
platformSource}`; `POST /api/sessions/observations` `{contentSessionId,
platformSource, tool_name, tool_input, tool_response, cwd}`.

Any backfill driver must checkpoint per session (so a stall costs nothing) and
**abort on a stall** — N steps posted with no new observations means stop, not
continue. Without that it will happily burn an entire history into a void.

`/api/import` is *not* a generator; it ingests already-formed observations.

## Expect the generator to decline

*"No concrete technical observations to record"* is correct behaviour, not a
failure. It filters low-signal stretches; yield runs roughly one observation per
10–20 replayed steps. Do not treat a quiet stretch as breakage — that is what the
stall threshold is for, and it should be generous.

## Do not

- Trust a plan that claims it will not touch `settings.json`; hash the file before
  and after. One installer silently added `includeCoAuthoredBy: false`.
- Kill `claude.exe` processes to "clean up orphans" without checking parentage —
  most belong to the desktop app, and one of them is the current session.
