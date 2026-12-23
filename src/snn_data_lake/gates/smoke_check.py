"""Smoke check: under 5 minutes, run by every build agent BEFORE it queues a battery.

Owner 2026-12-17 ("Close all the gaps"; AI-DEV-WORKFLOWS-1217 gap 1: a fast local check before the
slow one, as Stripe and Anthropic run theirs). Advisory: the battery decides. It catches the cheap
reds (lint, format, a broken changed test, a broken safety test) in minutes instead of hours.

    python -m snn_data_lake.gates.smoke_check --run [base-ref]   (default origin/main; scratch NORD_HOME)
    python -m snn_data_lake.gates.smoke_check                     (its self-check)

Stages: ruff check and ruff format --check on the changed .py files; then pytest (-n, loadgroup,
"not timing and not pool") on the changed test files, the safety set, and the test files that
import a changed src module directly. Exit 0 green, 1 red, 3 budget hit before every picked file
ran (no red seen; the rest is the battery's). A budget stop after pytest's progress marks already
showed an F or E is red (exit 1): -rfE prints the ids only at the end, so the marks are read.
Pool and timing tests are the battery's, never here.
"""

import os
import re
import subprocess
import sys
import tempfile
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BUDGET_S = 270  # pytest's share of the 5 minutes; lint and selection take seconds
# the brainstem files' tests, the live-home guards, E-STOP and boot (17 s on 4 cloud cores)
SAFETY = [
    "test_home_guard.py",
    "test_live_home_default_deny.py",
    "test_reflex.py",
    "test_reflex_channel_layout.py",
    "test_serial_arm.py",
    "test_so101_arm.py",
    "test_estop_queue_order.py",
    "test_estop_self_clear.py",
    "test_operator_estop_latch.py",
    "test_run_env_boot.py",
]


def pick(changed, texts):
    """Test files to run, in run order: changed tests, the safety set, direct importers of changed
    src modules. `changed` is repo-relative paths; `texts` maps tests/<file> name -> source."""
    out = [f[len("tests/") :] for f in changed if f.startswith("tests/test_") and f.endswith(".py")]
    out += SAFETY
    for f in changed:
        if not (f.startswith("src/snn_data_lake/") and f.endswith(".py")):
            continue
        mod = f[len("src/") : -3].replace("/", ".").removesuffix(".__init__")
        if mod == "snn_data_lake":
            continue  # every test imports the root package: that change is the battery's to cover
        pkg, _, leaf = mod.rpartition(".")
        pat = re.compile(
            rf"\b{re.escape(mod)}\b|from\s+{re.escape(pkg)}\s+import\s+[^\n]*\b{re.escape(leaf)}\b"
        )
        out += [t for t in sorted(texts) if pat.search(texts[t])]
    seen, ordered = set(), []
    for t in out:
        if t in texts and t not in seen:
            seen.add(t)
            ordered.append(t)
    return ordered


def seen_failures(text):
    """F and E marks in pytest's -q progress lines (they print as tests finish; the -rfE summary
    with the ids prints only when pytest ends, so a budget stop never reaches it)."""
    n = 0
    for line in text.splitlines():
        m = re.match(r"^([.sxXFE]+)\s*(\[\s*\d+%\])?$", line.strip())
        if m:
            n += m.group(1).count("F") + m.group(1).count("E")
    return n


def _git(*args):
    return subprocess.run(
        ["git", "-C", ROOT, *args], capture_output=True, text=True, check=True
    ).stdout.split()


