"""Reds for the A-level runner R3 (A0/A1 pre-registration sections 6 and 10).

Stub examinees stand in for the brain, so these run without the grid interface."""

import ast
import json
import pathlib
import sys

import pytest

from snn_data_lake.instruments import arc_alevel_run as R
from snn_data_lake.instruments import arc_examinee as E

ECHO = (
    "import sys,json;j=json.loads(sys.stdin.readline());"
    "print(json.dumps({'results':{t['id']:[{'attempts':[x['input'],x['input']]}"
    " for x in t['test']] for t in j['tasks']},'interface':{'grid_answer_blob':'BLOB'}}))"
)


def _stub(blob=R.PINNED_BLOB):
    return [sys.executable, "-c", ECHO.replace("BLOB", blob)]


def _brain_stub(after="s", blob=R.PINNED_BLOB, write=False):
    code = ECHO.replace("BLOB", blob)
    assert code.endswith("}))")
    code = f"{code[:-3]},'state':{{'before':'s','after':{after!r}}}}}))"
    if write:  # a write into the home after the reply, as an atexit hook would
        code += ";import os;open(os.environ['NORD_HOME']+'/late','w').close()"
    return [sys.executable, "-c", code]


def _read(tmp_path, level="A0", arm="reservoir", source=None, seed=0, **kw):
    kw.setdefault("cmd", _stub())
    kw.setdefault("controls", False)
    return R.read_level(
        level,
        tmp_path / f"{level}.jsonl",
        arm,
        source or {"pool_seed": seed},
        seed,
        ledger=tmp_path / "ledger.jsonl",
        **kw,
    )


def test_k_and_p0_match_record():
    assert R.k_for(0.0311) == 10
    assert R.k_for(0.5) > 10  # the floor only binds when baselines are weak
    assert R.cp_upper(0, 10) == pytest.approx(1 - 0.05 ** (1 / 10), abs=1e-6)


def test_b_echo_counts_match_recount(tmp_path):
    s = _read(tmp_path)
    assert s["exact_pass2"] == 0 and s["recount_ok"] and s["baselines_pass2"]["echo"] == 0


def test_d_examinee_never_sees_outputs(tmp_path):
    seen = tmp_path / "seen.json"
    spy = (
        "import sys,json;line=sys.stdin.readline();open(SEEN,'w').write(line);"
        "j=json.loads(line);"
        "print(json.dumps({'results':{t['id']:[{'attempts':[]} for x in t['test']]"
        " for t in j['tasks']},"
        "'interface':{}}))"
    ).replace("SEEN", repr(str(seen)))
    _read(tmp_path, arm="percept", cmd=[sys.executable, "-c", spy])
    job = json.loads(seen.read_text())
    assert all("output" not in x for t in job["tasks"] for x in t["test"])
    assert all(t["id"].startswith("task-") for t in job["tasks"])
    assert "map" not in json.dumps(job["tasks"])


