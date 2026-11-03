"""D-R0 round 1: the drift instrument, its reader and the Part A driver, on synthetic data only."""

import importlib.util
import random
import sys
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.instruments import representational_drift as rd
from snn_data_lake.sensorimotor import ophys_ingest

_spec = importlib.util.spec_from_file_location(
    "d_r0_partA", Path(__file__).resolve().parents[1] / "tools" / "d_r0_partA.py"
)
partA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(partA)


def test_d_r0_drift_selfcheck():
    assert rd._selfcheck() == 0


def test_d_r0_ingest_selfcheck():
    assert ophys_ingest._selfcheck() == 0


def test_d_r0_pinned_reference_is_the_built_estimator():
    ref = rd.load_reference()
    now = rd.reference(n=200, seed=rd.SEED_REF)
    assert ref["n"] == 2000 and ref["seed"] == 20261104
    assert abs(now["doses"]["0.7"]["mean"] - ref["doses"]["0.7"]["mean"]) < 0.05


def test_d_r0_stability_index_reads_no_drift_and_drift():
    s1, s2 = rd.synth_pair(30, 0.0, 1)
    d1, d2 = rd.synth_pair(30, 0.85, 1)
    flat = rd.population_rdi(s1, s2, rd.stability_index, 1).mean()
    moved = rd.population_rdi(d1, d2, rd.stability_index, 1).mean()
    assert abs(flat) < 0.05 < moved


def test_d_r0_driver_split_is_the_sealed_draw():
    assert sorted(random.Random(20261103).sample(range(1, 13), 4)) == list(partA.DEV)
    assert sorted(partA.DEV + partA.HELD_OUT) == list(range(1, 13))


def test_d_r0_driver_refuses_held_out_without_the_amendment(tmp_path):
    ev = tmp_path / "ev.md"
    ev.write_text("# pre-reg\nno amendment here\n", encoding="utf-8")
    with pytest.raises(partA.HeldOutRefused, match="no FROZEN-SHA"):
        partA.refuse_held_out_unless_frozen(ev, head="a" * 40)
    ev.write_text("x\nFROZEN-SHA 2026-11-10 " + "b" * 40 + "\n", encoding="utf-8")
    with pytest.raises(partA.HeldOutRefused, match="not the frozen sha"):
        partA.refuse_held_out_unless_frozen(ev, head="a" * 40)


def test_d_r0_driver_run_refuses_held_out_on_the_registered_file():
    with pytest.raises(partA.HeldOutRefused):
        partA.run("heldout")


def _field(dose_mov, dose_pdg, n=6, weeks=(2, 3), seed=5):
    mov1, mov_w = rd.synth_pair(n, dose_mov, seed, trials=30)
    pdg1, pdg_w = rd.synth_pair(n, dose_pdg, seed + 1)
    return partA.FieldData(
        mov1,
        pdg1,
        {w: mov_w for w in weeks},
        {w: pdg_w for w in weeks},
        {w: np.ones(n, bool) for w in weeks},
    )


def test_d_r0_driver_e1_sign_follows_which_stimulus_drifts():
    more_mov = _field(0.85, 0.0)
    more_pdg = _field(0.0, 0.85)
    assert partA.field_d(more_mov) > 0.05
    assert partA.field_d(more_pdg) < -0.05


def test_d_r0_driver_field_d_is_none_with_no_present_neuron():
    f = _field(0.5, 0.5)
    empty = f._replace(present={w: np.zeros(6, bool) for w in f.present})
    assert partA.field_d(empty) is None


@pytest.fixture(autouse=True)
def _main_file_restored():
    main = sys.modules["__main__"]
    had, saved = hasattr(main, "__file__"), getattr(main, "__file__", None)
    yield
    if had:
        main.__file__ = saved


