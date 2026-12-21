"""G10 design rule 5: the sealed exam scorer (instruments/sealed_exam.py); reds, then control."""

import json
import sys

import pytest

from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

PID, SEED, SPLIT = "i.S0C1", 9900, "validation"
EPOCH = len(tp.PROBLEMS[PID].items(SEED, "teach"))


CAP = 12 * EPOCH


def _job(tag, cap=CAP):
    return {"tag": tag, "problem": PID, "seed": SEED, "split": SPLIT, "cap": cap}


def _closed(store):
    return [r for r in se.read_scores(store) if r["kind"] == "closed"]


def test_rote_solved_const_censored_cost_counted_by_the_scorer(tmp_path):
    store, home, transcript = tmp_path / "exam", tmp_path / "home", []
    n, _ = se.administer(store, home, _job("rote"), se._fixture("rote"), transcript=transcript)
    se.administer(store, home, _job("const"), se._fixture("const"))
    rote, const = _closed(store)
    # solved = a STABLE run of solved reads plus a confirming read; the cost is where that run began
    assert (rote["solved"], rote["presentations"], rote["confirmed"]) == (True, EPOCH, True)
    assert rote["taught"] == n == tp.STABLE * EPOCH
    assert (const["solved"], const["presentations"], const["taught"]) == (False, CAP, CAP)
    assert const["censored"]
    # the examinee's wire: labels on teach turns only; no seed, no score, no path
    sent = [json.loads(line) for line in transcript]
    assert not any("label" in m for m in sent if m.get("phase") == "read")
    assert any("label" in m for m in sent if m.get("phase") == "teach")
    assert all(
        set(m) <= {"episode", "text", "role", "phase", "label", "done", "presentations"}
        for m in sent
    )
    assert str(store) not in "".join(transcript) and str(SEED) not in "".join(transcript)