def test_d_examinee_imports_neither_generator_nor_scorer():
    tree = ast.parse(pathlib.Path(E.__file__).read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names += [node.module or ""] + [a.name for a in node.names]
    assert not any(
        ("arc_task_gen" in n or "arc_alevel_run" in n or "reasoning" in n) for n in names
    )


def test_e_record_carries_labels(tmp_path):
    _read(tmp_path)
    rows = [json.loads(x) for x in (tmp_path / "A0.jsonl").read_text().splitlines()]
    assert rows[0]["kind"] == "header" and rows[0]["arm"] == "reservoir" and rows[0]["dev"]
    assert set(rows[0]["shas"]) == set(R.HEADER_FILES)
    assert rows[-1]["kind"] == "summary" and rows[-1]["label"].startswith("DEV")
    assert rows[1]["attempts"] and "confidence" in rows[1]


def test_f_other_interface_is_void_when_counted(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "COUNTED_SEEDS", frozenset({9}))
    s = _read(
        tmp_path,
        source={"brain_home": str(tmp_path)},
        seed=9,
        dev=False,
        cmd=_brain_stub(blob="dead"),
    )
    assert s["verdict"] == "VOID" and "pinned" in s["cause"]
    rows = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert [r["kind"] for r in rows] == ["open", "close"] and rows[1]["verdict"] == "VOID"


def test_counted_read_needs_brain_home(tmp_path):
    with pytest.raises(R.RunRefused, match="brain_home"):
        _read(tmp_path, dev=False)


@pytest.mark.parametrize("seed", [0, 5])
def test_counted_read_refuses_unclaimed_or_exposed_seed(tmp_path, monkeypatch, seed):
    monkeypatch.setattr(R, "COUNTED_SEEDS", frozenset({0, 9}))  # even a mis-pinned 0 stays refused
    with pytest.raises(R.RunRefused, match="claimed"):
        _read(tmp_path, source={"brain_home": str(tmp_path)}, seed=seed, dev=False)


def test_dev_read_refuses_a_counted_seed(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "COUNTED_SEEDS", frozenset({9}))
    with pytest.raises(R.RunRefused, match="counted seed"):
        _read(tmp_path, seed=9)


def test_l_reads_ledger_counts(tmp_path):
    for _ in range(2):
        s = _read(tmp_path)
    assert s["reads_ledger_before"] == 1
    s = _read(tmp_path, level="A1")
    assert s["reads_ledger_before"] == 0  # per level, parsed rows (not a substring match)


def test_a1_dev_read_uses_dev_stream_and_k(tmp_path):
    s = _read(tmp_path, level="A1", arm="percept", seed=7)
    assert s["n"] == 20 and s["k"] == 10 and s["seed_pass"] is False
    assert s["verdict"] == "FAIL (controls not run)"
    assert s["ceilings"]["demo_colour_map"] == 20
    dev = R.a1_tasks(7, dev=True)[0]
    assert [t["test"] for t in dev] != [t["test"] for t in R.a1_tasks(7, dev=False)[0]]


def test_c_nondeterministic_stub_fails_a0_4(tmp_path):
    flip = (
        "import sys,json,random;j=json.loads(sys.stdin.readline());"
        "print(json.dumps({'results':{t['id']:[{'attempts':[x['input']],'confidence':random.random()}"
        " for x in t['test']] for t in j['tasks']},'interface':{}}))"
    )
    s = _read(tmp_path, cmd=[sys.executable, "-c", flip])
    assert s["determinism"] is False and "A0.4" in s["verdict"]
    s = _read(tmp_path)  # an otherwise-passing seed reads GATE_UNMET (sections 3.5, 4)
    assert s["verdict"] == "GATE_UNMET:L0" and s["score_verdict"].startswith("PASS")


def test_examinee_crash_is_void(tmp_path):
    s = _read(tmp_path, cmd=[sys.executable, "-c", "raise SystemExit(3)"])
    assert s["verdict"] == "VOID" and "exit 3" in s["cause"]


def _rows(*vs, causes=()):
    role = ["main"] * 4 + ["reserve"] * 4
    rows = [{"seed": i, "verdict": v, "role": role[i]} for i, v in enumerate(vs)]
    for r, c in zip(rows, causes, strict=False):
        if c:
            r["cause"] = c
    return rows


def test_g_fail_is_never_replaced_by_a_reserve():
    v = R.level_verdict(_rows("PASS", "PASS", "FAIL", "FAIL", "PASS"))
    assert v == {"level": "FAIL", "passes": 2, "of": 4, "seeds": [0, 1, 2, 3]}


def test_i_second_void_is_inconclusive():
    assert R.level_verdict(_rows("VOID", "PASS", "PASS", "PASS", "PASS"))["level"] == "PASS"
    assert R.level_verdict(_rows("VOID", "VOID", "PASS", "PASS", "PASS"))["level"] == "INCONCLUSIVE"
    other = _rows(
        "VOID", "PASS", "PASS", "PASS", "VOID", causes=("Timeout: x", "", "", "", "Crash: y")
    )
    assert R.level_verdict(other)["level"] == "INCONCLUSIVE"


def test_repeat_cause_on_reserve_is_a_finding_not_a_second_void():
    rows = _rows(
        "VOID", "PASS", "PASS", "PASS", "VOID", causes=("Crash: a",) + ("",) * 3 + ("Crash: b",)
    )
    v = R.level_verdict(rows)
    assert v["level"] == "PASS" and v["passes"] == 3 and "finding" in v


def test_level_rule_shape():
    assert R.level_verdict(_rows("VOID", "PASS", "PASS", "PASS"))["level"] == "PENDING"
    with pytest.raises(R.RunRefused, match="exactly 4"):
        R.level_verdict(_rows("PASS", "PASS", "PASS"))
    rep = R.level_report({"reservoir": {"level": "FAIL"}, "percept": {"level": "FAIL"}})
    assert rep["reservoir"]["level"].startswith("FAIL (uninformative")
    S = [1, 2, 3, 4]
    rep = R.level_report({"reservoir": {"level": "PASS", "seeds": S}, "percept": {"level": "FAIL"}})
    assert rep["reservoir"]["level"] == "PASS"
    assert str(rep["reservoir"]["engine_credit"]).startswith("PENDING")  # no frame read
    arms = {"reservoir": {"level": "PASS", "seeds": S}, "frame": {"level": "PASS", "seeds": S}}
    assert str(R.level_report(arms)["reservoir"]["engine_credit"]).startswith("PENDING")
    arms["frame"] = {"level": "INCONCLUSIVE"}
    assert str(R.level_report(arms)["reservoir"]["engine_credit"]).startswith("PENDING")
    arms["frame"] = {"level": "FAIL", "seeds": [1, 2, 3, 9]}  # reserve swapped on one arm only
    assert str(R.level_report(arms)["reservoir"]["engine_credit"]).startswith("PENDING")
    arms["frame"] = {"level": "FAIL", "seeds": S}
    assert R.level_report(arms)["reservoir"]["engine_credit"] is True


def test_j_runner_refuses_tasks_from_another_stream(tmp_path):
    from snn_data_lake.instruments import arc_task_gen as G

    teach = G.generate("A1", "teach", 7, 20, _allow_teach=True)[0]
    with pytest.raises(R.RunRefused, match="N-1"):
        _read(tmp_path, level="A1", seed=7, tasks=teach)
    with pytest.raises(R.RunRefused, match="N-1"):  # a development read never takes scored tasks
        _read(tmp_path, level="A1", seed=7, tasks=R.a1_tasks(7, dev=False)[0])


@pytest.mark.parametrize(
    "reply",
    [
        "",
        "[]",
        "{'results': 'x'}",
        "{'results': {}, 'interface': []}",
        "{'results': {'a0-0': ['x']}}",
    ],
)
def test_malformed_examinee_reply_is_void_and_closes_ledger(tmp_path, reply):
    body = f"print(json.dumps({reply}))" if reply else "pass"
    code = "import sys,json;sys.stdin.readline();" + body
    s = _read(tmp_path, cmd=[sys.executable, "-c", code])
    assert s["verdict"] == "VOID"
    rows = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert [r["kind"] for r in rows] == ["open", "close"]


def test_bad_attempts_are_void_not_an_escape(tmp_path):
    bad = (
        "import sys,json;j=json.loads(sys.stdin.readline());"
        "print(json.dumps({'results':{t['id']:[{'attempts':[5]}] for t in j['tasks']},"
        "'interface':{}}))"
    )
    assert _read(tmp_path, cmd=[sys.executable, "-c", bad])["verdict"] == "VOID"


def test_refused_task_is_void(tmp_path):
    ref = (
        "import sys,json;j=json.loads(sys.stdin.readline());"
        "print(json.dumps({'results':{t['id']:[{'refused':'r'}] for t in j['tasks']},"
        "'interface':{}}))"
    )
    s = _read(tmp_path, cmd=[sys.executable, "-c", ref])
    assert s["verdict"] == "VOID" and "refused" in s["cause"]


def test_d_examinee_refuses_when_scorer_side_is_loaded():
    # this test process has imported arc_alevel_run and arc_task_gen: the examinee must refuse here
    with pytest.raises(SystemExit, match="sealed"):
        E.answer({"arm": "percept", "source": {"pool_seed": 1}, "tasks": []})


def test_a_corrupted_fixture_map_fails_the_planted_percept():
    pytest.importorskip("snn_data_lake.readout.grid_answer")
    tasks = R.load_fixtures()
    assert R.planted_percept(tasks)["pass"]
    bad = [dict(t, map=[[a, (b + 1) % 10] for a, b in t["map"]]) for t in tasks]
    assert not R.planted_percept(bad)["pass"]


def test_scorer_refuses_wrong_count():
    t = R.load_fixtures()[0]
    assert R.score_one(t, [])["refused"]


def test_demo_swap_is_a_derangement_keeping_the_test_id():
    tasks = R.load_fixtures()
    hyb = R.swap_tasks(tasks, 3)
    assert [h["id"] for h in hyb] == [t["id"] for t in tasks]
    assert all(
        h["test"] == t["test"] and h["train"] != t["train"] for h, t in zip(hyb, tasks, strict=True)
    )


def test_leak_red_on_an_examinee_that_knows_the_test_outputs(tmp_path):
    from snn_data_lake.instruments import arc_task_gen as G

    # a leaky examinee: answers by task identity from an outside table of test outputs
    truth = {G.examinee_view(t)["id"]: t["test"][0]["output"] for t in R.load_fixtures()}
    cheat = (
        "import sys,json;j=json.loads(sys.stdin.readline());T=TRUTH;"
        "print(json.dumps({'results':{t['id']:[{'attempts':[T[t['id']]]}]"
        " for t in j['tasks']},'interface':{}}))"
    ).replace("TRUTH", repr(truth))
    s = _read(tmp_path, cmd=[sys.executable, "-c", cheat])
    assert s["exact_pass2"] == 8  # the plain read alone cannot see this leak
    assert s["verdict"] == "VOID" and "leak red" in s["cause"]


def test_echo_has_no_leak_and_refusals_on_the_swap_are_non_matches(tmp_path):
    assert _read(tmp_path)["leak_guard"]["leaks"] == 0
    tasks = R.load_fixtures()
    ref = (
        "import sys,json;j=json.loads(sys.stdin.readline());"
        "print(json.dumps({'results':{t['id']:[{'refused':'r'}] for t in j['tasks']},"
        "'interface':{}}))"
    )
    g = R.demo_swap_guard(tasks, "percept", {"pool_seed": 1}, 1, cmd=[sys.executable, "-c", ref])
    assert g["refused"] == len(tasks) and g["leaks"] == 0


def test_brain_home_dev_form_needs_no_claimed_seed(tmp_path):
    s = _read(tmp_path, source={"brain_home": str(tmp_path)}, seed=5, cmd=_brain_stub())
    assert s["label"].startswith("DEV")


def test_leak_red_halts_the_level_and_is_on_the_ledger_row(tmp_path):
    rows = _rows("VOID", "PASS", "PASS", "PASS", "PASS", causes=("leak red: x",))
    assert R.level_verdict(rows)["level"] == "HALT"
    _read(tmp_path)
    close = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()][-1]
    assert close["leak_guard"]["leaks"] == 0 and close["leak_guard"]["uninformative"] is False