def _repo(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tools").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    for tool in ophys_ingest.ALLOWED_CALLERS:  # the logged calling script must exist
        (tmp_path / tool).write_text("# tool\n", encoding="utf-8")
    for cmd in (
        ["init", "-q"],
        ["add", "."],
        ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i"],
    ):
        ophys_ingest._git(tmp_path, *cmd)
    sys.modules["__main__"].__file__ = str(
        tmp_path / "tools" / "d_r0_partA.py"
    )  # the allowed caller
    return tmp_path


def _mat(tmp_path):
    from scipy.io import savemat

    from snn_data_lake.sensorimotor.organoid_ingest import stream_sha256

    mat = tmp_path / "unpinned.mat"
    savemat(mat, {"RespMat": np.arange(6.0)})
    sha, size = stream_sha256(mat)
    return mat, {"path": "unpinned.mat", "size": size, "sha256": sha, "split": "dev"}


def test_d_r0_ingest_refuses_a_file_absent_from_the_pin(tmp_path):
    repo = _repo(tmp_path)
    mat, entry = _mat(tmp_path)
    pin = {"license": "spdx:CC0-1.0", "assets": []}
    with pytest.raises(ophys_ingest.IngestRefused):
        ophys_ingest.read_response(
            mat, pin, "dev", tmp_path, repo, repo / "tools" / "d_r0_dev_log.jsonl"
        )


def test_d_r0_ingest_refuses_a_read_from_an_interactive_main(tmp_path, monkeypatch):
    import sys
    import types

    repo = _repo(tmp_path)
    mat, entry = _mat(tmp_path)
    pin = {"license": "spdx:CC0-1.0", "assets": [entry]}
    log = repo / "tools" / "d_r0_dev_log.jsonl"
    monkeypatch.setitem(sys.modules, "__main__", types.ModuleType("__main__"))
    with pytest.raises(ophys_ingest.IngestRefused, match="interactive"):
        ophys_ingest.read_response(mat, pin, "dev", tmp_path, repo, log)
    assert not log.exists()


_DEV_LINES = "DEV-AGREEMENT MET 2026-11-08\nDEV-CONTROL MET 2026-11-07\n"


def _gate(tmp_path, text, **kw):
    ev = tmp_path / "ev.md"
    ev.write_text(text + "FROZEN-SHA 2026-11-10 " + "b" * 40 + "\n", encoding="utf-8")
    return partA.refuse_held_out_unless_frozen(ev, head="b" * 40, **kw)


def test_d_r0_driver_held_out_needs_the_dev_agreement_line(tmp_path):
    with pytest.raises(partA.HeldOutRefused, match="DEV-AGREEMENT"):
        _gate(
            tmp_path,
            "DEV-CONTROL MET 2026-11-07\n",
            selfchecks=lambda: [],
            log_committed=lambda: True,
        )


def test_d_r0_driver_held_out_needs_the_dev_control_line(tmp_path):
    with pytest.raises(partA.HeldOutRefused, match="DEV-CONTROL"):
        _gate(
            tmp_path,
            "DEV-AGREEMENT MET 2026-11-08\n",
            selfchecks=lambda: [],
            log_committed=lambda: True,
        )


def test_d_r0_driver_held_out_needs_both_selfchecks_green(tmp_path):
    with pytest.raises(partA.HeldOutRefused, match="self-check"):
        _gate(tmp_path, _DEV_LINES, selfchecks=lambda: ["ophys_ingest"], log_committed=lambda: True)


def test_d_r0_driver_held_out_needs_the_dev_log_committed(tmp_path):
    with pytest.raises(partA.HeldOutRefused, match="dev log"):
        _gate(tmp_path, _DEV_LINES, selfchecks=lambda: [], log_committed=lambda: False)


def test_d_r0_driver_held_out_green_when_every_condition_holds(tmp_path):
    assert (
        _gate(tmp_path, _DEV_LINES, selfchecks=lambda: [], log_committed=lambda: True) == "b" * 40
    )


def test_d_r0_driver_dev_log_committed_reads_git(tmp_path):
    repo = _repo(tmp_path)
    log = repo / "tools" / "d_r0_dev_log.jsonl"
    assert not partA.dev_log_committed(repo, log)
    log.write_text("{}\n", encoding="utf-8")
    assert not partA.dev_log_committed(repo, log)
    ophys_ingest._git(repo, "add", ".")
    ophys_ingest._git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "log")
    assert partA.dev_log_committed(repo, log)
    log.write_text("{}\n{}\n", encoding="utf-8")
    assert not partA.dev_log_committed(repo, log)


