# pxpipe launch wrapper (PowerShell). `claude` is SHADOWED to ROUTE every launch through the pxpipe
# proxy (ANTHROPIC_BASE_URL), but the proxy only IMAGES the models in PXPIPE_MODELS = Opus 5 only
# (claude-opus-5). So the FABLE 5 MAIN session passes through byte-identical -- no misread -- while
# its OPUS 5 SUBAGENTS are imaged for the token savings. `claude-px` does the same explicitly. Both
# fail SAFE: if the proxy will not start, they launch the real claude on the direct API.
# Scope unified 2026-08-19 (owner): was claude-fable-5,gpt here vs claude,gpt in the Startup chain --
# two launchers, conflicting scopes, and after subagents moved to Opus the imaging landed on MAIN.
#
# NOTE: imaging is LOSSY on exact strings (IDs, hashes, secrets can be silently confabulated) --
# keep byte-exact work on a passthrough model. Turn off entirely: dashboard kill switch
# (http://127.0.0.1:47821/), PXPIPE_MODELS=off, or call the real binary with `& claude.exe ...`.

$script:PxPort   = 47821
$script:PxUrl    = 'http://127.0.0.1:47821'
$script:PxModels = 'claude-opus-5'   # Opus 5 subagents imaged; Fable 5 main + everything else passes through untouched
$script:ClaudeExe = (Get-Command 'claude.exe' -CommandType Application -ErrorAction SilentlyContinue).Source
if (-not $script:ClaudeExe) { $script:ClaudeExe = "$HOME\.local\bin\claude.exe" }

function script:Test-PxUp {
    try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('127.0.0.1', $script:PxPort); $r = $c.Connected; $c.Close(); $r }
    catch { $false }
}

function Invoke-ClaudeThroughPxpipe {
    if (-not (Test-PxUp)) {
        Write-Host 'pxpipe: proxy down -> starting `npx pxpipe-proxy` (all-model scope)...' -ForegroundColor Cyan
        Start-Process -WindowStyle Hidden -FilePath 'cmd.exe' -ArgumentList '/c', "set PXPIPE_MODELS=$script:PxModels&& npx --yes pxpipe-proxy"
        for ($i = 0; $i -lt 90 -and -not (Test-PxUp); $i++) { Start-Sleep -Milliseconds 500 }
    }
    if (Test-PxUp) {
        $env:ANTHROPIC_BASE_URL = $script:PxUrl
        $env:PXPIPE_MODELS = $script:PxModels
        Write-Host "pxpipe: ON -> $script:PxUrl  | imaging $script:PxModels (Fable 5 main passes through)  | dashboard $script:PxUrl/" -ForegroundColor Green
    } else {
        Remove-Item Env:\ANTHROPIC_BASE_URL -ErrorAction SilentlyContinue
        Write-Warning 'pxpipe: proxy did not come up (~45s) -> launching claude on the DIRECT API (no compression).'
    }
    & $script:ClaudeExe @args
}

# `claude` now routes through pxpipe by default; `claude-px` is the explicit alias.
function claude    { Invoke-ClaudeThroughPxpipe @args }
function claude-px { Invoke-ClaudeThroughPxpipe @args }