def test_partial_map_with_identity_excuses_an_honest_swapped_answer(tmp_path):
    honest = (
        "import sys,json;j=json.loads(sys.stdin.readline());R=[]\n"
        "def ans(t):\n"
        " m={}\n"
        " for d in t['train']:\n"
        "  for ri,ro in zip(d['input'],d['output']):\n"
        "   for a,b in zip(ri,ro): m.setdefault(a,b)\n"
        " return [[[m.get(c,c) for c in r] for r in x['input']] for x in t['test']]\n"
        "print(json.dumps({'results':{t['id']:[{'attempts':[g]} for g in ans(t)]"
        " for t in j['tasks']},'interface':{}}))"
    )
    s = _read(tmp_path, cmd=[sys.executable, "-c", honest])
    assert s["leak_guard"]["leaks"] == 0 and s["verdict"] != "VOID"


@pytest.mark.parametrize("arm", ["frame", "phi"])
def test_plumbing_runs_on_each_arms_own_features(arm):
    pytest.importorskip("snn_data_lake.readout.grid_answer")
    tasks = R.load_fixtures()[:2]
    pool = None
    if arm == "phi":
        from snn_data_lake.engine.brain import make_reservoir

        pool = make_reservoir(1)
    r = R.reservoir_plumbing(tasks, pool, arm=arm, max_passes=200)
    assert r["verdict"] in ("OK", "FAIL-capacity", "VOID") and r["of"] == 2


