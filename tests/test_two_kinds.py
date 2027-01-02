"""One problem that needs two kinds of old answers: a memory problem's and a word rule's (`two.*`,
amendment (r)'s line of 2027-01-02). A group hears both answers; each part is asked its own episode.

Exposed fixture seed 9900, throwaway homes. PLANTED: both parts' verdicts, after a few lessons, so
they answer roughly. Bookkeeping, not a measure of learning."""

import copy
import shutil
from collections import Counter

import pytest
import test_g3_shared_home as small
from test_g3_growth_fix import release_brain_cycles  # noqa: F401
from test_g3_memory_units import _ledger, _pose
from test_pairs_group import Stop, stop, whole

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth import pairs_group
from snn_data_lake.growth.grower import AdmissionRefused, taught_values
from snn_data_lake.growth.pairs_group import PAIRS_UNITS, grow_pairs
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

SEED, TWO = small.SEED, "two.xor"
F64, RULE = tp.TWO_PARTS
XOR = tp.TWO_PROBLEMS[TWO]


def bare(episode):
    return [[t.text, t.role, None] for t in episode]


# ---- the questions ------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [9900, 9901])
def test_every_case_comes_up_equally_often_and_no_sentence_comes_back(seed):
    earlier = {
        tp.combo_text(tp.GS, i)
        for split in ("teach", "validation", "future")
        for i in tp.GS_PROBLEMS[RULE].items(seed, split)
    }
    for problem in tp.TWO_PROBLEMS.values():
        seen = set()
        for split, each in (("teach", 8), ("validation", 32)):
            items = problem.items(seed, split)
            assert Counter(problem.part_labels(seed, i) for i in items) == dict.fromkeys(
                [(a, b) for a in tp.LABELS for b in tp.LABELS], each
            )
            texts = {tp.combo_text(tp.GS, i[0]) for i in items}
            assert len(texts) == len(items) and not texts & (seen | earlier)
            seen |= texts


def test_the_right_answer_is_the_rule_over_the_two_true_answers():
    for item in XOR.items(SEED, "validation"):
        a, b = (label == tp.LABELS[1] for label in XOR.part_labels(SEED, item))
        assert (XOR.label(SEED, item) == tp.LABELS[1]) == (a != b)
        assert (tp.TWO_PROBLEMS["two.and"].label(SEED, item) == tp.LABELS[1]) == (a and b)


def test_each_part_is_asked_an_episode_of_its_own_that_has_the_true_answer():
    cues, rule = {True: set(), False: set()}, tp.GS_PROBLEMS[RULE]
    for item in XOR.items(SEED, "teach"):
        text = tp.combo_text(tp.GS, item[0])
        talk, sentence = XOR.part_episodes(SEED, text)
        said = XOR.part_labels(SEED, item)
        assert len(talk) == 66 and [t.text for t in sentence] == [text]
        assert {t.label for t in (*talk, *sentence)} == {None}
        cues[said[0] == tp.LABELS[1]].add(talk[0].text)
        assert said[1] == rule.label(SEED, item[0])
    assert all(len(words) == 1 for words in cues.values()) and cues[True] != cues[False]


# ---- the group in a brain -----------------------------------------------------------------------
@pytest.fixture(scope="module")
def solved(tmp_path_factory):
    """The closed home of a brain of mixed kinds that solved the word rule, then f64."""
    kept = tmp_path_factory.mktemp("two") / "home"
    with home.throwaway_home() as here, pytest.MonkeyPatch.context() as m:
        small._small(m)
        small._exams(m, {RULE: 9})
        brain = gc.make(SEED)
        try:
            sh.mark_mixed(brain.grower.ledger)
            assert sh.teach(brain, RULE, SEED).state == "SOLVED"
            verdicts = iter((False, True))
            m.setattr(tp, "solved", lambda *a, **k: next(verdicts))
            problem, kw = _pose(brain, pid=F64)
            kw["factory"]["t_post_g"] = 15.0
            kw |= {"scope": {"train": [F64], "served": []}, "held": sh._held(brain, [RULE], SEED)}
            brain.grower.pose_taught(brain, problem, **kw, report=lambda: {"n": 1})
            assert brain.grower.run(F64).state == "SOLVED"
        finally:
            brain.close()
        shutil.copytree(here, kept)
    return kept


@pytest.fixture
def brain(solved):
    with opened(solved) as made:
        yield made


class opened:
    """A brain on a copy of the closed home `kept`."""

    def __init__(self, kept):
        self.kept, self.home = kept, home.throwaway_home()

    def __enter__(self):
        shutil.copytree(self.kept, self.home.__enter__(), dirs_exist_ok=True)
        self.brain = gc.make(SEED)
        return self.brain

    def __exit__(self, *error):
        if not getattr(self.brain, "_r2_draft_closed", False):
            self.brain.close()
        self.home.__exit__(*error)


