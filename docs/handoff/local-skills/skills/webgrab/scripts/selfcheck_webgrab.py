"""Self-check for webgrab's ladder fixes with scrapling faked: no network, no browser."""
import importlib.util
import subprocess
import sys
import types

spec = importlib.util.spec_from_file_location("webgrab", r"~\.claude\skills\webgrab\scripts\webgrab.py")
wg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wg)

calls = []
# tiers 4-5 are stubbed: the test must never reach the hosted firecrawl/bdata services
wg._firecrawl_scrape = lambda url: None
wg._bdata_scrape = lambda url: None
# obscura is stubbed for the ladder tests (its own path is checked in 6); calls record "obscura"
_real_obscura = wg._obscura
wg._obscura = lambda url, css=None, timeout=60, extra=(): calls.append([None, None, "obscura"]) or None


def use(run):
    # scope the fake to webgrab's own module reference, not the process-wide subprocess.run
    wg.subprocess = types.SimpleNamespace(run=run, TimeoutExpired=subprocess.TimeoutExpired)


def fake(stderr, body):
    def run(args, **kw):
        calls.append(args)
        with open(args[4], "wb") as f:
            f.write(body)
        return types.SimpleNamespace(returncode=0, stderr=stderr, stdout="")
    return run


def get(url, *extra, tier="auto"):
    a = types.SimpleNamespace(url=url, css=None, tier=tier, method="get", wait_s=0, max_chars=1 << 30,
                              pixel=False, pixel_dir=None, raw=False, extra=list(extra))
    wg._last_err.clear()
    wg._http_gone.clear()
    calls.clear()
    try:
        wg.cmd_get(a)
        return 0
    except SystemExit as e:
        return e.code


ok = True
# 1. a 404 on tier 1 stops the ladder: no browser tier is ever called
use(fake("INFO: Fetched (404) <GET x>", b"Not Found page " * 30))
rc = get("https://example.com/missing")
ok &= rc == 1 and [c[2] for c in calls] == ["get"]
print("404 stops ladder:", rc, [c[2] for c in calls])

# 2. a 403 does NOT stop the ladder (bot blocks are what the browser tiers are for)
use(fake("INFO: Fetched (403) <GET x>", b"blocked"))
rc = get("https://example.com/blocked")
cmds = [c[2] for c in calls]
ok &= cmds[:4] == ["get", "obscura", "fetch", "stealthy-fetch"]
print("403 escalates:", cmds[:4])

# 3. browser tiers carry --block-ads; stealth keeps --solve-cloudflare; get does not get it
fetch_args, stealth_args = calls[2], calls[3]
ok &= "--block-ads" in fetch_args and "--block-ads" in stealth_args and "--block-ads" not in calls[0]
ok &= "--solve-cloudflare" in stealth_args
print("block-ads on fetch/stealth only:", "--block-ads" in fetch_args, "--block-ads" in stealth_args, "--block-ads" not in calls[0])

# 4. the user's --no-block-ads wins
use(fake("INFO: Fetched (403) <GET x>", b"blocked"))
get("https://example.com/blocked", "--no-block-ads", tier="fetch")
ok &= "--block-ads" not in calls[0] and "--no-block-ads" in calls[0]
print("user --no-block-ads respected:", calls[0][-1])

# 5. non-UTF-8 output decodes as cp1252 instead of replacement characters
use(fake("INFO: Fetched (200) <GET x>", "caf\u00e9 r\u00e9sum\u00e9 ".encode("cp1252") * 40))
text = wg._scrapling("get", "https://example.com/latin1")
ok &= "caf\u00e9" in text and "\ufffd" not in text
print("cp1252 fallback:", text[:12])

# 6. obscura's rendered HTML goes through scrapling's sanitiser: hidden text out, -s honoured
html = (b'<html><body><p class="x">VISIBLE</p><div style="display:none">INJECT-CSS</div>'
        b'<div aria-hidden="true">INJECT-ARIA</div><template>INJECT-TPL</template></body></html>')
use(lambda args, **kw: types.SimpleNamespace(returncode=0, stdout=html, stderr=b""))
full = _real_obscura("https://example.com/")
sel = _real_obscura("https://example.com/", css=".x")
ok &= "VISIBLE" in full and "INJECT" not in full and sel.strip() == "VISIBLE"
print("obscura sanitised:", "VISIBLE" in full, "INJECT" not in full, repr(sel.strip()))

print("ALL GREEN" if ok else "RED")
sys.exit(0 if ok else 1)