def test_clean_read_refuses_a_home_holding_grid_readers(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "COUNTED_SEEDS", frozenset({9}))
    (tmp_path / "grid_readers.json").write_text("{}")  # a sidecar not yet imported into the lake
    with pytest.raises(R.RunRefused, match="grid readers"):
        _read(tmp_path, source={"brain_home": str(tmp_path)}, seed=9, dev=False)
    (tmp_path / "grid_readers.json").unlink()
    monkeypatch.setattr(R, "_home_holds_grid_set", lambda home: "lake record grid_readers.json")
    with pytest.raises(R.RunRefused, match="lake record"):
        _read(tmp_path, source={"brain_home": str(tmp_path)}, seed=9, dev=False)
    monkeypatch.undo()
    assert R._home_holds_grid_set(tmp_path) is None  # no lake file: nothing held, nothing created
    assert not (tmp_path / "brain_lake.bin").exists()


def test_beside_reports_echo_and_chance(tmp_path):
    s = _read(tmp_path)
    b = s["beside"]
    assert b["cells_right_attempt1"] == b["cells_right_echo"]  # the stub answers the input
    assert b["size_right_attempt1"] == 8 and b["cells_total"] > 0
    assert 0 <= b["random_palette"]["expected"] < 1 and b["random_palette"]["observed"] == 0
    assert "solved" in b["arc_solver_ceiling"] or "error" in b["arc_solver_ceiling"]