def start(brain, problem=TWO, parts=tp.TWO_PARTS):
    """What `grow_pairs` is given (as `combined_skill._start`)."""
    later = ("engine_binding", *pp.POST_BIND_MARKS)
    bound = brain._g9_actors[RULE].factory
    factory = {k: copy.deepcopy(v) for k, v in bound.items() if k not in later}
    factory |= sh._start_factory(brain, problem, SEED)[0]
    sources = [*factory["labels"], *pp.composite_sources(parts, factory["labels"])]
    composite = {"parts": list(parts), "offsets": list(pp.COMPOSITE_OFFSETS)}
    return factory | {"composite": composite, "source_signs": dict.fromkeys(sources, 1)}


def open_two(brain, problem=TWO):
    ledger, before = brain.grower.ledger, brain.grower.ledger.values
    ledger.values = taught_values()
    try:
        return ledger.open_problem(problem, tp.TWO_PROBLEMS[problem].n_teach_codes(SEED))
    finally:
        ledger.values = before


def lessons(brain, rounds=2):
    """`rounds` of the 32 lessons by the brain's own door; each part is asked once a question."""
    masks = lambda actor: {  # noqa: E731
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }
    actor, events = brain._g9_actors[TWO], {}
    for epoch in XOR.teach_epochs(SEED, rounds):
        for episode in epoch:
            text = episode[-1].text
            if text not in events:
                events[text] = []
                for part, asked in zip(tp.TWO_PARTS, XOR.part_episodes(SEED, text), strict=True):
                    own = brain._g9_actors[part]
                    brain.read_part_d_episode(part, asked, **masks(own))
                    events[text].append(own.last_event_id)
            brain.learn_part_d_episode(TWO, episode, part_events=events[text], **masks(actor))


def say(brain, text):
    """The group's answer to the question whose sentence is `text`."""
    asked = [bare(e) for e in XOR.part_episodes(SEED, text)]
    return brain.compose_held_read(TWO, asked, [[text, "probe", None]])


def older(brain):
    """Every answer and drive of the two parts on the lessons they were taught."""
    return {
        p: brain._g9_actors[p].held_output(brain._g9_actors[p].saved_episodes())
        for p in tp.TWO_PARTS
    }


