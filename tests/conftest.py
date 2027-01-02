"""Pytest bootstrap.

EMPTIED 2026-07-29. This file used to do exactly one thing:

    os.environ.setdefault("NORD_TORCH", "0")

which ran the whole in-process suite with the torch tier OFF. Its docstring had already been
corrected once, on 2026-07-28, when the purity asserts it originally cited turned out to have been
stripped on 2026-07-20 with the zero-dependency rule -- the setting outlived its own stated reason
by a week. Now the setting goes too, because the two reasons that replaced it do not hold either:

  1. "COST -- `test_selfchecks.py` does `from run_selfchecks import CORE`, whose module-level
     `_torch_ok()` would import torch into the shared pytest process." True, and now the point.
     torch is an unconditional core dependency; a suite that avoids importing it measures a
     configuration no user has.
  2. "WHAT THE COVERAGE NUMBER MEANS -- with the tier off, pytest measures the path that runs
     everywhere, on any machine, with no GPU." Reads well, and is backwards. It made the coverage
     gate authoritative over a path the product does not ship, and left the torch-gated modules
     measured only as isolated subprocesses. Deterministic-on-any-machine is worth having, but it
     comes from seeding (`random.Random(seed)`, `zlib.crc32`), not from refusing an import.

Consequences, accepted deliberately: pytest is slower (torch import, once per run) and the coverage
percentage moves, because previously-skipped torch-gated code now executes in-process. A moved
coverage number here is the gate becoming honest, not a regression.

Kept as a file rather than deleted so that this reasoning is discoverable at the place the setting
used to be, and so `git log tests/conftest.py` still leads here.

RE-POPULATED 2026-07-31 with an isolation fixture, for a defect the in-process suite created and
then hid. `tests/test_selfchecks.py` runs every module's `__main__` in ONE interpreter, and
`substrate/home.py::main()` used to `os.environ.pop("NORD_HOME")` in its `finally` -- dropping the
CALLER's value, not just its own. Every module after it in the list therefore fell back to
`~/.snn_data_lake` and read and WROTE the operator's live brain on every pytest run, while whoever
launched the run believed they had set an isolated home. Worse, `Brain.__init__` restored the grown
substrate from that lake unconditionally, so with a daemon appending to it concurrently, two seed=0
Brains built two seconds apart differed ~42% of the time and `engine.brain`'s claim 4 ("two seed=0
Brains must be byte-identical") failed intermittently -- a real determinism defect that subprocess
isolation had been under-sampling rather than preventing.

`home.py` and `brain.py` are both fixed at the source. This fixture is the belt-and-braces half: the
test suite must be incapable of touching the durable home even if something strips the variable
again.
FUNCTION-scoped on purpose -- a session fixture would be set once and lost the moment any module
mutates the environment mid-suite, which is the exact failure being defended against.
"""

import os
import warnings

import pytest

REAL_HOME = os.path.join(os.path.expanduser("~"), ".snn_data_lake")


def _real_home_stamp():
    """(size, mtime_ns) per file under the REAL home. Read-only and a stat only: any append changes
    both (no tail hash, no full-lake digest; the multi-GB lake took about 6 s per digest). A
    same-size rewrite with the mtime put back is not seen: this is a tripwire, not a proof."""
    stamp = {}
    for root, _dirs, files in os.walk(REAL_HOME):
        for name in files:
            path = os.path.join(root, name)
            try:
                st = os.stat(path)
                stamp[path] = (st.st_size, st.st_mtime_ns)
            except OSError:
                stamp[path] = None
    return stamp


@pytest.fixture(scope="session")
def real_home_stamp():
    """SESSION-scoped stamp of the real home, taken on first request. Returns a function listing
    the files whose size or mtime changed since. It cannot tell WHO changed them: an empty list
    proves nothing changed; a non-empty list is a test write unless a daemon is running, which
    the caller must establish positively."""
    before = _real_home_stamp()

    def changed():
        after = _real_home_stamp()
        return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))

    return changed


@pytest.fixture
def live_x(tmp_path, monkeypatch):
    """G9LIVE: X, a LEAF temp dir declared the live home through the guard's own input
    (substrate.home._default_live_home); NORD_HOME pinned to X OUTSIDE monkeypatch and restored
    in finally. Build isolated lakes in a SIBLING of X, never in tmp_path itself (it contains X)."""
    from g9live_support import unarmed

    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.home import LiveHomeRefused, assert_not_live_home

    x = tmp_path / "declared_live_home"
    x.mkdir()
    monkeypatch.setattr(home, "_default_live_home", lambda: str(x))
    prev = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = str(x)
    try:
        assert home._guard_armed()
        with pytest.raises(LiveHomeRefused, match="equal"):
            assert_not_live_home(str(x))
        with unarmed():
            assert not home._guard_armed()
        yield str(x)
    finally:
        if prev is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prev