def test_random_chance_is_exact_on_a_tiny_task():
    t = {
        "train": [{"input": [[0]], "output": [[1]]}, {"input": [[2]], "output": [[3]]}],
        "test": [{"input": [[4]], "output": [[1]]}],
    }
    assert R.random_chance([t]) == pytest.approx(1 - 0.5**2)


def test_random_chance_is_zero_when_shapes_differ():
    t = {
        "train": [{"input": [[0, 1]], "output": [[1, 0]]}],
        "test": [{"input": [[0, 1, 0], [1, 0, 1]], "output": [[1, 0], [0, 1], [1, 0]]}],
    }
    assert R.random_chance([t]) == 0.0


def test_h_a_read_that_moves_the_brain_or_hides_its_state_is_void(tmp_path):
    src = {"brain_home": str(tmp_path)}
    s = _read(tmp_path, source=src, seed=5, cmd=_brain_stub(after="moved"))
    assert s["verdict"] == "VOID" and "brain's reservoir" in s["cause"]
    s = _read(tmp_path, source=src, seed=5, cmd=_brain_stub(write=True))
    assert s["verdict"] == "VOID" and "brain's home" in s["cause"]
    s = _read(tmp_path, source=src, seed=5)  # a brain read that reports no state
    assert s["verdict"] == "VOID" and "no brain state" in s["cause"]


class _Res:
    count = 0

    def fingerprint(self):
        return 7


class _StateBrain:
    """Counts its grid percepts, as the real one does; `moves` ticks the reservoir too."""

    _reservoir_ticks, _reservoir_fp, _grid_percepts, _grid_held = 0, None, 0, None

    def __init__(self, moves):
        self.reservoir, self.moves = _Res(), moves

    def answer_grid_task(self, demos, tests, arm, carry):
        self._grid_percepts += 1
        self._reservoir_ticks += self.moves
        return [{"attempts": []} for _ in tests]


@pytest.mark.parametrize("moves", [0, 1])
def test_h_examinee_reports_state_before_and_after_the_answers(tmp_path, monkeypatch, moves):
    pytest.importorskip("snn_data_lake.readout.grid_answer")
    from snn_data_lake.engine import brain as B

    monkeypatch.setattr(E, "SEALED", ())  # this process holds the scorer
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    monkeypatch.setenv("SNDL_LIVE_HOME_GUARD", "1")
    monkeypatch.setattr(B, "make_brain", lambda **kw: _StateBrain(moves))
    src = {"brain_home": str(tmp_path), "brain_seed": 5}
    tasks = [R.strip(t) for t in R.load_fixtures()[:1]]
    state = E.answer({"arm": "frame", "source": src, "tasks": tasks})["state"]
    assert (state["before"] == state["after"]) is (moves == 0)


BUILD = {"src": "a", "tests": "b", "dirty": False, "env": "e"}


def _gate(**kw):
    ok = {"pass": True}
    row = {"label": R.GATE_LABEL, "seed": 5, "build": dict(BUILD), "L0": ok, "L1": ok}
    return [row | kw]


