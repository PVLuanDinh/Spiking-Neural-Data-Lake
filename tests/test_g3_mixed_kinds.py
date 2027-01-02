"""G3 amendment (r) (g3-growth-loop.md, 2027-01-02): `gs.` rules, c1d and memory problems in one
brain, each under its own terms. Exposed fixture seed 9900, throwaway homes; no measurement."""

import copy
from types import SimpleNamespace

import pytest
from test_g3_growth_fix import SEED, _brain, release_brain_cycles  # noqa: F401
from test_g3_memory_units import _ledger, _pose, _solved_with_units
from test_posed_trial_grower import _args

from snn_data_lake.growth import grower as gr
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import engine_generation
from snn_data_lake.instruments import growth_campaign as campaign
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

GS, F16 = "gs.t0.p3.0", "i.S1C0.f16"
P, R = "flat budget (p), not beta", "flat budget (r), not beta"
KINDS = {GS: (128, P), "gs.t1.q3.1": (128, P), "c1d": (32, R), "i.S1C0.f64": (8, R)}


def _open(ledger, pid):
    return ledger.open_problem(pid, KINDS[pid][0], exam=pid.startswith("gs."))


# ---- the ledger ----------------------------------------------------------------------------------
@pytest.mark.parametrize("order", [list(KINDS), list(KINDS)[::-1]])
def test_every_kind_opens_at_the_first_budget_under_its_own_terms_in_any_order(tmp_path, order):
    ledger = _ledger(tmp_path)
    sh.mark_mixed(ledger)
    for pid in order:
        rec = _open(ledger, pid)
        assert (rec.budget, rec.baseline_at_open) == (tp.FIRST_BUDGET, None)
        ledger.record_spend(pid, 9, 1)
        ledger.record_attempt(pid, True)
        ledger.set_state(pid, "SOLVED")
    opened = {r["problem_id"]: r["budget_rule"] for r in ledger.rows() if r.get("op") == "open"}
    assert opened == {pid: label for pid, (_, label) in KINDS.items()}
    for read in (ledger.baseline, ledger._positive_solve_exists):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_NOT_A_G3_READ"):
            read()
    with pytest.raises(campaign.HRunnerRefused, match="H_FLAT_FIRST_LEDGER"):
        campaign.h_ledger_refusal(ledger)
    assert tp.BETA is None


def test_each_kind_keeps_its_own_refusals(tmp_path):
    ledger = _ledger(tmp_path)
    sh.mark_mixed(ledger)
    with pytest.raises(gl.LedgerError, match="SHARED_NO_EXAM"):
        ledger.open_problem(GS, 128)
    with pytest.raises(gl.LedgerError, match="starved"):  # the floor stays for every other kind
        ledger.open_problem("c1d", tp.FIRST_BUDGET + 1)
    for pid in ("ii.twin", "gen.cap4d.v1.w0.i0", "gf.easy"):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_SCOPE"):
            ledger.open_problem(pid, 8, exam=True)
    assert len(list(ledger.rows())) == 1  # the mark
    for pid, why in ((GS, "SHARED_DRAW_OPEN"), ("c1d", "FLAT_ONE_DRAW")):
        _open(ledger, pid)
        with pytest.raises(gl.LedgerError, match=why):
            ledger.new_teaching(pid)
    ledger.record_spend(GS, 45, 1)
    for _ in range(4):
        ledger.record_attempt(GS, False, 25, check={"exam": 128, "wrong": [["a", "b", "c"]]})
    ledger.set_state(GS, "UNSOLVED")
    ledger.new_teaching(GS)  # (p) 2: the second draw of a used-up first one
    assert ledger.ledger(GS).budgets_drawn == 2


def test_a_home_marked_earlier_takes_no_kind_that_was_added_later(tmp_path, monkeypatch):
    """Reviewer B: its terms would be written after the first problems' spending was known."""
    ledger = _ledger(tmp_path)
    sh.mark_mixed(ledger)
    (row,) = ledger.rows()
    assert row["terms"] == gl.MIXED_TERMS
    monkeypatch.setitem(gl.MIXED_TERMS, "ii.twin", gl.FLAT_MIXED_RULE)
    for ask in (ledger.rule_for, lambda pid: ledger.open_problem(pid, 4)):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_SCOPE: 'ii.twin'"):
            ask("ii.twin")
    later = _ledger(tmp_path, "later.bin")
    sh.mark_mixed(later)
    assert later.open_problem("ii.twin", 4).budget == tp.FIRST_BUDGET