def self_check():
    """pick(): changed tests first, the safety set next, direct importers last; no repeats; a
    deleted or non-test path never picked; every safety file present in the tree."""
    texts = {t: "" for t in SAFETY}
    texts["test_a.py"] = "from snn_data_lake.engine import brain\n"
    texts["test_c.py"] = "import snn_data_lake.engine.other\n"
    texts["test_home_guard.py"] = "from snn_data_lake.engine import brain\n"
    got = pick(
        ["tests/test_c.py", "src/snn_data_lake/engine/brain.py", "tests/test_gone.py"], texts
    )
    assert got == ["test_c.py", *SAFETY, "test_a.py"], got
    missing = [t for t in SAFETY if not os.path.isfile(os.path.join(ROOT, "tests", t))]
    assert not missing, f"safety set names files that do not exist: {missing}"
    # a budget stop reads the progress marks: an F or E there is a red, never "no red seen"
    progress = "........F.....E...... [ 12%]\n..s..x.. [ 20%]\nFAILED tests/test_a.py::t - x\n"
    assert seen_failures(progress) == 2, seen_failures(progress)
    assert seen_failures("........ [ 50%]\n....s... [100%]\n") == 0
    # colour codes hide the marks (PY_COLORS/FORCE_COLOR colour even a pipe): main passes --color=no
    assert seen_failures("\x1b[31mF\x1b[0m\x1b[32m.\x1b[0m [ 5%]\n") == 0
    print("smoke_check self-check OK")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] != "--run":
        return self_check()
    base = argv[1] if len(argv) > 1 else "origin/main"
    mb = _git("merge-base", base, "HEAD")[0]
    changed = sorted(
        set(_git("diff", "--name-only", mb))
        | set(_git("ls-files", "--others", "--exclude-standard"))
    )
    changed = [f for f in changed if os.path.exists(os.path.join(ROOT, f))]
    py = [f for f in changed if f.endswith(".py")]
    red = False
    for stage in (["check"], ["format", "--check"]):
        if py:
            r = subprocess.run([sys.executable, "-m", "ruff", *stage, *py], cwd=ROOT)
            red |= r.returncode != 0
    tdir = os.path.join(ROOT, "tests")
    texts = {}
    for t in os.listdir(tdir):
        if t.startswith("test_") and t.endswith(".py"):
            with open(os.path.join(tdir, t), encoding="utf-8") as fh:
                texts[t] = fh.read()
    files = ["tests/" + t for t in pick(changed, texts)]
    print(f"smoke: {len(changed)} changed files, {len(files)} test files picked", flush=True)
    # unbuffered: the progress marks must reach the pipe as they print, not at exit
    env = dict(os.environ, SNDL_LIVE_HOME_GUARD="1", MUJOCO_GL="disable", PYTHONUTF8="1")
    env["PYTHONUNBUFFERED"] = "1"
    env["NORD_HOME"] = tempfile.mkdtemp(prefix="smoke-home-")  # never the live lake
    workers = str(min(8, os.cpu_count() or 4))
    cmd = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "--no-cov", "-q", "-rfE"]
    cmd += ["--color=no"]  # the marks are read as plain text (self-check pins why)
    cmd += ["-n", workers, "--dist", "loadgroup", "-m", "not timing and not pool", *files]
    proc = subprocess.Popen(
        cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    chunks = []

    def pump():  # echo pytest as it runs, keep its text; raw reads: a mark has no newline yet
        while chunk := os.read(proc.stdout.fileno(), 4096):
            text = chunk.decode("utf-8", errors="replace")
            sys.stdout.write(text)
            sys.stdout.flush()
            chunks.append(text)

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    try:
        rc = proc.wait(timeout=BUDGET_S)
        reader.join(timeout=5)  # a worker still holding the pipe must not outlast the budget
        red |= rc not in (0, 5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        reader.join(timeout=5)
        print()  # the progress row was cut mid-line
        seen = seen_failures("".join(chunks))
        if seen:
            print(
                f"SMOKE RED: pytest hit the budget ({BUDGET_S} s) after {seen} failed or errored "
                "(progress marks; the ids print only at the end: rerun the picked files to see them)"
            )
            return 1
        if red:
            print("SMOKE RED (lint/format) and pytest hit the budget")
            return 1
        print(
            f"SMOKE BUDGET HIT ({BUDGET_S} s): no red seen; the picked tests not reached are the battery's"
        )
        return 3
    print("SMOKE RED" if red else "SMOKE GREEN (advisory; the battery decides)")
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
