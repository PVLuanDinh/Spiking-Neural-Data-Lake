"""conftest._refuse_a_wrong_parallel_run: the two parallel invocations that fail under load and pass
alone are refused up front, and CI's own first pass is not."""

import os
import subprocess
import sys

import pytest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_TARGET = "tests/test_brain_hermeticity.py::test_the_classifier_rules"


def _run(*args):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--no-cov",
            "-p",
            "no:cacheprovider",
            "-q",
            *args,
            _TARGET,
        ],
        cwd=_REPO,
        capture_output=True,
        text=True,
        timeout=300,
    )


@pytest.mark.parametrize(
    ("args", "says"),
    [
        (("-n", "2"), "-n needs --dist loadgroup"),
        (("-n", "2", "--dist", "loadgroup"), "pool/timing tests beside workers"),
        (("-n", "2", "--dist", "loadgroup", "-m", "not slow"), "pool/timing tests beside workers"),
        # pool beside plain tests, and pool tests also marked timing beside workers, stay refused
        (("-n", "2", "--dist", "loadgroup", "-m", "pool or not timing"), "pool tests beside"),
        (("-n", "2", "--dist", "loadgroup", "-m", "pool"), "pool tests beside"),
        # a process-pool test (4 spawn children) beside workers stays refused (D-33)
        (
            ("-n", "2", "--dist", "loadgroup", "-m", "pool and not timing"),
            "procpool tests beside",
        ),
    ],
)
def test_a_wrong_parallel_run_is_refused(args, says):
    p = _run(*args)
    assert p.returncode == 4 and says in p.stderr, (p.returncode, p.stderr[-800:])


def test_the_ci_parallel_pass_runs():
    p = _run("-n", "2", "--dist", "loadgroup", "-m", "not timing and not pool")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]


def test_a_pool_only_parallel_run_is_allowed():
    # owner 2026-12-17: the pool stage on 3 workers; pool tests beside each other only.
    # _TARGET carries no pool mark, so nothing is selected (5), but nothing is refused (not 4).
    p = _run("-n", "2", "--dist", "loadgroup", "-m", "pool and not timing and not procpool")
    assert p.returncode == 5, (p.returncode, p.stdout[-800:] + p.stderr[-800:])