def test_the_mark_is_first_alone_and_never_on_the_live_home(tmp_path, monkeypatch):
    from snn_data_lake.instruments.growth_confirm import BUDGET_KIND

    ledger = _ledger(tmp_path)
    with pytest.raises(gl.LedgerError, match="FLAT_FIRST_WRITER"):
        ledger.mark_flat_mixed()
    sh.mark_mixed(ledger)
    for again in (sh.mark_mixed, sh.mark, engine_generation.mark_flat_first):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_ORDER"):
            again(ledger)
    late, confirm = _ledger(tmp_path, "late.bin"), _ledger(tmp_path, "confirm.bin")
    late.open_problem("ii.xor", 4)
    confirm.record_event({"kind": BUDGET_KIND})
    for taken in (late, confirm):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_ORDER"):
            sh.mark_mixed(taken)
    fresh = _ledger(tmp_path, "fresh.bin")

    def live(_path):
        raise home.LiveHomeRefused("planted")

    monkeypatch.setattr(home, "assert_not_live_home", live)
    with pytest.raises(home.LiveHomeRefused, match="planted"):
        sh.mark_mixed(fresh)
    assert not list(fresh.rows())


def test_units_of_any_kind_make_a_start_under_the_mark_only(tmp_path):
    """(r) 7, and reviewer A: on every other ledger only units of a `gs.` problem do, as before."""
    mixed, unmarked = _ledger(tmp_path), _ledger(tmp_path, "plain.bin")
    sh.mark_mixed(mixed)
    for ledger in (mixed, unmarked):
        _solved_with_units(ledger)
        unit = {"kind": "unit", "problem_id": "ii.xor", "unit_id": 0}
        ledger.units = lambda unit=unit: [unit]
    assert sh._solved(mixed, GS) == ["ii.xor"]
    with pytest.raises(gl.LedgerError, match="NO_UNIT_SET"):
        sh._solved(unmarked, GS)


def test_night_practice_refuses_a_mixed_home(tmp_path):
    ledger = _ledger(tmp_path)
    sh.mark_mixed(ledger)
    brain = SimpleNamespace(
        _g9_port_mode=True,
        _append_budget=1,
        _g9_waiting=dict,
        _g9_actors={},
        grower=SimpleNamespace(ledger=ledger),
    )
    with pytest.raises(RuntimeError, match="NIGHT_NOT_READY: this home is marked flat_mixed_v1"):
        sh.night_practice([GS], SEED)(brain)


def test_a_gs_problem_shares_a_home_with_the_other_kinds_under_the_mark_only(tmp_path):
    def refusal(ledger, pid):
        brain = SimpleNamespace(_g9_actors={})
        return gr.Grower.solo_refusal(SimpleNamespace(ledger=ledger, problems={}), brain, pid)

    mixed, unmarked = _ledger(tmp_path), _ledger(tmp_path, "plain.bin")
    sh.mark_mixed(mixed)
    for ledger in (mixed, unmarked):
        _solved_with_units(ledger)  # ii.xor
    assert refusal(mixed, GS) is None and "SOLO_HOME" in refusal(unmarked, GS)
    _open(mixed, GS)
    assert refusal(mixed, "c1d") is None and refusal(mixed, "gs.t1.q3.1") is None
    assert "SOLO_HOME" in refusal(mixed, "gs.t0.q3.1")  # a taught block is used once, as in (p)
    for pid in ("c1dw.t64", "gf.easy", "say.back"):  # these still live alone
        assert "SOLO_HOME" in refusal(mixed, pid)


# ---- plain units beside a memory problem -------------------------------------------------------
@pytest.fixture
def solved_f16(monkeypatch):
    """A mixed brain that solved f16 with nine memory units. PLANTED: the two attempts' verdicts."""
    with home.throwaway_home():
        b = _brain(port=True)
        try:
            sh.mark_mixed(b.grower.ledger)
            verdicts = iter((False, True))
            monkeypatch.setattr(tp, "solved", lambda *a, **k: next(verdicts))
            problem, kw = _pose(b, pid=F16)
            kw["factory"]["t_post_g"] = 15.0
            b.grower.pose_taught(b, problem, **{**kw, "scope": {"train": [F16], "served": []}})
            assert b.grower.run(F16).state == "SOLVED"
            monkeypatch.setattr(tp, "solved", lambda *a, **k: True)
            yield b
        finally:
            b.close()


def _fires_on(word, count):
    """`count` plain units that fire on `word` and nothing else, as a source gives them."""
    lines = [i for i, v in enumerate(gl_features(word)) if v]
    return [gl.column_unit(lines, ip.ranks(word), k, 1, 0) for k in range(count)]


def gl_features(word):
    from snn_data_lake.readout.interaction_learning import text_features

    return text_features(word, ip.N_IN)


