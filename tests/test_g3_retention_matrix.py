"""Dec 21 research item 2 (g3-tost-retention-matrix-DESIGN-1221.md D5-D7, r1 folds F5, F8-F13):
the report-only retention matrix on scripted learners. Fixtures only: no canonical learner is
taught, no seed is read; 9990 is a red seed (gc.RED_SEEDS) naming scripted items, and beta is a
planted ledger value, never G3's."""

import json
from types import SimpleNamespace

import pytest

from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9990
FIRST, SECOND = gc.SEQUENCE


class _Learner:
    """Scripted: routes each text to answers[text]; its whole state is `answers`."""

    n_in, tau, responses = 4, 1.0, ("x", "y")
    _g9_context = None  # merge prep (r1 F13): the arm-port branch reads the port without a getattr

    def __init__(self, answers=None):
        self.answers = dict(answers or {})

    def route_text(self, text):
        return self.answers.get(text, "y")

    def encode(self, x):
        return tuple(range(len(x)))

    def _snapshot(self):
        return {"answers": dict(sorted(self.answers.items()))}


class _Problem:
    def __init__(self, pid, n=4):
        self.id, self.items = pid, [(f"{pid} item{i}", "x") for i in range(n)]

    def teach_epochs(self, seed, epochs):
        for _ in range(int(epochs)):
            yield [[SimpleNamespace(text=t, label=lab)] for t, lab in self.items]

    def n_teach_codes(self, seed=0):
        return len(self.items)


P = {pid: _Problem(pid) for pid in ("A", "B", "C", FIRST, SECOND)}


def _set(learner, counts):
    """Per problem, its first k items read right, the rest wrong."""
    for pid, k in counts.items():
        for i, (text, _) in enumerate(P[pid].items):
            learner.answers[text] = "x" if i < k else "y"


class _Arm:
    """A scripted arm with ArmLearner's held read and a trial fork; `lessons` is one counts dict per
    taught epoch, applied to the learner it currently points at (the trial when one is open)."""

    hold_outputs = False
    held_arms = ()  # merge prep (r1 F13): the arm-port branch's arms carry their held arms
    held_by = (
        None  # merge (2026-12-21): the arm port's r2 marks held arms; a scripted arm is never held
    )
    held_read = gc.ArmLearner.held_read

    def __init__(self, pid, learner, lessons=(), kind="SEPARABLE", grow_to=0):
        self.problem, self.seed = P[pid], SEED
        self.texts = tuple(t for t, _ in P[pid].items)
        self.labels = tuple(lab for _, lab in P[pid].items)
        self.learner, self.fork = learner, SimpleNamespace(committed=learner)
        self.lessons, self.kind, self.grow_to = list(lessons), kind, grow_to
        self.segment, self.readings, self.attempts, self.trial = (), [], [], None

    def diagnose(self, **kw):
        kind = "CAPACITY" if len(self.segment) < self.grow_to else self.kind
        self.readings.append({"kind": kind, "size": len(self.segment)})
        return kind

    def admit(self, units, labels, ticket):
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def _validation_solved(self):
        return all(self.held_read())

    def attempt(self, epochs):
        reads = []
        for _ in range(epochs):
            if self.lessons:
                _set(self.learner, self.lessons.pop(0))
            reads.append(self._validation_solved())
        self.attempts.append({"reads": reads, "solved": reads[-1]})
        return reads[-1]

    def held_digest(self):
        return gc.TrialFork.digest(self.learner)

    def commit_report(self):
        return {"right": sum(self.held_read())}

    def future_solved(self):
        return True

    def trial_probe(self):
        return _Learner(self.fork.committed.answers)

    def trial_open(self):
        if self.trial is None:
            self.trial = self.trial_probe()
        self.learner = self.trial

    def trial_fault(self):
        return None

    def trial_commit(self):
        self.fork.committed.answers = dict(self.trial.answers)
        self.trial_discard()

    def trial_discard(self):
        self.trial, self.learner = None, self.fork.committed


