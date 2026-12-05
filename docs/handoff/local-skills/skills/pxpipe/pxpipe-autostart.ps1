# pxpipe auto-start launcher, run at logon by the 'pxpipe-proxy' Scheduled Task.
# Starts the pxpipe proxy imaging Opus 5 only (Fable 5 main passes through), unless already listening.
# Scope unified 2026-08-19 (owner): was 'claude,gpt' here vs 'claude-fable-5,gpt' in the sibling vbs.
$env:PXPIPE_MODELS = 'claude-opus-5'
try {
    $c = New-Object Net.Sockets.TcpClient
    $c.Connect('127.0.0.1', 47821); $c.Close()
    exit 0            # already up -> nothing to do
} catch { }
# blocks here keeping the proxy alive for the login session (the Task stays Running)
& npx --yes pxpipe-proxy