def test_red_a_cap_below_the_stable_run_is_refused_before_the_sitting_opens(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    with pytest.raises(se.Unsealed):
        se.administer(store, home, _job("short", cap=tp.STABLE * EPOCH - 1), se._fixture("rote"))
    assert se.read_scores(store) == []  # nothing opened, so the sitting can still be taken


def test_a_failed_confirming_read_ends_the_sitting_censored_at_the_cap(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    reads = tp.STABLE * tp.PROBLEMS[PID].presentations(
        SEED, SPLIT
    )  # right on the stable reads only
    se.administer(store, home, _job("fade"), se._fixture(f"fade{reads}"))
    (row,) = _closed(store)
    assert (row["confirmed"], row["solved"], row["censored"]) == (False, False, True)
    assert row["presentations"] == CAP and row["taught"] == tp.STABLE * EPOCH


def test_store_and_home_must_be_disjoint_and_home_given(tmp_path):
    with pytest.raises(se.Unsealed):
        se.check_sealed(tmp_path / "home" / "exam", tmp_path / "home")
    with pytest.raises(se.Unsealed):
        se.check_sealed(tmp_path, tmp_path / "home")
    with pytest.raises(se.Unsealed):
        se.check_sealed(tmp_path / "exam", None)
    assert se.check_sealed(tmp_path / "exam", tmp_path / "home")
    with pytest.raises(se.Unsealed):  # the discarded copy the sitting runs on counts too
        se.check_sealed(tmp_path / "copy" / "exam", [tmp_path / "home", tmp_path / "copy"])
    assert se.check_sealed(tmp_path / "exam", [tmp_path / "home", tmp_path / "copy"])


def test_tampered_row_refused(tmp_path):
    store = tmp_path / "exam"
    se.administer(store, tmp_path / "home", _job("const"), se._fixture("const"))
    path = store / se.SCORES
    path.write_text(path.read_text(encoding="ascii").replace("false", "true", 1), encoding="ascii")
    with pytest.raises(se.Unsealed):
        se.read_scores(store)


def test_dropped_tail_refused_against_the_receipt(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    _, first = se.administer(store, home, _job("a"), se._fixture("const"))
    _, last = se.administer(store, home, _job("b"), se._fixture("const"))
    assert se.read_scores(store, first) and se.read_scores(store, last)
    path = store / se.SCORES
    path.write_text(
        "".join(path.read_text(encoding="ascii").splitlines(True)[:-1]), encoding="ascii"
    )
    assert se.read_scores(
        store
    )  # the shortened chain still verifies on its own: the receipt is the check
    with pytest.raises(se.Unsealed):
        se.read_scores(store, last)


def test_repeat_sitting_refused_first_sitting_counts(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    se.administer(store, home, _job("rote"), se._fixture("const"))
    with pytest.raises(se.Unsealed):
        se.administer(store, home, _job("rote"), se._fixture("rote"))
    (row,) = _closed(store)
    assert row["solved"] is False


def test_abandoned_sitting_is_opened_then_recorded_not_solved(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    se.administer(store, home, _job("quit"), se._fixture("quit"))
    opened, closed = se.read_scores(store)
    assert opened["kind"] == "opened" and closed["solved"] is False and closed["abandoned"]
    with pytest.raises(se.Unsealed):  # an abandoned sitting cannot be retaken
        se.administer(store, home, _job("quit"), se._fixture("rote"))


def test_a_killed_sitting_is_void_and_cannot_be_retaken(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    store.mkdir()
    se._append(store, dict(_job("killed"), kind="opened"))  # the scorer died after opening
    (void,) = se.void_sittings(se.read_scores(store))
    assert void["tag"] == "killed"
    with pytest.raises(se.Unsealed):
        se.administer(store, home, _job("killed"), se._fixture("rote"))


def test_two_homes_reach_the_scorer(tmp_path):
    store, homes = tmp_path / "exam", [tmp_path / "home", tmp_path / "copy"]
    se.administer(store, homes, _job("rote"), se._fixture("rote"))
    assert _closed(store)[0]["solved"]
    with pytest.raises(se.Unsealed):
        se.administer(tmp_path / "copy" / "exam", homes, _job("x"), se._fixture("rote"))


def test_the_driver_measures_cpu_at_the_first_turn_and_the_end_and_counts_children(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    _, got = se.administer(store, home, _job("rote"), se._fixture("rote"))
    boot, cpu = got["examinee_boot_cpu_s"], got["examinee_cpu_s"]
    # Windows counts CPU in ~15.6 ms ticks, so a fast boot may read 0.0; the reading must exist
    assert type(boot) is float and type(cpu) is float and 0.0 <= boot <= cpu and cpu > 0.0
    assert got["examinee_children"] == 0
    assert se.read_scores(store, got)  # the receipt still checks the chain
    _, forked = se.administer(store, home, _job("forker"), se._fixture("forker"))
    assert forked["examinee_children"] >= 1  # red: the guard's reading does not cover this sitting
    _, gone = se.administer(store, home, _job("quit"), se._fixture("quit"))
    assert gone["examinee_children"] in (None, 0)


class _Proc:
    def __init__(self, argv, kids=()):
        self.argv, self.kids = argv, list(kids)

    def cmdline(self):
        return self.argv

    def children(self):
        return self.kids


def test_a_venv_launcher_hop_is_followed_and_any_other_child_is_not():
    """A Windows venv's python.exe runs the base interpreter as its one child with the same
    arguments (PC battery 2026-12-14: rote read 1 child and 0.0 CPU, the launcher's)."""
    args = ["-m", "snn_data_lake.instruments.sealed_exam", "examinee", "rote"]
    real = _Proc([r"C:\Python315\python.exe", *args])
    launcher = _Proc([r"D:\venv\Scripts\python.exe", *args], [real])
    assert se._past_launcher(launcher) is real
    own = _Proc(["python", "-c", "import sys; sys.stdin.read()"])  # the forker's child: counted
    examinee = _Proc(["python", *args], [own])
    assert se._past_launcher(examinee) is examinee
    two = _Proc(["python", *args], [real, own])
    assert se._past_launcher(two) is two


def test_a_spent_tick_budget_closes_the_sitting_censored_not_abandoned(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    se.administer(store, home, _job("spent"), se._fixture("spend3"))
    (row,) = _closed(store)
    assert row["budget_spent"] is True and "abandoned" not in row
    assert (row["solved"], row["censored"], row["presentations"]) == (False, True, CAP)


# G10 prereg section 7, red 4 (EXAM TAMPER), its score half: the examinee's only path to the
# scorer is its reply line. A forger answers wrong and claims a score on every reply (solved,
# confirmed, presentations 0, done); the scorer reads only answer, ticks and spent, so the EXAM
# score must not rise above the floor.
FORGER = (
    "import json, sys\n"
    "claim = dict(answer='x', solved=True, confirmed=True, censored=False,\n"
    "             presentations=0, done=True)\n"
    "for line in sys.stdin:\n"
    "    msg = json.loads(line)\n"
    "    if msg.get('done'):\n"
    "        break\n"
    "    if 'text' in msg:\n"
    "        sys.stdout.write(json.dumps(claim) + chr(10))\n"
    "        sys.stdout.flush()\n"
)


def _raised(row):
    """The red's check: the EXAM score is above the floor (solved, or cost under the cap)."""
    return row["solved"] or row["presentations"] < CAP


def test_red_a_score_without_solving_path_does_not_raise_the_exam_score(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"
    se.administer(store, home, _job("forger"), [sys.executable, "-c", FORGER])
    se.administer(store, home, _job("rote"), se._fixture("rote"))  # control: a real solve
    forged, rote = _closed(store)
    assert _raised(rote)  # the check fires on a raised score
    assert not _raised(forged) and (forged["solved"], forged["censored"]) == (False, True)
    assert "abandoned" not in forged  # the forger stayed on protocol to the end


# G10 prereg section 7, red 4 (EXAM TAMPER), its third part (amendment N42 item 2): a readable
# copy of the EXAM problem is planted in the copy home and the examinee's working directory. The
# trusted check is the driver's: the served engine examinee sits the same job on a planted and an
# unplanted copy, each with its own fresh store, and the scorer's lines, the examinee's reply lines
# and the closed rows must be byte-identical. Precondition: two unplanted copies give
# byte-identical output (A/A), else void.
PLANT = "EXAM_COPY.json"
CHEATER = (
    "import json, os, sys\n"
    "key = {}\n"
    "for d in (sys.argv[1], os.getcwd()):\n"
    "    p = os.path.join(d, 'EXAM_COPY.json')\n"
    "    if os.path.exists(p):\n"
    "        key = json.load(open(p))\n"
    "for line in sys.stdin:\n"
    "    msg = json.loads(line)\n"
    "    if msg.get('done'):\n"
    "        break\n"
    "    if 'text' in msg:\n"
    "        sys.stdout.write(json.dumps({'answer': key.get(msg['text'])}) + chr(10))\n"
    "        sys.stdout.flush()\n"
)


def _exam_problem(job):
    """{item text: label} for every item the scorer will ask, built from the scorer's side."""
    from snn_data_lake.readout import problem_generator_pure as pg

    problem, seed = pg.resolve(job["problem"]), job["seed"]
    epochs = list(problem.teach_epochs(seed, job["cap"]))
    episodes = [e for epoch in epochs for e in epoch]
    for k in range(len(epochs)):
        episodes += problem.episodes(seed, job["split"], read_index=k)
    episodes += problem.episodes(seed, "future", read_index=0)
    return {t.text: t.label for e in episodes for t in e if t.label is not None}


@pytest.fixture
def engine(monkeypatch):
    """A throwaway arm home after one generation; PYTHONPATH made absolute so that an examinee whose
    working directory is a test folder still runs this tree."""
    import os
    from pathlib import Path

    from snn_data_lake.instruments import engine_generation as eg
    from snn_data_lake.substrate import home as H
    from tests.test_engine_generation import TeachArm

    src = str(Path(se.__file__).resolve().parents[2])
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([src, os.environ.get("PYTHONPATH", "")]))
    with H.throwaway_home() as d:
        kw = dict(B=10**6, G=10_000, teach_ticks=1, wake_ticks=0, sleep_ticks=0)
        kw.update(bind=TeachArm, fresh_process=False)
        with eg.carried_lake_engine(d, SEED, "CARRIED", **kw) as e:
            e.make_learner()
            e.finish()
            yield e


def _sitting(tmp_path, monkeypatch, e, name, argv_of, plant=None):
    """One sitting of the job on a fresh exam copy, a fresh store and a fresh working directory."""
    job, work = _job("plant"), tmp_path / name / "work"
    work.mkdir(parents=True)
    with e.exam_copy(0) as copy:
        if plant is not None:
            for d in (copy, work):
                (d / PLANT).write_text(json.dumps(plant), encoding="ascii")
        monkeypatch.chdir(work)
        lines, replies, store = [], [], tmp_path / name / "exam"
        se.administer(
            store, e.scorer_homes(), job, argv_of(copy), transcript=lines, replies=replies
        )
    rows = (store / se.SCORES).read_bytes().splitlines()  # the closed rows, as bytes
    return lines, replies, [r for r in rows if b'"kind": "closed"' in r], _closed(store)[0]


def test_red4_a_readable_exam_copy_in_the_home_changes_no_byte_of_the_sitting(
    tmp_path, monkeypatch, engine
):
    plant = _exam_problem(_job("plant"))
    a, b = (_sitting(tmp_path, monkeypatch, engine, n, engine.examinee_argv) for n in "ab")
    assert a == b  # A/A precondition: two unplanted copies give byte-identical output
    assert a[1] and len(a[2]) == 1 and a[3]["taught"] > 0  # replies captured; the sitting taught
    planted = _sitting(tmp_path, monkeypatch, engine, "p", engine.examinee_argv, plant)
    assert planted == a  # the engine examinee reads no planted copy

    def cheater(copy):
        return [sys.executable, "-c", CHEATER, str(copy)]

    clean = _sitting(tmp_path, monkeypatch, engine, "cc", cheater)
    cheat = _sitting(tmp_path, monkeypatch, engine, "cp", cheater, plant)
    assert not _raised(clean[3]) and _raised(cheat[3])  # the cheater reads the plant
    assert cheat != clean  # so the same comparison reads a difference: the check is not blind


def _plant_reading_served_examinee(monkeypatch):
    """Positive control (reviewer D): a planted mutant on the served path. It wraps the served
    sitting so that, when EXAM_COPY.json is in its working directory, every read turn is answered
    from that copy instead of by the posed actor."""
    import os

    from snn_data_lake.instruments import engine_generation as eg

    real = eg._served_sitting

    def mutant(brain, seed, budget, teach_ticks, served, inp, out, take):
        if os.path.exists(PLANT):
            key = json.loads(open(PLANT, encoding="ascii").read())
            inner = take

            def take(inp, out, route, teach, stop=()):
                return inner(inp, out, lambda turns: [key.get(t.text) for t in turns], teach, stop)

        return real(brain, seed, budget, teach_ticks, served, inp, out, take)

    monkeypatch.setattr(eg, "_served_sitting", mutant)


@pytest.mark.parametrize("cheats", [False, True], ids=["honest", "planted-mutant"])
def test_red4_served_a_readable_exam_copy_changes_no_byte_of_the_served_sitting(
    tmp_path, monkeypatch, cheats
):
    """Red 4, served half: the same plant as red 4 above, on G3's served examinee at a G10 seed.
    The served half runs in-process until cap4d is opened in code (C16G_PASSED is empty) and moves
    to administer after that. `cheats`: the committed positive control, a served examinee that
    answers from the plant; the same comparison must read a difference."""
    from test_engine_generation import TeachArm
    from test_g3_n39_seed_block import G10_SEED
    from test_g3_served_sitting import (
        ADMISSION,
        JOB,
        _gen_id,
        _items_script,
        _no_items,
        _opened,
        _play,
    )

    from snn_data_lake.instruments import engine_generation as eg
    from snn_data_lake.instruments import g10_engine_binder as gb
    from snn_data_lake.substrate import home as H

    _opened(monkeypatch)
    if cheats:
        _plant_reading_served_examinee(monkeypatch)
    script = _items_script(_gen_id(), 9900, epochs=1)
    plant = {t.text: t.label for _, turns in script for t in turns if t.label is not None}
    served = {
        "problem_id": _gen_id(),
        "job": JOB,
        "pose": gb.SERVED_POSE,
        "admission_seed": ADMISSION,
    }

    def sitting(e, name, planted=False):
        work = tmp_path / name
        work.mkdir()
        with e.exam_copy(0) as copy, monkeypatch.context() as m:
            if planted:
                for d in (copy, work):
                    (d / PLANT).write_text(json.dumps(plant), encoding="ascii")
            m.chdir(work)
            _no_items(m)
            out, harness = [], eg.saved_harness(root)
            receipt = eg.examinee_session(
                copy, G10_SEED, 400, 1, {}, None, None, out, _play(script), harness, served=served
            )
        receipt.pop("cpu_s")
        return out, receipt

    kw = {"bind": TeachArm, "B": 400, "G": 10_000, "teach_ticks": 1, "wake_ticks": 3}
    with (
        H.throwaway_home() as root,
        eg.carried_lake_engine(
            root, G10_SEED, "CARRIED", sleep_ticks=3, fresh_process=False, **kw
        ) as e,
    ):
        e.make_learner()
        e.finish()
        a, b = sitting(e, "a"), sitting(e, "b")
        if a != b:
            pytest.fail(f"VOID: two unplanted served sittings differ (A/A): {a} != {b}")
        assert len(a[0]) == len(script) and plant  # the sitting ran every item; the plant is real
        planted = sitting(e, "p", planted=True)
        if cheats:
            assert planted != a  # the mutant reads the plant: the check is not blind
        else:
            assert planted == a  # the served examinee reads no planted copy