def _admission():
    return make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )


def _ledger(path, beta=None):
    return Ledger(path, BudgetValues(first=tp.FIRST_BUDGET, beta=beta))


def _rows(ledger):
    return [{k: v for k, v in r.items() if k not in ("t", "ts", "time")} for r in ledger.events()]


# ---- the matrix itself ----


def test_the_reductions_on_a_known_three_problem_matrix():
    """R = [[.75,.5,.5],[1,1,.75],[1,.5,1]], b = [0,.25,.5], probes inside B's and C's runs."""
    learner = _Learner()
    _set(learner, {"A": 0, "B": 1, "C": 2})
    m = gc.RetentionMatrix([P["A"], P["B"], P["C"]], SEED)
    m.read(learner)
    plan = {
        "A": [{"A": 3, "B": 2, "C": 2}],
        "B": [{"A": 4, "B": 4, "C": 3}] * 2,
        "C": [{"A": 4, "B": 1, "C": 4}, {"A": 4, "B": 2, "C": 4}],
    }
    for pid, lessons in plan.items():
        arm = _Arm(pid, learner, lessons)
        with m.watching(arm):
            arm.attempt(len(lessons))
        assert "_validation_solved" not in vars(arm)  # the wrap is gone after the run
        m.read(learner, pid)
    r = m.report()
    assert r["counts_toward_claim"] is False
    assert r["columns"] == r["tasks"] == ["A", "B", "C"]
    assert r["b"] == [0.0, 0.25, 0.5]
    assert r["R"] == [[0.75, 0.5, 0.5], [1.0, 1.0, 0.75], [1.0, 0.5, 1.0]]
    assert r["ACC"] == pytest.approx(2.5 / 3)
    assert r["BWT"] == pytest.approx(-0.125)
    assert r["FWT"] == pytest.approx(0.25)
    assert r["min_after"] == {"A": 1.0, "B": 0.25}
    assert r["min_acc"] == pytest.approx(0.625)
    assert r["trial_min_after"] == {} and r["trial_min_acc"] is None  # no trial was open
    kinds = [e["kind"] for e in r["events"]]
    assert kinds == ["start", "probe", "row", "probe", "probe", "row"] + ["probe"] * 2 + ["row"]
    # r1 (B F11): a probe keeps per-column right-counts; the start and after-run rows keep items
    assert r["events"][1]["right"] == {"A": 3, "B": 2, "C": 2}
    for e in r["events"]:
        if e["kind"] == "probe":
            assert "items" not in e and all(type(v) is int for v in e["right"].values())
        else:
            assert "right" not in e and all(type(v) is list for v in e["items"].values())
    json.dumps(r)  # a plain record


def test_one_row_gives_no_bwt_fwt_or_min_acc():
    learner = _Learner()
    m = gc.RetentionMatrix([P["A"], P["B"]], SEED)
    m.read(learner)
    _set(learner, {"A": 4})
    m.read(learner, "A")
    r = m.report()
    assert r["ACC"] == 1.0 and r["BWT"] is r["FWT"] is r["min_acc"] is None


def test_the_matrix_refuses_a_second_learner_a_repeated_row_and_a_foreign_arm():
    learner = _Learner()
    m = gc.RetentionMatrix([P["A"]], SEED)
    m.read(learner)
    with pytest.raises(ValueError):
        m.read(_Learner(), "A")
    m.read(learner, "A")
    with pytest.raises(ValueError):
        m.read(learner, "A")
    with pytest.raises(ValueError):
        m.watching(_Arm("B", learner))


def test_a_read_that_moves_the_learner_raises():
    class _Moving(_Learner):
        def route_text(self, text):
            self.answers["moved"] = "x"
            return super().route_text(text)

    with pytest.raises(RuntimeError, match="changed the learner"):
        gc.RetentionMatrix([P["A"]], SEED).read(_Moving())


