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
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = [pytest.mark.slow, pytest.mark.pool]

_CHILD = r"""
import json, os, sys
import numpy as np
home, mode, src, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.environ["NORD_HOME"] = home
sys.path.insert(0, src)
import snn_data_lake
assert snn_data_lake.__file__.lower().startswith(src.lower()), snn_data_lake.__file__
from snn_data_lake.reservoir import brain_reservoir as br
if mode == "perturb":
    br.SEED_BASE += 1  # planted red 1: a perturbed seed derivation
if mode == "noblock":  # planted red 3: a flush that ignores `blocked` overwrites a refused record
    def _flush(self, persist):
        if not persist or self.proj is None:
            return False
        from snn_data_lake.substrate.home import save_state
        record = self.record()
        self._flushed = record
        return bool(save_state(br.STATE_NAME, record))
    br.BrainReservoir.flush = _flush
if mode in ("skip", "skipprobe"):
    br.BrainReservoir.restore = lambda self: "skipped"  # planted red 2: the record is never read
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=seed, persist=True)
if mode in ("parent", "childtick", "noblock", "crash"):  # these FEED, so they have a P to flush
    for _ in range(400):
        b.tick()
        if b._reservoir.d is not None:
            break
res = b._reservoir
out = {"fp": str(res.pool.params_fingerprint()), "rec": res.record(), "state": res.state()}
if mode in ("widthprobe", "skipprobe"):  # another percept width, BEFORE any tick
    try:
        res.project(np.full(65, 0.5))
        out["width_refused"] = False
    except ValueError:
        out["width_refused"] = True
if mode == "crash":  # no close(): the record must already be durable (write-ahead)
    print("R3OUT " + json.dumps(out, sort_keys=True), flush=True)
    os._exit(0)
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


def br_seed(brain_seed):
    return 1_000_003 + brain_seed  # brain_reservoir.SEED_BASE + the brain's seed


def _same(a, b):
    """R3': the pool's params fingerprint and P's {d, crc32, seed} record, both non-empty, equal."""
    return bool(a["rec"]) and a["fp"] == b["fp"] and a["rec"] == b["rec"]


@pytest.fixture(scope="module")
def parent(tmp_path_factory):
    home = tmp_path_factory.mktemp("r3_home")
    out = _run(home, "parent")
    assert not list(home.glob("reservoir_projection*")), "a sidecar file: P4b forbids it"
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
    # the seed-8 child FEEDS until its own P is drawn, then closes: a flush that ignored `blocked`
    # would now overwrite the lake record (without the guard this test goes red)
    other = _run(home, "childtick", seed=8)
    assert other["state"]["restore"].startswith("refused") and other["state"]["blocked"]
    assert other["rec"] and other["rec"]["recording_seed"] == br_seed(8)  # it really had a P
    assert _same(p, _run(home, "child"))  # the original brain still reads its own record back


def test_planted_red_3_a_flush_that_ignores_blocked_overwrites_the_record(parent, tmp_path):
    home, p = parent
    copy = tmp_path / "home"
    shutil.copytree(home, copy)  # the shared home stays pristine for the other tests
    _run(copy, "noblock", seed=8)  # feeds, then its unguarded flush replaces the seed-7 record
    assert not _same(p, _run(copy, "child"))  # the original brain no longer reads its record back


def test_the_restored_record_refuses_another_width_across_a_process_a_skipped_read_does_not(
    parent, tmp_path
):
    # reviewer-b #11223 note 4: what the record guarantees across a process is a KNOWN d before the
    # first percept, so another width is refused; a restart that ignores the record re-draws P
    home, _ = parent
    assert _run(home, "widthprobe")["width_refused"] is True
    copy = tmp_path / "home"
    shutil.copytree(
        home, copy
    )  # the skip child's projection would write a record: not the shared home
    assert (
        _run(copy, "skipprobe")["width_refused"] is False
    )  # planted red 2, sharpened: it re-draws


def test_the_record_survives_a_crash_without_close_and_leaves_no_sidecar(tmp_path):
    # reviewer-b #11223 notes 5 and 6: durability does not depend on close(), and it is the lake
    home = tmp_path / "crash_home"
    crashed = _run(home, "crash")
    assert crashed["rec"] and crashed["state"]["blocked"] is False
    assert not list(home.glob("reservoir_projection*"))  # no sidecar: the lake holds the record
    assert _same(crashed, _run(home, "child"))  # a new process reads it back after the kill