@pytest.fixture(scope="module")
def marked(solved, tmp_path_factory):
    """(the closed home once the group is taught and marked solved, what was said there)."""
    kept = tmp_path_factory.mktemp("marked") / "home"
    with opened(solved) as brain:
        before = older(brain)
        rec = open_two(brain)
        assert rec.budget == tp.FIRST_BUDGET == 52
        actor = grow_pairs(brain, start(brain), 9900)
        assert older(brain) == before
        lessons(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": TWO})
        brain.grower.ledger.set_state(TWO, "SOLVED")
        assert older(brain) == before and brain._r2_fault is None
        rows = [r for r in brain.grower.ledger.units() if r["problem_id"] == TWO]
        assert len(actor.segment_units()) == len(rows) == PAIRS_UNITS
        assert {tuple(r["scope"]) for r in rows} == {(TWO,)}
        assert brain.grower.ledger.ledger(TWO).spend_units == PAIRS_UNITS
        said = before, everything(brain)
        brain.close()
        brain._r2_draft_closed = True
        shutil.copytree(home.home(), kept)
    return kept, said


def everything(brain):
    exam = [tp.combo_text(tp.GS, i[0]) for i in XOR.items(SEED, "validation")]
    return {
        "exam": [say(brain, text) for text in exam[:16]],
        "records": [brain.held_output_record(p) for p in (*tp.TWO_PARTS, TWO)],
        "right": gl.held_items(brain, XOR, SEED),
        "probe": brain._g9_composite_probe(TWO, {}),
    }


def test_no_older_answer_moves_and_all_answers_come_back_after_a_restart(marked):
    kept, (before, said) = marked
    with opened(kept) as brain:
        assert brain._r2_fault is None and not brain._g9_refused
        assert older(brain) == before and everything(brain) == said
        mark = brain._g9_actors[TWO].factory["composite_solved"]["probe"]
        assert tuple(mark) == said["probe"]
        assert brain._g9_composite_retire_check(TWO, {}) == (32, None)


def test_every_check_of_the_group_asks_each_part_its_own_episode(marked, monkeypatch):
    """The mark's probe, growth's read and the spoken rule."""
    with opened(marked[0]) as brain:
        want = {p: [] for p in tp.TWO_PARTS}
        first = [e[-1].text for e in brain._g9_actors[TWO].first_round()]
        for text in first:
            for part, asked in zip(tp.TWO_PARTS, XOR.part_episodes(SEED, text), strict=True):
                want[part].append(bare(asked))
        assert len({str(e) for e in want[F64]}) == 32
        heard = {}
        for part in tp.TWO_PARTS:
            actor = brain._g9_actors[part]
            real = actor.read_held

            def spy(turns, *a, part=part, real=real, **k):
                heard.setdefault(part, []).append([list(t) for t in turns])
                return real(turns, *a, **k)

            monkeypatch.setattr(actor, "read_held", spy)
        group = brain._g9_actors[TWO]
        for check in (
            lambda: brain._g9_composite_probe(TWO, {}),
            lambda: gl.held_items(brain, XOR, SEED),
            lambda: [brain._rule_pair(group, [[text, "probe", None]]) for text in first],
        ):
            heard.clear()
            check()
            assert heard == want


def test_the_limited_check_of_saved_answers_leaves_such_a_group_to_the_full_read(marked):
    """Reviewer E: it gives both parts the group's text, which would count as moved answers."""
    with opened(marked[0]) as brain:
        brain.saved_reads_on()
        pids = sorted(brain._g9_actors)
        assert brain._g9_group_outputs(None, pids) == {}
        assert brain._g9_marked_groups_moved(pids, {}) is None


def test_after_such_a_group_no_problem_is_posed(marked):
    with opened(marked[0]) as brain:
        before = whole(brain)
        for pid in ("gs.t1.q3.1", "i.S1C0.f16", "ii.xor"):
            assert "TWO_LAST" in brain.grower.solo_refusal(brain, pid)
        with pytest.raises(AdmissionRefused, match="TWO_LAST"):
            sh.pose(brain, "gs.t1.q3.1", SEED)
        assert whole(brain) == before


# ---- what is refused, before the first row -------------------------------------------------------
def refused(brain, match, given=None):
    before = whole(brain)
    with pytest.raises(pp.PosedRefused, match=match):
        grow_pairs(brain, given or start(brain), 9900)
    assert whole(brain) == before and TWO not in brain._g9_actors and brain._r2_fault is None


def test_a_group_that_breaks_a_term_is_born_in_no_part(brain, monkeypatch):
    open_two(brain)
    real = pairs_group.pairs_factory

    def hears_a_word(*a, **k):
        factory = real(*a, **k)
        factory["units"][5]["w_in"][3] = 0.1
        return factory

    with monkeypatch.context() as m:
        m.setattr(pairs_group, "pairs_factory", hears_a_word)
        refused(brain, "COMPOSITE_PAIRS")
    row = gl.Ledger._birth_row
    for scope in (None, [TWO, F64], [F64]):
        with monkeypatch.context() as m:
            m.setattr(gl.Ledger, "_birth_row", lambda *a, scope=scope: Row(row(*a), scope))
            refused(brain, "TWO_SCOPE")
    with monkeypatch.context() as m:  # on a ledger without (r)'s mark the older check stays
        m.setattr(gl.Ledger, "mixed_terms", lambda self: None)
        refused(brain, "HELD_FILLERS")
    swapped = start(brain, parts=tp.TWO_PARTS[::-1])
    refused(brain, "TWO_GROUP_ONLY", swapped)
    with monkeypatch.context() as m:
        m.setattr(brain, "_g9_on_live_home", lambda: True)
        refused(brain, "PAIRS_LIVE")


class Row(dict):
    """A birth row whose scope, when the caller adds it, comes out as `scope` (None: left out)."""

    def __init__(self, row, scope):
        super().__init__(row)
        self.planted = scope

    def __or__(self, other):
        return {**self, **({} if self.planted is None else {"scope": self.planted})}


@pytest.mark.parametrize("change", [{"scope": [TWO, F64]}, {"scope": None}])
def test_a_group_finished_by_a_second_call_goes_through_the_same_checks(brain, monkeypatch, change):
    open_two(brain)
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(brain, "bind_part_d_reader", stop)
        grow_pairs(brain, start(brain), 9900)
    units = gl.Ledger.units
    with monkeypatch.context() as m:
        m.setattr(
            gl.Ledger,
            "units",
            lambda self: [{**r, **change} if r["problem_id"] == TWO else r for r in units(self)],
        )
        refused(brain, "TWO_SCOPE")
    actor = grow_pairs(brain, start(brain), 9900)
    assert len(actor.segment_units()) == PAIRS_UNITS
    assert brain.grower.ledger.ledger(TWO).spend_units == PAIRS_UNITS


def test_the_problem_binds_as_that_group_and_as_nothing_else(brain):
    plain = {k: v for k, v in start(brain).items() if k != "composite"}
    with pytest.raises(pp.PosedRefused, match="TWO_GROUP_ONLY"):
        pp.compose_bind_check(plain)
    factory = pairs_group.pairs_factory(brain, start(brain), 500)
    pp.compose_bind_check(factory)
    with pytest.raises(pp.PosedRefused, match="TWO_GROUP_ONLY"):
        pp.compose_bind_check(factory | {"composite": {**factory["composite"], "form": None}})


def test_only_a_home_marked_for_it_takes_the_problem(tmp_path):
    unmarked, marked = _ledger(tmp_path), _ledger(tmp_path, "mixed.bin")
    sh.mark_mixed(marked)
    assert marked.open_problem(TWO, 32).budget == tp.FIRST_BUDGET
    with pytest.raises(gl.LedgerError, match="FLAT_FIRST_SCOPE"):
        marked.open_problem("two.and", 32)
    assert not unmarked.mixed_terms()