def test_d_r0_driver_refuses_to_start_while_its_result_file_is_dirty(tmp_path):
    repo = _repo(tmp_path)
    out = repo / "tools" / "d_r0_partA.json"
    assert not partA.result_file_dirty(repo, out)
    out.write_text("{}", encoding="utf-8")
    assert partA.result_file_dirty(repo, out)


def _pin(*rows):
    return {
        "assets": [{"path": p, "sha256": sha, "split": sp, "mouse": None} for p, sha, sp in rows]
    }


def _dev_log(tmp_path, *shas):
    import json

    log = tmp_path / "dev_log.jsonl"
    log.write_text(
        "".join(
            json.dumps({"commit": "a" * 40, "files": [{"path": "x.mat", "sha256": sha}]}) + "\n"
            for sha in shas
        ),
        encoding="utf-8",
    )
    return log


_PIN = _pin(
    ("Main experiments/Mouse 1/r.mat", "h" * 64, "held-out"),
    ("Prism experiments/Mouse 2/r.mat", "h" * 64, "held-out"),
    ("Main experiments/Mouse 2/r.mat", "d" * 64, "dev"),
    ("Inhibitory experiments/Mouse 1/r.mat", "n" * 64, "none"),
)


def test_d_r0_driver_held_out_read_once_refuses_a_logged_held_out_file(tmp_path):
    log = _dev_log(tmp_path, "d" * 64, "h" * 64)
    assert partA.held_out_read_in_log(log, _PIN)
    with pytest.raises(partA.HeldOutRefused, match="read ONCE"):
        _gate(
            tmp_path,
            _DEV_LINES,
            selfchecks=lambda: [],
            log_committed=lambda: True,
            held_out_logged=lambda: partA.held_out_read_in_log(log, _PIN),
        )


def test_d_r0_driver_held_out_read_once_sees_a_prism_copy_under_a_dev_numbered_path(tmp_path):
    # the log row's path says nothing; only the sha (pin: held-out) decides
    log = _dev_log(tmp_path, "h" * 64)
    assert partA.held_out_read_in_log(log, _PIN)


def test_d_r0_driver_held_out_read_once_fails_closed_on_a_sha_absent_from_the_pin(tmp_path):
    assert partA.held_out_read_in_log(_dev_log(tmp_path, "z" * 64), _PIN)


def test_d_r0_driver_held_out_read_once_passes_a_dev_only_log(tmp_path):
    assert not partA.held_out_read_in_log(_dev_log(tmp_path, "d" * 64, "n" * 64), _PIN)
    assert not partA.held_out_read_in_log(tmp_path / "absent.jsonl", _PIN)


def test_d_r0_driver_the_tracked_pin_split_is_the_sealed_draw(tmp_path):
    import json

    pin = json.loads(partA.PIN_PATH.read_text(encoding="utf-8"))
    assets = pin["assets"]
    mice = lambda sp: sorted({a["mouse"] for a in assets if a["split"] == sp})  # noqa: E731
    assert mice("held-out") == sorted(partA.HELD_OUT)
    assert mice("dev") == sorted(partA.DEV)
    for a in assets:
        if not a["path"].startswith("Main experiments/") and a["split"] != "none":
            assert a.get("copy_of"), a["path"]
    prism_held = next(
        a for a in assets if a["split"] == "held-out" and a["path"].startswith("Prism")
    )
    assert partA.held_out_read_in_log(_dev_log(tmp_path, prism_held["sha256"]), pin)


def test_d_r0_driver_held_out_read_once_is_checked_before_the_selfchecks(tmp_path):
    def boom():
        raise AssertionError("self-checks ran before the read-once check")

    with pytest.raises(partA.HeldOutRefused, match="read ONCE"):
        _gate(
            tmp_path,
            _DEV_LINES,
            selfchecks=boom,
            log_committed=lambda: True,
            held_out_logged=lambda: True,
        )