def _plain_beside(b, word, scope=None):
    """ii.xor posed beside f16; its nine units fire on `word`."""
    problem, kw = _args(b, "ii.xor")
    if scope:
        kw["scope"] = {"train": scope, "served": []}
    held = {F16: gl.held_problem(tp.resolve(F16), SEED)}
    loop = b.grower.pose_taught(b, problem, **kw, held=held, report=lambda: {"n": 1})
    real = loop.source

    def source(count):
        units, *rest = real(count)
        fixed = _fires_on(word, count)
        new = [
            copy.replace(u, w_in=f.w_in, threshold=f.threshold, window=f.window)
            for u, f in zip(units, fixed, strict=True)
        ]
        return new, *rest

    loop.source = source
    return b.grower.run


@pytest.mark.parametrize(
    "judge,why", [("grower", "crosses on held problem"), ("door", "GATE10_HELD_SILENCE")]
)
def test_a_plain_unit_that_fires_on_a_filler_is_refused(solved_f16, monkeypatch, judge, why):
    b = solved_f16
    lessons = [
        [[t.text, t.role, None] for t in e]
        for epoch in tp.resolve(F16).teach_epochs(SEED, 4)
        for e in epoch
    ]
    before = b._g9_actors[F16].held_output(lessons)
    if judge == "door":
        monkeypatch.setattr(gr.Grower, "_backstop", lambda *a: None)
    with pytest.raises((gr.TaughtRefused, pp.PosedRefused), match=why):
        _plain_beside(b, "box")("ii.xor")
    assert not b._g9_actors["ii.xor"].segment_units()
    assert b._g9_actors[F16].held_output(lessons) == before


def test_silent_or_unheard_plain_units_grow_and_every_lesson_keeps_its_bits(solved_f16):
    """Units that f16 doesn't hear may fire on its filler; each answer and drive on every taught
    lesson stays, also after a restart."""
    b = solved_f16
    lessons = [
        [[t.text, t.role, None] for t in e]
        for epoch in tp.resolve(F16).teach_epochs(SEED, 4)
        for e in epoch
    ]
    before = b._g9_actors[F16].held_output(lessons)
    assert _plain_beside(b, "box", scope=["ii.xor"])("ii.xor").state == "SOLVED"
    assert len(b._g9_actors["ii.xor"].segment_units()) == 9
    assert b._g9_actors[F16].held_output(lessons) == before
    b.close()
    again = _brain(port=True)
    try:
        assert again._g9_actors[F16].held_output(lessons) == before
    finally:
        again.close()


def _held(b):
    return sh._held(b, [F16], SEED)


def test_a_turn_text_that_the_first_epoch_lacks_keeps_plain_units_out(solved_f16):
    b, ledger = solved_f16, solved_f16.grower.ledger
    actors, held = b._g9_actors, _held(b)
    assert gr._held_fillers(ledger, "c1d", held, actors) is None
    fewer = {F16: copy.replace(held[F16], texts=held[F16].texts[1:])}
    for less in (
        (held, None),  # no brain to look in: as on every other ledger
        (held, {}),  # solved, and its reader is not in this process
        ({}, actors),  # solved, but the grower's judge isn't asked about it
        (fewer, actors),  # nor about each of its texts
    ):
        assert "HELD_FILLERS" in gr._held_fillers(ledger, "c1d", *less)
    bound = actors[F16].factory["engine_binding"]
    plan = [[list(episode) for episode in epoch] for epoch in bound["schedule"]]
    plan[-1][0].insert(1, ["hat", "context", None])
    bound["schedule"] = plan  # another plan: a bound one can't be edited
    more = {F16: copy.replace(held[F16], texts=(*held[F16].texts, "hat"))}
    for texts in (held, more):  # neither judge reads it, then the grower's alone
        assert "HELD_FILLERS" in gr._held_fillers(ledger, "c1d", texts, actors)
    problem, kw = _args(b, "c1d")
    with pytest.raises(gr.AdmissionRefused, match="HELD_FILLERS"):
        b.grower.pose_taught(b, problem, **kw, held=held, report=lambda: {"n": 1})


@pytest.mark.parametrize("pid", [p for p in gl.MEMORY_GROWTH_PROBLEMS if p in gl.MIXED_TERMS])
def test_both_judges_and_the_lessons_hold_the_same_turn_texts(pid):
    """The grower reads `Held.texts`, the door `first_round`; the lessons are all bound."""
    problem = tp.resolve(pid)
    lessons = [e for epoch in problem.teach_epochs(SEED, 60) for e in epoch]
    bound = [[[t.text, t.role, t.label] for t in e] for e in lessons]
    schedule = [bound[i : i + 8] for i in range(0, len(bound), 8)]
    factory = {"problem_id": pid, "seed": SEED, "engine_binding": {"schedule": schedule}}
    door = pp.PosedActor.first_round(SimpleNamespace(factory=factory))
    held = gl.held_problem(problem, SEED, door)
    texts = {t.text for e in lessons for t in e}
    assert set(held.texts) == {t.text for e in door for t in e} == texts
    assert len(texts) == (30 if pid == "i.S1C0.mixed" else 10)  # it has 24 fillers, the others four


