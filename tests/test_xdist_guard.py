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
    ],
)
def test_a_wrong_parallel_run_is_refused(args, says):
    p = _run(*args)
    assert p.returncode == 4 and says in p.stderr, (p.returncode, p.stderr[-800:])


def test_the_ci_parallel_pass_runs():
    p = _run("-n", "2", "--dist", "loadgroup", "-m", "not timing and not pool")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