def _read_with_split(tmp_path, pin_split, call_split):
    repo = _repo(tmp_path)
    mat, entry = _mat(tmp_path)
    entry["split"] = pin_split
    pin = {"license": "spdx:CC0-1.0", "assets": [entry]}
    log = repo / "tools" / "d_r0_dev_log.jsonl"
    return ophys_ingest.read_response(
        mat, pin, split=call_split, data_dir=tmp_path, root=repo, log_path=log
    ), log


def test_d_r0_ingest_refuses_a_held_out_entry_read_as_dev(tmp_path):
    with pytest.raises(ophys_ingest.IngestRefused, match="split"):
        _read_with_split(tmp_path, "held-out", "dev")


def test_d_r0_ingest_refuses_a_dev_entry_read_as_held_out(tmp_path):
    with pytest.raises(ophys_ingest.IngestRefused, match="split"):
        _read_with_split(tmp_path, "dev", "heldout")


def test_d_r0_ingest_refuses_a_split_none_entry_in_either_split(tmp_path):
    for call in ("dev", "heldout"):
        sub = tmp_path / call
        sub.mkdir()
        with pytest.raises(ophys_ingest.IngestRefused, match="split"):
            _read_with_split(sub, "none", call)


def test_d_r0_ingest_reads_an_entry_whose_split_matches(tmp_path):
    for pin_split, call in (("dev", "dev"), ("held-out", "heldout")):
        sub = tmp_path / call
        sub.mkdir()
        data, _ = _read_with_split(sub, pin_split, call)
        assert "RespMat" in data


# --- read_field: synthetic .mat files in the deposit's layout (no real data) ---
T_FR, P_FR = 5, 4  # NatMov / PDG frames (the real files have 300 / 720)


def _write_field(d, n, sessions, t=8, plant=None, flags=None, pdg_s=None, pdg_t=8, pdg_n=None):
    from scipy.io import savemat

    d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    mov = rng.random((t, T_FR, n, sessions))
    pdg = rng.random((pdg_t, P_FR, pdg_n or n, pdg_s or sessions))
    if plant:
        mov[plant[0]] = plant[1]
    f = {
        "pdg": np.ones(n, np.uint8),
        "mov": np.ones(n, np.uint8),
        "quality": np.full(n, 4, np.uint8),
        "pres": np.ones((n, sessions), np.uint8),
    }
    for k, v in (flags or {}).items():
        f[k] = v
    savemat(
        d / "RespData.mat",
        {
            "RespData": {
                "PDG": {"RespMat_Full": pdg},
                "NatMov": {"RespMat_onTime": mov, "RespMat_Full": mov},
            }
        },
    )
    savemat(
        d / "RoiINFO.mat",
        {
            "RoiINFO": {
                "PDG_Responsive_thresh": f["pdg"],
                "NatMov_Responsive_thresh": f["mov"],
                "quality": f["quality"],
                "presence": f["pres"],
            }
        },
    )
    return mov, pdg


def _field_pin(root, fields):
    """fields: {(mouse, window_or_None): split}; pins the .mat files _write_field wrote."""
    from snn_data_lake.sensorimotor.organoid_ingest import stream_sha256

    assets = []
    for (mouse, win), sp in fields.items():
        sub = f"Main experiments/Mouse {mouse}" + (f"/Window {win}" if win else "")
        for name in ("RespData.mat", "RoiINFO.mat"):
            sha, size = stream_sha256(root / sub / name)
            assets.append({"path": f"{sub}/{name}", "size": size, "sha256": sha, "split": sp})
    return {"license": "spdx:CC0-1.0", "assets": assets}


def _read(tmp_path, mouse, split, pin):
    (tmp_path / "repo").mkdir(parents=True, exist_ok=True)
    repo = _repo(tmp_path / "repo")
    return partA.read_field(
        mouse,
        split,
        tmp_path / "data",
        pin,
        root=repo,
        log_path=repo / "tools" / "d_r0_dev_log.jsonl",
    )