def test_a_linked_plain_unit_is_refused_beside_a_filler_problem(solved_f16, monkeypatch):
    """It fires with another unit, so its own turn's text doesn't judge it (reviewer B)."""
    from snn_data_lake.growth.grown_cascade import Link, chain_of

    b = solved_f16
    run = _plain_beside(b, "box", scope=["ii.xor"])
    loop = b.grower.problems["ii.xor"]
    plain = loop.source

    def source(count):
        (*units, last), *rest = plain(count)
        last = copy.replace(last, pre=(Link(units[0].unit_id, 1, 1.0, 1, 1.0, 1.0),), depth=1)
        by_id = {u.unit_id: u for u in (*units, last)}
        chain = chain_of(last, by_id)
        return [*units, copy.replace(last, chain=chain, window=max(last.window, chain))], *rest

    loop.source = source
    with pytest.raises(gr.TaughtRefused, match="HELD_FILLERS"):
        run("ii.xor")
    assert not b._g9_actors["ii.xor"].segment_units()


def test_a_plain_unit_fires_by_its_turns_text_alone(solved_f16):
    """The ground of (r) 4, on the engine's own reading (`_turn_features`): the units of ii.xor fire
    in a turn of f16's lesson exactly as on that turn alone, in two orders and in both roles."""
    b = solved_f16
    assert _plain_beside(b, "box", scope=["ii.xor"])("ii.xor").state == "SOLVED"
    actor, tau = b._g9_actors[F16], b._g9_actors[F16].reader.learner.tau
    plain = [u.unit_id for u in actor.units if not u.cell]
    lesson = [[t.text, t.role, None] for t in next(iter(tp.resolve(F16).teach_epochs(SEED, 1)))[0]]

    def fired(turns):
        pool = pp.reservoir_fork(actor.reader.reservoir_of())
        pool.reset_carriers()
        pool.count = 0
        _, _, crossing = actor._turn_features(pool, turns, tau, {})
        return [crossing[k] for k in plain]

    alone = {t: fired([[t, role, None]]) for t, role, _ in lesson}
    assert any(x is not None for x in alone["box"]) and len(plain) == 9
    for turns in (lesson, lesson[::-1]):
        for k, (text, role, _) in enumerate(turns):
            assert fired(turns[: k + 1]) == alone[text]
            assert fired([[text, {"context": "probe"}.get(role, "context"), None]]) == alone[text]


def test_c1ds_check_runs_in_a_brain_with_memory_units(solved_f16):
    """Its scratch copies step the memory units too, so their rows name the turns' digest."""
    from snn_data_lake.instruments import growth_confirm

    b = solved_f16
    problem, kw = growth_confirm.pose(b, "c1d", SEED, "learned", 25)
    loop = b.grower.pose_taught(b, problem, **kw, held=_held(b), report=lambda: {"n": 1})
    lessons = next(iter(problem.teach_epochs(SEED, 1)))
    fold = {lessons[0][0].text}
    assert loop.learner.four_refits([lessons[:3]], folds=[fold])[0] in (0, 1)


def test_teach_runs_a_gs_problem_beside_a_memory_problem_under_its_own_retry_rule(
    solved_f16, monkeypatch
):
    """PLANTED: the first attempt ends the run, so nothing is taught."""

    class Reached(Exception):
        pass

    seen = {}

    def attempt(self):
        seen[self.problem_id] = self.shared
        raise Reached

    monkeypatch.setattr(gl.GrowthLoop, "_attempt", attempt)
    b = solved_f16
    with pytest.raises(Reached):
        sh.teach(b, GS, SEED, exam="exam.v2", source="column.v2")
    assert set(b.grower._held[GS]["held"]) == {F16}
    assert seen == {GS: True}  # (p) 9


def test_no_problem_is_offered_another_ones_units(solved_f16):
    """(r) 3, reviewer F: a try with f16's set would give a `gs.` problem units born for f16."""
    b = solved_f16
    sh.offer_sets(b)
    before = len(list(b.grower.ledger.events()))
    with pytest.raises(gl.LedgerError, match="SHARED_SETTING: on an"):
        sh.teach(b, GS, SEED, exam="exam.v2", pick_sets="one_set.v1", rank={"rule": "refits"})
    with pytest.raises(gr.AdmissionRefused, match="MIXED_SETS"):
        sh.pose(b, GS, SEED, exam="exam.v2", pick_sets="one_set.v1", rank={"rule": "refits"})
    assert len(list(b.grower.ledger.events())) == before and GS not in b._g9_actors