def test_the_columns_are_the_arms_own_taught_items():
    learner = _Learner()
    arm = gc.ArmLearner(learner, tp.PROBLEMS[FIRST], SEED)
    assert gc.taught_items(tp.PROBLEMS[FIRST], SEED, tp.Reader(None)) == (arm.texts, arm.labels)


# ---- run_held_arm ----

HELD_KEYS = {
    "solved",
    "future_solved",
    "size",
    "state",
    "admitted",
    "blocked_by_retention",
    "source_exhausted",
    "held_lost",
    "held_no_snapshot",
    "own_lines_switch",
    "masked_lines",
    "own_word_lines_masked",
    "held_word_lines_in_window",
}


def _held_run(tmp_path, matrix=..., name="l.bin"):
    learner = _Learner()
    _set(learner, {"A": 0, "B": 1})
    if matrix not in (None, ...):
        matrix.read(learner)
    _set(learner, {"A": 4, "B": 2})  # A solved (off the loop)
    held = _Arm("A", learner)
    if matrix not in (None, ...):
        matrix.read(learner, "A")
    arm = _Arm("B", learner, [{"A": 3, "B": 4}, {"A": 4, "B": 4}])
    ledger = _ledger(tmp_path / name)
    kw = {} if matrix is ... else {"matrix": matrix}
    out = gc.run_held_arm("C1", arm, ledger, [held], admission=_admission(), epochs=2, **kw)
    return out, ledger, learner


def test_run_held_arm_keys_are_pinned_off(tmp_path):
    out, _, _ = _held_run(tmp_path)
    assert set(out) == HELD_KEYS and out["solved"]


def test_run_held_arm_with_a_matrix_adds_one_key_and_changes_nothing_else(tmp_path, monkeypatch):
    off, off_ledger, off_learner = _held_run(tmp_path, name="off.bin")
    none, _, _ = _held_run(tmp_path, matrix=None, name="none.bin")
    assert json.dumps(none, sort_keys=True) == json.dumps(off, sort_keys=True)
    reads = []
    monkeypatch.setattr(tp, "read_split", lambda *a, **k: reads.append(a))
    m = gc.RetentionMatrix([P["A"], P["B"]], SEED)
    on, on_ledger, on_learner = _held_run(tmp_path, matrix=m, name="on.bin")
    assert set(on) == HELD_KEYS | {"retention_matrix"}
    assert json.dumps({k: v for k, v in on.items() if k != "retention_matrix"}, sort_keys=True) == (
        json.dumps(off, sort_keys=True)
    )
    assert _rows(on_ledger) == _rows(off_ledger) and on_learner.answers == off_learner.answers
    assert not reads  # the matrix never reads a validation or future split
    r = on["retention_matrix"]
    assert r["R"] == [[1.0, 0.5], [1.0, 1.0]] and r["b"] == [0.0, 0.25]
    assert r["BWT"] == 0.0 and r["FWT"] == 0.25 and r["ACC"] == 1.0
    # r1 (A F10): min-ACC over committed reads only; the discarded/trial probes' minimum beside it
    assert r["min_after"] == {"A": 1.0} and r["min_acc"] == 1.0
    assert r["trial_min_after"] == {"A": 0.75} and r["trial_min_acc"] == 0.75
    probes = [e for e in r["events"] if e["kind"] == "probe"]
    assert [e["trial"] for e in probes] == [True, True]  # the arm read its trial copy


# ---- sequence_outcome ----