@pytest.fixture(scope="module", autouse=True)
def _hermetic_module_home(tmp_path_factory):
    """A module's OWN NORD_HOME for module-scoped fixtures, set up BEFORE the function-scoped
    _hermetic_home below. Without it a `scope="module"` fixture that builds a Brain found NORD_HOME
    unset and home() refused (pytest -n, 2026-10-19: 18 interoceptive errors); serially it was
    masked by a NORD_HOME an earlier test leaked into the process. Autouse fixtures run first
    within their scope, so module fixtures see this; _hermetic_home still overrides it per test."""
    mp = pytest.MonkeyPatch()
    mp.setenv("NORD_HOME", str(tmp_path_factory.mktemp("module_home") / "nord_home"))
    yield
    mp.undo()


@pytest.fixture
def landing_growth_live(monkeypatch):
    """ORACLE ROUTE R3 (A+B 2026-12-16): the percept engine ships main's path (PERCEPT_MAIN_PARITY
    on, T5_COMMIT_LIVE off). Tests of the dormant rows themselves (T5 commit, per-refit seed, the
    full_history rescue inside the commit, their restart folds) switch them back on here, so the
    rows stay red-tested while dormant. Engines are built after this fixture runs (read at
    construction)."""
    from snn_data_lake.growth import neurogenesis_engine as ne

    monkeypatch.setattr(ne, "PERCEPT_MAIN_PARITY", False)
    monkeypatch.setattr(ne, "T5_COMMIT_LIVE", True)


@pytest.fixture
def absolute_growth_stop(monkeypatch):
    """Tests that compare with numbers saved before a3' became the standard stop
    (growth-stop-eps-design-1205.md section 15) run the old rule they were saved under."""
    from snn_data_lake.growth import ng_snn

    monkeypatch.setattr(ng_snn, "STOP_RULE", "absolute")


@pytest.fixture(autouse=True)
def _hermetic_home(tmp_path, monkeypatch):
    """Every test gets its own NORD_HOME. Re-applied per test, never once.

    NORD_HOME only -- deliberately NOT NORD_PERSIST=0. Isolation is what this defect needs, and
    turning persistence off would break the self-checks that exist to PROVE persistence
    (`sleep.nightly_skills` asserts a reload restores competence exactly). Pointed at a private
    directory those still pass, and still cannot reach the operator's lake."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "nord_home"))
    os.makedirs(tmp_path / "nord_home", exist_ok=True)


def torch_threads_kept():
    """Generator: remembers torch's thread count, puts it back when advanced past its yield."""
    import torch

    threads = torch.get_num_threads()
    yield
    torch.set_num_threads(threads)


@pytest.fixture(autouse=True)
def _restore_torch_threads():
    """A test's torch.set_num_threads stays inside that test. Over a dozen tests pin one thread for
    their digests and never put it back, so a later test in the same worker ran at one thread or at
    the default depending on xdist order (test_agn_split went red on 2026-12-07; owed item 23)."""
    yield from torch_threads_kept()


# Restart tests (R2/R3/G9) spawn real child processes and refuse to run without a bounded
# controller deadline. A battery stage that invokes pytest directly never created one, so the
# promoted restart tests died with KeyError in an ordinary run (panel 04febad0, finding C1).
# The deadline is generated ONCE, when the pytest session starts, so it cannot already be
# expired by earlier battery stages. An expired caller value is discarded for the own 6 h bound
# (with a warning); a future one is respected even if it is very near, never loosened, and the
# wait stays bounded (no unlimited child wait is introduced).
STAGE_DEADLINE_S = 6 * 3600


def bounded_stage_deadline(now_ns, caller=None, budget_s=STAGE_DEADLINE_S):
    own = now_ns + int(budget_s) * 10**9
    try:
        caller_ns = int(caller) if caller not in (None, "") else None
    except ValueError:
        caller_ns = None
    if caller_ns is not None and caller_ns <= now_ns:
        warnings.warn(
            f"SNDL_R2_CHILD_DEADLINE_NS={caller_ns} is already expired; discarded for the own "
            f"{int(budget_s) // 3600} h stage bound",
            stacklevel=2,
        )
        return str(own)
    if caller_ns is None:
        return str(own)
    return str(min(own, caller_ns))


