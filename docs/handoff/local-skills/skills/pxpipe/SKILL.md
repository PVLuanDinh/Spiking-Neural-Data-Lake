---
name: pxpipe
description: Reduce Claude Code input-token usage via the pxpipe local proxy, which re-renders bulky request context (system prompt, tool docs, old collapsed history, large tool results) into dense PNG images before they reach the Anthropic API. Invoke when the user asks to save/cut tokens, lower the bill, or start/enable pxpipe. SCOPE: pays off on Fable 5 / GPT-5.6 (the default allowlist); Opus 4.8 is opt-in and misreads ~7% of renders (no benefit + risk); it is LOSSY on exact strings (IDs/hashes/secrets), and it must be set via ANTHROPIC_BASE_URL at launch, so it only affects sessions started AFTER the proxy is running.
---

# pxpipe — a token-saving proxy (not a text transform, not a passive skill)

pxpipe (`pxpipe-proxy`, <https://github.com/teamchong/pxpipe>, MIT) is a LOCAL HTTP proxy that sits
between Claude Code and the Anthropic API. It intercepts `/v1/messages`, images the token-dense bulk
(large `tool_result` bodies, collapsed older history, the static system-prompt + tool-docs slab)
behind a profitability gate, and forwards the request — cutting INPUT tokens only. It never touches
the model's output, your recent turns, or your own messages. The savings come from the proxy at the
network layer; this skill just starts it and reports how to route Claude Code through it.

## Start it (this IS the mechanism)

```bash
npx pxpipe-proxy                                    # starts the proxy on 127.0.0.1:47821
ANTHROPIC_BASE_URL=http://127.0.0.1:47821 claude    # launch Claude Code THROUGH the proxy
```

- Dashboard + kill switch + live "tokens saved" counter + per-request text→image diffs:
  <http://127.0.0.1:47821/>
- The proxy must be running AND `ANTHROPIC_BASE_URL` set BEFORE `claude` starts. It cannot
  retroactively route an already-running session — start it, then relaunch Claude Code.
- Prefer a persistent command over `npx`-on-demand? `npm i -g pxpipe-proxy` installs the `pxpipe`
  binary. This runs npm lifecycle scripts from an external package — confirm before running it.

## When this skill is invoked, do this
1. Start the proxy in the background: `npx pxpipe-proxy` (listens on 127.0.0.1:47821). Confirm it is
   listening before claiming success.
2. Give the user the exact relaunch line — `ANTHROPIC_BASE_URL=http://127.0.0.1:47821 claude` — and
   state clearly that it takes effect on the NEXT session, not the current one.
3. Repeat the active caveats below; do not omit them.

## Caveats (always state these — they are the honest part)
- **Model scope.** pxpipe's own default is `PXPIPE_MODELS=claude-fable-5,gpt-5.6` (Opus 4.8 + GPT-5.5
  are opt-in because they read imaged content ~7% worse). **THIS MACHINE is configured for ALL
  models:** `claude` is shadowed by the wrapper to route through the proxy by default, and the wrapper
  starts the proxy with `PXPIPE_MODELS=claude,gpt`, so Opus 4.8 + GPT-5.5 ARE imaged (the user opted
  in, accepting the misread risk). Revert to Fable-only by editing `$script:PxModels` in
  `~/.claude/skills/pxpipe/claude-px.ps1`, or `PXPIPE_MODELS=off` / dashboard kill switch to disable.
- **Lossy.** Exact strings in imaged content (12-char hex, IDs, hashes, secrets, exact names) can be
  **silently confabulated** — a plausible wrong value, not an error. Keep byte-exact work as text:
  recent turns stay text automatically, and route verbatim tasks to a passthrough subagent
  (`CLAUDE_CODE_SUBAGENT_MODEL=claude-sonnet-4-6`, or `model: sonnet` in agent frontmatter).
- **Profitability.** Wins on token-dense content (~1 char/token), loses money on sparse prose
  (~3.5 chars/token); the gate images only where the math wins. Savings are workload-dependent —
  the durable number is per-request against a free `count_tokens` counterfactual in
  `~/.pxpipe/events.jsonl`, not the headline dollar figure.
- **Trust / config.** `ANTHROPIC_BASE_URL` routes ALL Claude Code API traffic through this local
  proxy. It runs on your machine and compresses only the request, but it is still an interception
  point — treat it accordingly.

## Disable
`PXPIPE_MODELS=off` (everything passes through byte-identical), the dashboard kill switch, or simply
launch `claude` without `ANTHROPIC_BASE_URL`.