def test_gate_counts_only_for_its_own_seed_and_clean_build(monkeypatch):
    monkeypatch.setattr(R, "_build_id", lambda: dict(BUILD))
    assert R.gate_unmet("A1", _gate(), 5)[0] == []
    assert R.gate_unmet("A1", None, 5)[0] == ["L0", "L1"]
    assert R.gate_unmet("A1", _gate(), 6)[0] == ["L0", "L1"]
    assert R.gate_unmet("A1", _gate(build=BUILD | {"src": "x"}), 5)[0] == ["L0", "L1"]
    assert R.gate_unmet("A1", _gate(L1={"pass": False}), 5)[0] == ["L1"]
    assert R.gate_unmet("A0", _gate(L1={"pass": False}), 5)[0] == []  # A0 needs L0 only
    fail_then_pass = _gate(L0={"pass": False}) + _gate()  # a repeat never replaces a FAIL
    assert R.gate_unmet("A0", fail_then_pass, 5)[0] == ["L0"]
    assert R.gate_unmet("A0", _gate(label="other"), 5)[0] == ["L0"]
    dirty = BUILD | {"dirty": True}
    monkeypatch.setattr(R, "_build_id", lambda: dict(dirty))
    assert R.gate_unmet("A0", _gate(build=dirty), 5)[0] == ["L0"]


def test_a_met_gate_lets_the_score_stand(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "_build_id", lambda: dict(BUILD))
    s = _read(tmp_path, gate=_gate(seed=0))
    assert s["gate"] == "MET" and s["verdict"] == s["score_verdict"]


@pytest.mark.parametrize(
    "body,ok",
    [
        ("def test_a(): pass", True),
        ("def test_a(): assert 0", False),
        ("import pytest\ndef test_a(): pytest.skip('x')", False),
        ("", False),
    ],
)
def test_gate_l0_needs_every_test_run_and_green(tmp_path, body, ok):
    f = tmp_path / "test_x.py"
    f.write_text(body)
    cmd = [sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "--noconftest"]
    r = R.gate_l0([*cmd, "-p", "no:cacheprovider", str(f)])
    assert r["pass"] is ok


def test_gate_l0_names_real_files():
    assert all((R._root() / f).is_file() for f in R.L0_TESTS)


class _FakeBrain:
    """The canonical learner behind the Brain's two doors; `deaf` drops every correction."""

    def __init__(self, seed, deaf=False):
        from snn_data_lake.readout import taught_problems as tp

        self.unit, self.deaf, self.brain = tp.canonical_incumbent(seed), deaf, self

    def correct(self, text, label):
        if not self.deaf:
            self.unit.learn_turn(text, None, feedback=label)

    def route(self, text):
        return self.unit.route_text(text)


def test_gate_l1_passes_a_learner_and_fails_a_deaf_one(monkeypatch):
    from snn_data_lake.instruments import taught_campaign as TC

    assert R.gate_l1(8900, make=_FakeBrain)["pass"]
    monkeypatch.setattr(TC, "EPOCHS", 12)
    assert not R.gate_l1(8900, make=lambda s: _FakeBrain(s, deaf=True))["pass"]


def test_gate_check_records_a_crash_as_not_met(tmp_path, monkeypatch):
    def boom(*a):
        raise ValueError("x")

    monkeypatch.setattr(R, "GATE_DRIVERS", {})  # a moved driver refuses a gate run, not this test
    monkeypatch.setattr(R, "gate_l0", lambda: {"pass": True})
    monkeypatch.setattr(R, "gate_l1", boom)
    row = R.gate_check(5, tmp_path / "g.jsonl")
    assert row["L0"]["pass"] and row["L1"] == {"pass": False, "error": "ValueError: x"}
    assert json.loads((tmp_path / "g.jsonl").read_text()) == row


def test_gate_refuses_a_driver_off_its_pin(tmp_path, monkeypatch):
    pins = R.GATE_DRIVERS | {"tests/test_g0_correction.py": "0" * 40}
    monkeypatch.setattr(R, "GATE_DRIVERS", pins)
    with pytest.raises(R.RunRefused, match="pinned blob"):
        R.gate_check(5, tmp_path / "g.jsonl")
    assert set(R.L0_TESTS) <= set(pins)


def test_plumbing_teach_fit_is_read_by_argmax_not_by_the_margin(monkeypatch):
    from snn_data_lake.readout import grid_answer as GA

    monkeypatch.setattr(GA, "MARGIN", 1e9)  # no reader ever "solves"; the argmax fit still counts
    r = R.reservoir_plumbing(R.load_fixtures()[:2], None, arm="frame", max_passes=200)
    assert (r["ridge_fit"], r["teach_fit"], r["verdict"]) == (2, 2, "OK")
