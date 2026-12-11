"""The live home is default-deny; a persist=False brain writes nothing to its home (2026-12-11).

Row: specs/022-unified-brain-arc/evidence/live-home-default-deny-DESIGN-1211.md. Hand-run probes
with NORD_HOME unset wrote an estop.latch and coalition records into the live lake. Every
default-deny red runs in a SUBPROCESS with pytest's own tripwire stripped and the user-profile dir
pointed at a decoy, so `_default_live_home()` there is the decoy and the real live home is never
reachable.
"""

import os
import pathlib
import subprocess
import sys
import zlib

import pytest

from snn_data_lake.substrate import home as H

_SRC = str(pathlib.Path(__file__).resolve().parents[1] / "src")
_OPT_IN = H.LIVE_HOME_OK
#: Exempt from the persist-off census, by name: the E-STOP latch is a brainstem writer
#: (so101_arm._persist_latch). A and B ruled 12-11 (option a) to keep it: suppressing it would let a
#: NORD_PERSIST=0 daemon restart un-stopped, and default-deny keeps it off the live home.
_CENSUS_EXEMPT = {"estop.latch"}


def _decoy_env(tmp_path, **extra):
    user = tmp_path / "user"
    user.mkdir(exist_ok=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in ("NORD_HOME", "PYTEST_CURRENT_TEST", "SNDL_LIVE_HOME_GUARD", _OPT_IN, "NORD_PERSIST")
    }
    env.update(USERPROFILE=str(user), HOME=str(user), PYTHONPATH=_SRC, PYTHONUTF8="1")
    env.update(extra)
    return env, user / ".snn_data_lake"


def _run(code, env, timeout=600):
    return subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=timeout
    )


def test_r1_a_bare_make_brain_refuses_the_live_home(tmp_path):
    env, decoy = _decoy_env(tmp_path)
    r = _run("from snn_data_lake.engine.brain import make_brain; make_brain(seed=0)", env)
    assert r.returncode != 0
    assert "LiveHomeRefused" in r.stderr and _OPT_IN in r.stderr, r.stderr[-2000:]
    assert not decoy.exists(), "the refused live home was created"


def test_r2_the_daemon_without_its_opt_in_refuses_and_never_falls_back(tmp_path):
    env, decoy = _decoy_env(tmp_path)
    before = set(tmp_path.rglob("*"))
    r = _run("from snn_data_lake.engine import learn_daemon; learn_daemon.main()", env)
    assert r.returncode != 0
    assert "LiveHomeRefused" in r.stderr and _OPT_IN in r.stderr, r.stderr[-2000:]
    assert not decoy.exists()
    assert set(tmp_path.rglob("*")) == before, "something was created: a fallback home?"


def test_r3_the_opt_in_reaches_the_live_home(tmp_path):
    env, decoy = _decoy_env(tmp_path, **{_OPT_IN: "1"})
    r = _run("from snn_data_lake.substrate.home import home; print(home())", env)
    assert r.returncode == 0, r.stderr[-2000:]
    assert os.path.normcase(r.stdout.strip()) == os.path.normcase(str(decoy))


def test_r4_an_armed_guard_beats_the_opt_in(monkeypatch):
    monkeypatch.delenv("NORD_HOME", raising=False)
    monkeypatch.setenv(_OPT_IN, "1")
    with pytest.raises(H.LiveHomeRefused):
        H.home()


def test_r5_only_the_two_live_launchers_opt_in():
    root = pathlib.Path(_SRC).parent
    files = subprocess.run(
        ["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.split()
    setters = set()
    for f in files:
        if f.startswith(("tests/", "docs/", "specs/")) or not f.endswith(
            (".py", ".bat", ".ps1", ".cmd", ".sh")
        ):
            continue
        if not (root / f).is_file():
            continue
        text = (root / f).read_text(encoding="utf-8", errors="replace")
        if f"{_OPT_IN}=1" in text or f'["{_OPT_IN}"] = "1"' in text:
            setters.add(f)
    assert setters == {"learn_daemon.bat", "integrations/packaging/snn_ui_main.py"}, setters


def _census(d):
    return {
        str(p.relative_to(d)): zlib.crc32(p.read_bytes())
        for p in sorted(d.rglob("*"))
        if p.is_file()
    }


def _changed(before, after):
    return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


@pytest.mark.timing
def test_r6_r8_a_persist_false_brain_leaves_its_whole_home_unchanged(tmp_path, monkeypatch):
    """The measured leak (1,905 bytes of coalition records + the latch), NORD_PERSIST UNSET so the
    brain's own persist=False is what stops it (A's add 1), plus the census over everything a short
    session reaches: ticks across a sleep, a chat turn, the stop, and the cockpit's chat and arm
    pumps.
    Whole home, every file, crc32 (A's add 2): a non-BinLog writer is caught too."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.infra.cockpit import Acts, Turns

    monkeypatch.delenv("NORD_PERSIST", raising=False)
    homedir = pathlib.Path(os.environ["NORD_HOME"])
    before = _census(homedir)
    b = make_brain(seed=0, persist=False, day_period=4)
    for _ in range(10):
        b.tick()
    b.respond("hello there", human=True)
    turns, acts = Turns(), Acts()
    turns.submit("what do you see")
    turns.pump(b)
    acts.submit("HOME")
    acts.pump(b)
    b.respond("stop", human=True)
    b.tick()
    after = _census(homedir)
    changed = [k for k in _changed(before, after) if k not in _CENSUS_EXEMPT]
    assert changed == [], f"a persist=False session wrote into its home: {changed}"
