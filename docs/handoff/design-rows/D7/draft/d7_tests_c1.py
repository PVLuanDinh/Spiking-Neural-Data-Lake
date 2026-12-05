

# ---- D7 commit 1 (D-365): P-LL's utility moves onto the ONE LeakySurvival primitive (PREREG A1-A7) ----
# Byte-identity pins below were captured on BASE 2f5a9c22 (before the port) by a throwaway script over the
# same calls; the refactor must reproduce them exactly. Each pin carries its own red: a planted change of the
# arithmetic (task_decay 0.15 -> 0.16) must move it, so a pin that cannot fail is caught here.
import hashlib  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402

PLL_PIN = {"magnitude": "PIN_MAG", "random": "PIN_RAND"}
PLL_DECAY016_PIN = "PIN_D016"
PLL_STATE_JSON_SEED0 = "PIN_JSON0"
WHOLE_PIN = {0: "PIN_W0", 1: "PIN_W1"}


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def _pll_record(seed, mode, decay=0.15):
    tasks = _make_tasks(seed=seed)
    c = LifelongConsolidator(dim=D, budget=6, seed=seed, prune_mode=mode, task_decay=decay)
    accs = []
    for i, t in enumerate(tasks):
        c.learn_task(i, t["train"])
        accs.append([c.accuracy(x["test"]) for x in tasks[: i + 1]])
    rank = sorted(range(c.n_units), key=lambda i: (c.utility[i], i))
    return {"state": c.state_dict(), "accs": accs, "rank": rank}


@pytest.mark.parametrize("mode", ["magnitude", "random"])
def test_pll_ranking_and_record_byte_identical_after_port(mode):
    """PREREG test 9: P-LL's ranking, accuracies and state record over 5 seeds equal the base capture."""
    assert _sha([_pll_record(s, mode) for s in range(5)]) == PLL_PIN[mode]


def test_pll_pin_red_a_planted_decay_change_moves_it():
    """The pin's own red: the same run with task_decay 0.16 must NOT reproduce the 0.15 pin."""
    got = _sha([_pll_record(s, "magnitude", 0.16) for s in range(5)])
    assert got == PLL_DECAY016_PIN and got != PLL_PIN["magnitude"]


def test_pll_lake_record_bytes_identical_and_pre_d7_record_restores():
    """A3.C3: the record P-LL writes (state_dict -> JSON) is byte-identical to the base build's, so the
    base (pre-D7) bytes ARE this record; restoring them gives the same record and the same ranking."""
    rec = _pll_record(0, "magnitude")
    raw = json.dumps(rec["state"])
    assert hashlib.sha256(raw.encode()).hexdigest() == PLL_STATE_JSON_SEED0
    c = LifelongConsolidator(dim=D, budget=6, seed=0)
    assert c.load_state_dict(json.loads(raw))
    assert json.dumps(c.state_dict()) == raw
    assert sorted(range(c.n_units), key=lambda i: (c.utility[i], i)) == rec["rank"]
    bad = json.loads(raw)
    bad["utility"][0] = float("nan")
    assert not LifelongConsolidator(dim=D, budget=6, seed=0).load_state_dict(bad), "finiteness refusal kept"


def _whole_digest(seed):
    from snn_data_lake.faculties.wholistic_loop import WholisticLoop

    # exactly the two runs Brain birth takes (engine/brain.py:547-556), here OUTSIDE its swallowing try
    w = WholisticLoop(hard=True, seed=seed).run()
    s = WholisticLoop(hard=True, metacog=False, consolidation=False, criticality=True, seed=seed).run()
    return hashlib.sha256((repr(sorted(w.items())) + "|" + repr(sorted(s.items()))).encode()).hexdigest()


@pytest.mark.parametrize("seed", [0, 1])
def test_wholistic_loop_byte_identical_after_utility_port(seed):
    """PREREG test 18 (A3.B1, A5): both whole result dicts Brain birth stores are unchanged by the port."""
    assert _whole_digest(seed) == WHOLE_PIN[seed]


def test_utility_in_place_write_raises():
    """PREREG test 19 (A5.B1a): `utility` is an immutable view; in-place and rebinding writes raise."""
    tasks = _make_tasks(seed=0)
    c = LifelongConsolidator(dim=D, budget=6, seed=0)
    c.learn_task(0, tasks[0]["train"])
    before = c.state_dict()
    with pytest.raises(AttributeError):
        c.utility.append(1.0)
    with pytest.raises(TypeError):
        c.utility[0] += 1.0
    with pytest.raises(AttributeError):
        c.utility = []
    assert c.state_dict() == before, "a refused write must change nothing"


def test_leaky_survival_operations():
    """The primitive's four operations, each the arithmetic P-LL ran inline (append 1.0, += 1.0, * decay,
    reindex by keep), and the finiteness refusal on load."""
    from snn_data_lake.sleep.lifelong_consolidation import LeakySurvival

    s = LeakySurvival()
    s.add_unit(1.0)
    s.add_unit(1.0)
    s.credit(1, 1.0)
    s.decay(0.15)
    assert s.values() == (1.0 * 0.15, 2.0 * 0.15)
    s.reindex([1])
    assert s.values() == (2.0 * 0.15,) and len(s) == 1
    with pytest.raises(ValueError):
        LeakySurvival([1.0, float("inf")])


_SURVIVOR = re.compile(
    r"\.utility\s*=[^=]|\.utility\[[^\]]*\]\s*[-+*/]?=[^=]|\.utility\.(append|extend|insert|pop|remove|clear)\b"
)
_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "snn_data_lake")


def _survivor_hits():
    hits = []
    for root, _dirs, files in os.walk(_SRC):
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(root, name)
                with open(path, encoding="utf-8") as fh:
                    for no, line in enumerate(fh, 1):
                        if _SURVIVOR.search(line):
                            hits.append(f"{os.path.relpath(path, _SRC)}:{no}")
    return hits


def test_survivor_pattern_fires_on_known_positives():
    """A5.B1b: the detector's known positives (the base's writer shapes) and its known negatives."""
    for line in (
        "self.con.utility = [u * TASK_DECAY for u in self.con.utility]",
        "self.utility.append(1.0)",
        "self.utility[uid] += 1.0",
        "self.utility = [self.utility[i] for i in keep]",
    ):
        assert _SURVIVOR.search(line), line
    for line in ("self._utility = utility", "self._utility.decay(0.15)", "x == c.utility", "def utility(self):"):
        assert not _SURVIVOR.search(line), line


def test_no_utility_writer_survives_outside_the_primitive():
    """A5.B1b / A6 (P2 count the survivors): no write to `.utility` anywhere under src after the port."""
    assert _survivor_hits() == []


_TORCH_PROBE = (
    "import sys\n{plant}\n"
    "import snn_data_lake.sleep.lifelong_consolidation\n"
    "import snn_data_lake.faculties.wholistic_loop\n"
    "print('torch' in sys.modules)\n"
)


def _torch_loaded(plant):
    env = dict(os.environ, PYTHONPATH=os.path.dirname(_SRC))
    out = subprocess.run(
        [sys.executable, "-c", _TORCH_PROBE.format(plant=plant)],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )
    return out.stdout.strip().splitlines()[-1] == "True"


def test_lifelong_and_wholistic_import_without_torch():
    """PREREG test 20 (A7): the stdlib P-LL / WholisticLoop path never imports torch; a planted
    `import torch` proves the probe sees it."""
    assert _torch_loaded("pass") is False
    assert _torch_loaded("import torch") is True