def _dirs(tmp_path, mouse, win=None):
    sub = f"Main experiments/Mouse {mouse}" + (f"/Window {win}" if win else "")
    return tmp_path / "data" / sub


def test_d_r0_read_field_transposes_to_neurons_trials_frames(tmp_path):
    mov, pdg = _write_field(_dirs(tmp_path, 10), 6, 7, plant=((2, 3, 4, 5), 99.0))
    # plant at (trial 2, frame 3, neuron 4, session 5); neuron 4 is the 5th eligible
    pin = _field_pin(tmp_path / "data", {(10, None): "dev"})
    (f,) = _read(tmp_path, 10, "dev", pin)
    assert f.mov[6][4, 2, 3] == 99.0
    assert f.mov1.shape == (6, 8, T_FR) and f.pdg1.shape == (6, 8, P_FR)
    assert np.array_equal(f.pdg1[1], pdg[:, :, 1, 0])


def test_d_r0_read_field_excludes_a_neuron_failing_any_one_condition(tmp_path):
    n = 8
    z = np.ones(n, np.uint8)
    cases = {
        "pdg": {"pdg": np.where(np.arange(n) == 1, 0, z).astype(np.uint8)},
        "mov": {"mov": np.where(np.arange(n) == 2, 0, z).astype(np.uint8)},
        "quality": {"quality": np.where(np.arange(n) == 3, 2, 4).astype(np.uint8)},
        "presence": {
            "pres": np.where(np.arange(n)[:, None] == 4, 0, np.ones((n, 7))).astype(np.uint8)
        },
    }
    for name, flags in cases.items():
        sub = tmp_path / name
        _write_field(_dirs(sub, 10), n, 7, flags=flags)
        pin = _field_pin(sub / "data", {(10, None): "dev"})
        (f,) = _read(sub, 10, "dev", pin)
        assert f.mov1.shape[0] == n - 1, name
    # a neuron at the boundary: quality exactly 3 stays
    _write_field(_dirs(tmp_path / "q3", 10), n, 7, flags={"quality": np.full(n, 3, np.uint8)})
    pin = _field_pin(tmp_path / "q3" / "data", {(10, None): "dev"})
    assert _read(tmp_path / "q3", 10, "dev", pin)[0].mov1.shape[0] == n


def test_d_r0_read_field_present_is_the_week_presence_of_the_eligible(tmp_path):
    pres = np.ones((6, 7), np.uint8)
    pres[2, 3] = 0
    _write_field(_dirs(tmp_path, 10), 6, 7, flags={"pres": pres})
    pin = _field_pin(tmp_path / "data", {(10, None): "dev"})
    (f,) = _read(tmp_path, 10, "dev", pin)
    assert list(f.present) == [2, 3, 4, 5, 6, 7]  # week = session + 1
    assert not f.present[4][2] and f.present[4][1]


def test_d_r0_read_field_mouse_7_week_map_and_a_wrong_session_count(tmp_path):
    for mouse, weeks in ((7, [2, 3, 5, 6, 7]), (8, [2, 4, 5, 6])):
        sub = tmp_path / str(mouse)
        _write_field(_dirs(sub, mouse), 6, len(weeks) + 1)
        pin = _field_pin(sub / "data", {(mouse, None): "held-out"})
        (f,) = _read(sub, mouse, "heldout", pin)
        assert list(f.mov) == weeks, mouse
    sub = tmp_path / "bad"
    _write_field(_dirs(sub, 7), 6, 5)  # S=5 but weeks 1,2,3,5,6,7 listed
    pin = _field_pin(sub / "data", {(7, None): "held-out"})
    with pytest.raises(ValueError, match="sessions"):
        _read(sub, 7, "heldout", pin)


