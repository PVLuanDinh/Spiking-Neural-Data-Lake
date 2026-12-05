# pxpipe launch wrapper (bash/zsh). Source this file. `claude` is shadowed to route through the
# pxpipe proxy by DEFAULT, for ALL models (PXPIPE_MODELS=claude,gpt = every Claude + GPT model).
# `claude-px` does the same explicitly. Both fail SAFE to the direct API if the proxy will not start.
#
# WARNING (all models): imaging is LOSSY on exact strings, and Opus 4.8 / GPT-5.5 misread ~7% of
# rendered content (silent confabulation). This images them anyway. Disable: PXPIPE_MODELS=off, the
# dashboard kill switch (http://127.0.0.1:47821/), or call `command claude ...` directly.

_PX_URL="http://127.0.0.1:47821"
_PX_MODELS="claude,gpt"

_px_up() { curl -s -o /dev/null --max-time 1 "$_PX_URL/" 2>/dev/null; }

_claude_px() {
  if ! _px_up; then
    echo "pxpipe: proxy down -> starting 'npx pxpipe-proxy' (all-model scope)..."
    ( PXPIPE_MODELS="$_PX_MODELS" npx --yes pxpipe-proxy >/dev/null 2>&1 & )
    for _ in $(seq 1 90); do _px_up && break; sleep 0.5; done
  fi
  if _px_up; then
    export ANTHROPIC_BASE_URL="$_PX_URL"
    export PXPIPE_MODELS="$_PX_MODELS"
    echo "pxpipe: ON -> $_PX_URL | ALL models ($_PX_MODELS) | dashboard $_PX_URL/"
  else
    unset ANTHROPIC_BASE_URL
    echo "pxpipe: proxy did not come up (~45s) -> DIRECT API (no compression)."
  fi
  command claude "$@"
}

# `claude` routes through pxpipe by default; `claude-px` is the explicit alias.
claude()    { _claude_px "$@"; }
claude-px() { _claude_px "$@"; }