def _sequence(tmp_path, monkeypatch, beta, matrix=..., name="s.bin"):
    path, ids = tmp_path / name, iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,), 1.0, 12, -1 if i == n - 1 else 1, (0.0,)) for i in range(n)
        ]

    monkeypatch.setitem(gc._LOOP_SOURCES, "TARGETED", lambda arm: source)
    monkeypatch.setattr(gc, "fresh_baseline", lambda p: 9)
    # merge (2026-12-21): the arm port's carried route opens only by A+B's dated line; fixture opens it
    monkeypatch.setattr(gc, "CARRIED_CHECK_OPENED", "fixture: scripted learner, planted beta")
    learner = _Learner()
    _set(learner, {FIRST: 0, SECOND: 1})

    def make_arm(pid, first):
        if first is None:
            return _Arm(pid, learner, [{FIRST: 4, SECOND: 2}], kind="SEPARABLE", grow_to=9)
        return _Arm(pid, learner, [{FIRST: 3, SECOND: 4}, {FIRST: 4, SECOND: 4}])

    kw = {} if matrix is ... else {"matrix": matrix}
    out = gc.sequence_outcome(
        make_arm, lambda: _ledger(path, beta), path, admission=_admission(), epochs=1, **kw
    )
    return out


def test_sequence_outcome_keys_are_pinned_off(tmp_path, monkeypatch):
    unset = _sequence(tmp_path, monkeypatch, None, name="u.bin")
    assert unset["state"] == "BETA_UNSET" and set(unset) == {"state", "first", "s_b"}
    read = _sequence(tmp_path, monkeypatch, 1.5, name="r.bin")
    assert read["state"] == "READ" and set(read) == {
        "state",
        "first",
        "second",
        "s_b",
        "fresh_baseline",
        "budget",
        "budget_is_beta_x_s_b",
        "second_spend",
    }


def test_a_carried_sequence_with_a_matrix_reads_b_both_runs_and_the_refused_trial(
    tmp_path, monkeypatch
):
    off = _sequence(tmp_path, monkeypatch, 1.5, name="off.bin")
    none = _sequence(tmp_path, monkeypatch, 1.5, matrix=None, name="none.bin")
    assert json.dumps(none, sort_keys=True) == json.dumps(off, sort_keys=True)
    m = gc.RetentionMatrix([P[FIRST], P[SECOND]], SEED)
    on = _sequence(tmp_path, monkeypatch, 1.5, matrix=m, name="on.bin")
    assert set(on) == set(off) | {"retention_matrix"}
    assert "retention_matrix" not in on["second"]
    rest = {k: v for k, v in on.items() if k != "retention_matrix"}
    assert json.dumps(rest, sort_keys=True) == json.dumps(off, sort_keys=True)
    r = on["retention_matrix"]
    assert r["tasks"] == [FIRST, SECOND] and r["b"] == [0.0, 0.25]
    assert r["R"] == [[1.0, 0.5], [1.0, 1.0]]
    assert r["min_after"] == {FIRST: 1.0}  # r1 (A F10): committed reads only
    assert r["trial_min_after"] == {FIRST: 0.75}  # the refused trial's dip, reported beside it
    assert [(e["kind"], e.get("trial")) for e in r["events"]] == [
        ("start", None),
        ("probe", False),
        ("row", None),
        ("probe", True),
        ("probe", True),
        ("row", None),
    ]


def test_beta_unset_gives_one_row(tmp_path, monkeypatch):
    m = gc.RetentionMatrix([P[FIRST], P[SECOND]], SEED)
    out = _sequence(tmp_path, monkeypatch, None, matrix=m)
    r = out["retention_matrix"]
    assert out["state"] == "BETA_UNSET" and r["tasks"] == [FIRST]
    assert r["BWT"] is r["FWT"] is r["min_acc"] is None


def test_an_h_refusal_reads_nothing(tmp_path, monkeypatch):
    def refuse(ledger):
        raise gc.HRunnerRefused("H10_COMPOSITE_LEDGER: planted")

    monkeypatch.setattr(gc, "h_ledger_refusal", refuse)
    m = gc.RetentionMatrix([P[FIRST], P[SECOND]], SEED)
    with pytest.raises(gc.HRunnerRefused):
        _sequence(tmp_path, monkeypatch, 1.5, matrix=m)
    assert m.events == []