def test_d_r0_read_field_mouse_2_gives_two_fields(tmp_path):
    _write_field(_dirs(tmp_path, 2, 1), 6, 7)
    _write_field(_dirs(tmp_path, 2, 2), 9, 7)
    pin = _field_pin(tmp_path / "data", {(2, 1): "dev", (2, 2): "dev"})
    fields = _read(tmp_path, 2, "dev", pin)
    assert [f.mov1.shape[0] for f in fields] == [6, 9]


def test_d_r0_read_field_refuses_a_held_out_mouse_in_the_dev_split(tmp_path):
    _write_field(_dirs(tmp_path, 7), 6, 6)
    pin = _field_pin(tmp_path / "data", {(7, None): "held-out"})
    with pytest.raises(ophys_ingest.IngestRefused, match="split"):
        _read(tmp_path, 7, "dev", pin)


def test_d_r0_read_field_loads_t20_and_t30(tmp_path):
    for t in (20, 30):
        sub = tmp_path / str(t)
        _write_field(_dirs(sub, 10), 6, 7, t=t)
        pin = _field_pin(sub / "data", {(10, None): "dev"})
        assert _read(sub, 10, "dev", pin)[0].mov1.shape[1] == t


def test_d_r0_run_passes_the_split_to_the_reader():
    calls = []

    def reader(mouse, split):
        calls.append((mouse, split))
        return [_field(0.5, 0.5)]

    out = partA.run("dev", reader=reader)
    assert calls == [(m, "dev") for m in partA.DEV]
    assert set(out["D"]) == set(partA.DEV)


def test_d_r0_run_hands_data_dir_to_read_field(monkeypatch, tmp_path):
    seen = []

    def fake(mouse, split, data_dir):
        seen.append((mouse, split, data_dir))
        return [_field(0.5, 0.5)]

    monkeypatch.setattr(partA, "read_field", fake)
    partA.run("dev", data_dir=tmp_path)
    assert {s[2] for s in seen} == {tmp_path} and len(seen) == 4