_XDIST_HOW = (
    "run the parallel pass as the `tests + coverage` job in .github/workflows/ci.yml does "
    '(`-n auto --dist loadgroup -m "not timing and not pool"`), and the pool and timing tests '
    "serially after it; the 70% bar is on the self-checks' coverage combined with both passes"
)


def pytest_configure(config):
    import time

    os.environ["SNDL_R2_CHILD_DEADLINE_NS"] = bounded_stage_deadline(
        time.time_ns(), os.environ.get("SNDL_R2_CHILD_DEADLINE_NS")
    )
    if config.getoption("numprocesses", None) and not hasattr(config, "workerinput"):
        _refuse_a_wrong_parallel_run(config)


def _refuse_a_wrong_parallel_run(config):
    """The xdist controller refuses the two parallel invocations that fail under load and pass
    alone (measured 2026-12-03 on origin/main):
    * a bare `-n N` defaults to --dist load, which ignores every xdist_group: carried_state's module
      fixtures rebuild on several workers and collide (4 failed + 31 errors; 122 passed under
      loadgroup);
    * a `pool` or `timing` test beside the workers (pyproject markers: serial only).
    A POOL-ONLY run (`-n 3 --dist loadgroup -m "pool and not timing and not procpool"`) is
    allowed: brain-child pool tests beside each other, no plain, timed or process-pool test beside
    them (owner 2026-12-17, "Do all those changes"; 45 -> ~14 min measured 2026-12-10 on 3
    workers). `procpool` tests start their own 4-process pool and stay serial (D-33)."""
    from _pytest.mark.expression import Expression

    if config.getoption("dist") != "loadgroup":
        raise pytest.UsageError(f"-n needs --dist loadgroup; {_XDIST_HOW}")
    markexpr = config.getoption("markexpr")  # no -m selects all; an empty Expression reads False

    def selects(*marks):
        if not markexpr:
            return True
        return Expression.compile(markexpr).evaluate(lambda name, **_: name in marks)

    beside = [m for m in ("pool", "timing") if selects(m)]
    if beside == ["pool"] and not selects() and not selects("pool", "timing"):
        # pool tests only, none also marked timing: no plain or timed test beside them
        beside = ["procpool"] if selects("pool", "procpool") else []
    if beside:
        raise pytest.UsageError(
            f"-n would run {'/'.join(beside)} tests beside workers; {_XDIST_HOW}"
        )


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    """xdist controller -> each worker: the RESOLVED --dist mode. A worker's own config reports
    dist='no' whatever the controller used, and its argv copy misses pytest.main() args and
    PYTEST_ADDOPTS precedence; tests that must know whether a module runs whole read this."""
    node.workerinput["sndl_dist"] = node.config.getoption("dist")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    """Under `-n --dist loadgroup`, keep every test that uses a module-scoped fixture on ONE worker.

    xdist otherwise spreads a module's tests across workers and each worker rebuilds that module's
    `scope="module"` fixture (carried_state's driver setup alone is minutes). Serial runs ignore the
    mark. A test that already carries an explicit `xdist_group` keeps its own group."""
    for item in items:
        if item.get_closest_marker("xdist_group") is not None:
            continue
        defs = getattr(getattr(item, "_fixtureinfo", None), "name2fixturedefs", {})
        # _hermetic_module_home is autouse + module-scoped but costs one mktemp per worker;
        # counting it grouped EVERY module onto one worker (file-level split, 2026-10-19).
        if any(
            fd[-1].scope == "module" and name != "_hermetic_module_home"
            for name, fd in defs.items()
        ):
            item.add_marker(pytest.mark.xdist_group(item.module.__name__))


@pytest.fixture(autouse=True)
def _no_unplanned_unbound_posed_save(request):
    """A posed carrier saved UNBOUND means its behaviour probe raised. Counted, not read off
    stderr: only a test named for it may cause one."""
    import sys

    yield
    mod = sys.modules.get("snn_data_lake.readout.posed_problem")
    if mod is not None and mod.UNBOUND_SAVES:
        seen, mod.UNBOUND_SAVES[:] = list(mod.UNBOUND_SAVES), []
        assert "unbound" in request.node.name, seen


def pytest_report_header(config):
    """Base-comparison guard (A+B 2026-12-06): the compiled native module is gitignored, so a
    scratch worktree lacks it unless copied in; results there do not count. Each run says which."""
    import importlib.util

    spec = importlib.util.find_spec("snn_data_lake._native")
    return f"snn_data_lake._native: {'present ' + spec.origin if spec else 'ABSENT'}"