# ---- r1 folds (lenses A and B) ----


def test_the_report_says_bwt_is_not_the_owed_retention_read():
    """A F5: BWT on a held column is >= 0 by construction; the matrix does not close (h) point 4."""
    note = gc.RetentionMatrix([P["A"]], SEED).report()["note"]
    for words in (
        "BWT on a held column is >= 0 by construction",
        "the retention commit's own criterion",
        "same reader",
        "amendment (h) point 4",
        "section 6",
        "section 12 item 3",
        "must not be cited as closing it",
    ):
        assert words in note, words


def test_a_foreign_arm_is_refused_before_the_matrix_binds_a_learner():
    """B F11: the columns are checked before `watching` binds the arm's learner."""
    m = gc.RetentionMatrix([P["A"]], SEED)
    with pytest.raises(ValueError, match="not a column"):
        m.watching(_Arm("B", _Learner()))
    assert m.learner is None
    m.read(_Learner())  # the refused arm's learner was never bound


def test_a_problem_id_given_twice_is_refused():
    with pytest.raises(ValueError, match="twice"):
        gc.RetentionMatrix([P["A"], P["B"], P["A"]], SEED)


@pytest.mark.parametrize("seed", [8999, 10000, 9990.0, True, "9990"])
def test_a_seed_outside_g3s_block_is_refused_as_the_arm_refuses_it(seed):
    with pytest.raises(ValueError, match="outside the allowed block"):
        gc.RetentionMatrix([P["A"]], seed)


def test_a_claimed_run_refuses_a_matrix_before_any_row_or_read(tmp_path):
    learner = _Learner()
    held, arm = _Arm("A", learner), _Arm("B", learner)
    ledger, m = _ledger(tmp_path / "c.bin"), gc.RetentionMatrix([P["A"], P["B"]], SEED)
    with pytest.raises(ValueError, match="retention matrix"):
        gc.run_held_arm(
            "C1", arm, ledger, [held], admission=_admission(), claimed=True, matrix=m, epochs=2
        )
    assert m.events == [] and m.learner is None and _rows(ledger) == []


def test_the_arm_reads_its_taught_items_through_taught_items(monkeypatch):
    """B F12: ArmLearner's construction IS taught_items (the runtime column check stays)."""
    calls, real = [], gc.taught_items
    monkeypatch.setattr(gc, "taught_items", lambda *a: calls.append(a) or real(*a))
    arm = gc.ArmLearner(_Learner(), tp.PROBLEMS[FIRST], SEED)
    assert [(c[0], c[1], c[2] is arm.reader) for c in calls] == [(tp.PROBLEMS[FIRST], SEED, True)]
    assert (arm.texts, arm.labels) == real(tp.PROBLEMS[FIRST], SEED, tp.Reader(None))


def test_a_refused_read_binds_nothing():
    """Self-review (lens B's finding 5, the same order in `read`): an unknown column or a second
    start row is refused before the learner is bound."""
    m = gc.RetentionMatrix([P["A"]], SEED)
    with pytest.raises(ValueError, match="not a column"):
        m.read(_Learner(), "Z")
    assert m.learner is None
    learner = _Learner()
    m.read(learner)
    with pytest.raises(ValueError, match="read once"):
        m.read(_Learner())
    assert m.learner is learner and [e["kind"] for e in m.events] == ["start"]


# ---- r3 (lens A finding A3): the note covers the minima too; red before the fix ----
@pytest.mark.xfail(strict=True, reason="red before the r3 lens folds (design 1221 section 6)")
def test_the_report_says_the_committed_minima_are_bounded_and_the_trial_minima_inform():
    note = gc.RetentionMatrix([P["A"]], SEED).report()["note"]
    for words in (
        "min_after and min_acc on a held column are bounded by construction too",
        "trial_min_after and trial_min_acc are the informative read",
    ):
        assert words in note, words