def test_d_r0_main_has_a_data_dir_flag(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(partA, "run", lambda split, **kw: seen.update(split=split, **kw) or {})
    monkeypatch.setattr(partA, "OUT", tmp_path / "out.json")
    partA.main(["--split", "dev", "--data-dir", str(tmp_path)])
    assert seen == {"split": "dev", "data_dir": tmp_path}


def _shape_case(tmp_path, **kw):
    n = 6
    _write_field(_dirs(tmp_path, 10), n, 7, **kw)
    pin = _field_pin(tmp_path / "data", {(10, None): "dev"})
    return _read(tmp_path, 10, "dev", pin)


def test_d_r0_read_field_refuses_pdg_sessions_not_equal_to_mov_sessions(tmp_path):
    with pytest.raises(ValueError, match="sessions"):
        _shape_case(tmp_path, pdg_s=8)


def test_d_r0_read_field_refuses_presence_columns_not_equal_to_sessions(tmp_path):
    with pytest.raises(ValueError, match="presence"):
        _shape_case(tmp_path, flags={"pres": np.ones((6, 8), np.uint8)})


def test_d_r0_read_field_refuses_a_pdg_axis_that_cannot_be_half_split(tmp_path):
    with pytest.raises(ValueError, match=r"1\.4"):
        _shape_case(tmp_path, pdg_t=1)


def test_d_r0_read_field_loads_more_than_8_pdg_trials(tmp_path):
    # pre-reg 1.4: 50 iterations at 8 trials, 100 if more - no exclusion for a longer PDG axis
    assert _shape_case(tmp_path, pdg_t=10)[0].pdg1.shape[1] == 10
    assert _shape_case(tmp_path / "six", pdg_t=6)[0].pdg1.shape[1] == 6


def test_d_r0_read_field_refuses_an_empty_trial_axis(tmp_path, monkeypatch):
    from types import SimpleNamespace as NS

    for t_mov, t_pdg in ((0, 8), (8, 0)):

        def fake(path, pin, split, t_mov=t_mov, t_pdg=t_pdg, **kw):
            n, s = 4, 7
            if path.name == "RoiINFO.mat":
                one = np.ones(n, np.uint8)
                roi = NS(
                    PDG_Responsive_thresh=one,
                    NatMov_Responsive_thresh=one,
                    quality=one * 4,
                    presence=np.ones((n, s), np.uint8),
                )
                return {"RoiINFO": roi}
            resp = NS(
                PDG=NS(RespMat_Full=np.zeros((t_pdg, P_FR, n, s))),
                NatMov=NS(RespMat_onTime=np.zeros((t_mov, T_FR, n, s))),
            )
            return {"RespData": resp}

        monkeypatch.setattr(partA, "read_response", fake)
        pin = {"assets": [{"path": "Main experiments/Mouse 10/RespData.mat"}]}
        with pytest.raises(ValueError):
            partA.read_field(10, "dev", tmp_path, pin)


def test_d_r0_read_field_refuses_fewer_than_8_mov_trials(tmp_path):
    with pytest.raises(ValueError, match=r"amendment 9: T=7 < 8 MOV trials"):
        _shape_case(tmp_path, t=7)
    assert _shape_case(tmp_path / "ok", t=8)[0].mov1.shape[1] == 8


def test_d_r0_mov_control_takes_the_trials_per_arm(monkeypatch):
    seen = []
    real = rd.population_rdi

    def spy(s1, s2, fn, seed):
        seen.append(s1.shape[1])
        return real(s1, s2, fn, seed)

    monkeypatch.setattr(rd, "population_rdi", spy)
    rd.mov_vs_mov_control_verdict(20, trials=10)
    assert seen == [10, 10]
    seen.clear()
    rd.mov_vs_mov_control_verdict(20)
    assert seen == [15, 15]


def _caller_case(tmp_path):
    repo = _repo(tmp_path)
    mat, entry = _mat(tmp_path)
    pin = {"license": "spdx:CC0-1.0", "assets": [entry]}
    return repo, mat, pin, repo / "tools" / "d_r0_dev_log.jsonl"


def test_d_r0_ingest_refuses_a_third_script_as_main(tmp_path):
    repo, mat, pin, log = _caller_case(tmp_path)
    sys.modules["__main__"].__file__ = str(repo / "tools" / "other.py")
    with pytest.raises(ophys_ingest.IngestRefused, match=r"\(caller\)"):
        ophys_ingest.read_response(mat, pin, "dev", tmp_path, repo, log)
    assert not log.exists()


def _call_as(sub, name):
    repo, mat, pin, log = _caller_case(sub)
    sys.modules["__main__"].__file__ = str(repo / "tools" / name)
    return ophys_ingest.read_response(mat, pin, "dev", sub, repo, log)


def test_d_r0_ingest_allow_list_passes_exactly_the_two_tools(tmp_path):
    for name in ("d_r0_partA.py", "d_r0_layout.py"):
        sub = tmp_path / name
        sub.mkdir()
        assert "RespMat" in _call_as(sub, name)
    sub = tmp_path / "other"
    sub.mkdir()
    with pytest.raises(ophys_ingest.IngestRefused, match=r"\(caller\)"):
        _call_as(sub, "d_r0_other.py")
    assert ophys_ingest.ALLOWED_CALLERS == ("tools/d_r0_partA.py", "tools/d_r0_layout.py")


def test_d_r0_read_field_refuses_neuron_axes_that_disagree(tmp_path):
    cases = {
        "pdg": {"pdg_n": 7},
        "quality": {"flags": {"quality": np.full(7, 4, np.uint8)}},
        "presence": {"flags": {"pres": np.ones((7, 7), np.uint8)}},
    }
    for name, kw in cases.items():
        sub = tmp_path / name
        with pytest.raises(ValueError, match="neurons"):
            _shape_case(sub, **kw)


def test_d_r0_ingest_has_no_caller_kwarg(tmp_path):
    repo, mat, pin, log = _caller_case(tmp_path)
    with pytest.raises(TypeError):
        ophys_ingest.read_response(
            mat, pin, "dev", tmp_path, repo, log, caller=repo / "tools" / "d_r0_partA.py"
        )
    assert not log.exists()
