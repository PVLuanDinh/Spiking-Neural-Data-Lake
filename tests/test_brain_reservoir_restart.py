"""D14 commit (b): R3' restart determinism across a REAL process boundary (D14 PREREG A1.6, A2.2).

P4b: "it persists" is a claim about a NEW process, not about the object in front of you. A parent
brain feeds the pool (so P is drawn and d recorded) and closes; a child on the same throwaway
NORD_HOME rebuilds the pool and must read back the SAME pool-params fingerprint and the SAME
{d, crc32, seed} record. The two planted reds the PREREG names each make the comparison red:
(1) a perturbed seed derivation, (2) a skipped read of the record. Two controls: a child over an
EMPTY lake has no record, and a brain of ANOTHER seed over the same home refuses the record and
does not overwrite it.

Run: python -I -B -m pytest tests/test_brain_reservoir_restart.py -p no:cacheprovider --no-cov
(each child is one brain process, 1.5-4.8 GB: run serially, never alongside another brain)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = [pytest.mark.slow, pytest.mark.pool]

_CHILD = r"""
import json, os, sys
home, mode, src, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.environ["NORD_HOME"] = home
sys.path.insert(0, src)
import snn_data_lake
assert snn_data_lake.__file__.lower().startswith(src.lower()), snn_data_lake.__file__
from snn_data_lake.reservoir import brain_reservoir as br
if mode == "perturb":
    br.SEED_BASE += 1  # planted red 1: a perturbed seed derivation
if mode == "skip":
    br.BrainReservoir.restore = lambda self: "skipped"  # planted red 2: the record is never read
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=seed, persist=True)
if mode == "parent":
    for _ in range(400):
        b.tick()
        if b._reservoir.d is not None:
            break
res = b._reservoir
out = {"fp": str(res.pool.params_fingerprint()), "rec": res.record(), "state": res.state()}
b.close()
print("R3OUT " + json.dumps(out, sort_keys=True))
"""


def _run(home, mode, seed=7):
    r = subprocess.run(
        [sys.executable, "-c", _CHILD, str(home), mode, str(ROOT / "src"), str(seed)],
        capture_output=True,
        text=True,
        timeout=600,
    )
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("R3OUT ")]
    assert r.returncode == 0 and lines, (r.returncode, r.stdout[-600:], r.stderr[-1200:])
    return json.loads(lines[-1][len("R3OUT ") :])


def _same(a, b):
    """R3': the pool's params fingerprint and P's {d, crc32, seed} record, both non-empty, equal."""
    return bool(a["rec"]) and a["fp"] == b["fp"] and a["rec"] == b["rec"]


@pytest.fixture(scope="module")
def parent(tmp_path_factory):
    home = tmp_path_factory.mktemp("r3_home")
    out = _run(home, "parent")
    assert out["rec"] and out["rec"]["d"] >= 1, "VOID: the parent never drew P (no feed tick)"
    return home, out


def test_r3_prime_a_new_process_reads_back_the_same_fingerprint_and_record(parent):
    home, p = parent
    child = _run(home, "child")
    assert child["state"]["restore"] == f"restored: d={p['rec']['d']}"
    assert _same(p, child)


def test_planted_red_1_a_perturbed_seed_derivation_makes_r3_prime_red(parent):
    home, p = parent
    child = _run(home, "perturb")
    assert not _same(p, child)
    assert child["state"]["restore"].startswith("refused: record bound to another seed")


def test_planted_red_2_a_skipped_read_of_the_record_makes_r3_prime_red(parent):
    home, p = parent
    child = _run(home, "skip")
    assert not _same(p, child) and child["rec"] == {}


def test_control_a_child_over_an_empty_lake_has_no_record(parent, tmp_path):
    _, p = parent
    child = _run(tmp_path / "empty_home", "child")
    assert child["rec"] == {} and child["state"]["restore"].startswith("absent")
    assert not _same(p, child)


def test_a_brain_of_another_seed_refuses_the_record_and_does_not_overwrite_it(parent):
    home, p = parent
    other = _run(home, "child", seed=8)  # closes: its flush must not touch the lake record
    assert other["state"]["restore"].startswith("refused") and other["state"]["blocked"]
    assert _same(p, _run(home, "child"))  # the original brain still reads its own record back
