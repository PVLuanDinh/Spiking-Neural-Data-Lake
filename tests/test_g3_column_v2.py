"""Unit source column.v2 (amendment (p) 12; g10-listening-rule-DRAFT-1226.md section 2): a batch
looks at every non-empty set of word places once and keeps the best. Taught texts and labels only,
exposed seeds; the run at the end uses tiny problems in a throwaway home."""

import hashlib
import json

import pytest
from test_g3_exam_v2 import _levels
from test_g3_shared_home import ONE, SEED, Stop, _restarted, _stop
from test_g3_shared_home import brain as brain  # noqa: PLC0414
from test_g3_shared_home import small as small  # noqa: PLC0414

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import taught_problems as tp

V2, SHUFFLED = "column.v2", "column.shuffled.v2"


def _taught(pid, seed=SEED):
    problem = tp.GS_PROBLEMS[pid]
    items = problem.items(seed, "teach")
    return [tp.combo_text(tp.GS, i) for i in items], [problem.label(seed, i) for i in items]


def _batch(pid, kind, ordinal, seed=SEED, labels=None):
    texts, own = _taught(pid, seed)
    return gl.column_batch(texts, labels or own, seed, pid, ordinal, 9, kind, 9)


def _places(units, texts):
    """The word places a batch hears, read off which words its units need."""
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.interaction_learning import text_features

    line = {}
    for text in texts:
        for place, word in enumerate(text.split()):
            (on,) = (i for i, v in enumerate(text_features(word, ip.N_IN)) if v)
            line[on] = place
    heard = {tuple(sorted(line[i] for i, w in enumerate(u.w_in) if w)) for u in units}
    assert len(heard) == 1
    return heard.pop()


@pytest.mark.parametrize("pid, needed", [("gs.t0.p3.0", (0, 2)), ("gs.t1.q5.7", (1, 4))])
def test_every_batch_hears_the_places_the_label_follows_from(pid, needed):
    texts, _ = _taught(pid)
    for ordinal in range(0, 45, 9):
        units, evals = _batch(pid, V2, ordinal)
        assert _places(units, texts) == needed
        assert evals == 31 * 9 * len(texts)  # five words: 31 sets, each once
        assert len(units) == 9 and [u.sign for u in units] == [1] * 8 + [-1]
    assert _batch(pid, V2, 0) == _batch(pid, V2, 0)
    assert _batch(pid, V2, 0) != _batch(pid, V2, 9)


def test_the_twin_makes_the_same_search_on_labels_shuffled_once_per_seed():
    import random

    texts, labels = _taught(ONE)
    mixed = random.Random(f"shuf:{SEED}").sample(labels, len(labels))
    for ordinal in (0, 9):
        assert _batch(ONE, SHUFFLED, ordinal) == _batch(ONE, V2, ordinal, labels=mixed)
    assert _batch(ONE, SHUFFLED, 0) != _batch(ONE, V2, 0)


def test_on_a_tie_the_first_and_smallest_set_wins():
    texts, labels = _taught(ONE)
    units, _ = _batch(ONE, V2, 0, labels=[labels[0]] * len(labels))  # nothing to explain
    first = _places(units, texts)
    assert first == (4,)  # places are counted from the last word, as in column.v1


def test_more_than_eight_words_are_refused():
    words = "ant bee cat elk fox gnu hen yak".split()  # eight input lines
    labels = [tp.LABELS[0], tp.LABELS[1]]
    texts = [" ".join(words), " ".join(reversed(words))]
    _, evals = gl.column_batch(texts, labels, SEED, "x", 0, 9, V2, 9)
    assert evals == 255 * 9 * 2
    longer = [t + " owl" for t in texts]
    gl.column_batch(longer, labels, SEED, "x", 0, 9, "column.v1", 9)
    for kind in (V2, SHUFFLED):
        with pytest.raises(ValueError, match="COLUMN_V2_WORDS"):
            gl.column_batch(longer, labels, SEED, "x", 0, 9, kind, 9)


def test_the_first_version_never_lists_every_set(monkeypatch):
    """The list doubles with each word: 72 MB at 22 words (reviewer D)."""
    monkeypatch.setattr(gl.itertools, "combinations", lambda *a: 1 / 0)
    for kind in ("column.v1", "column.random.v1", "column.shuffled.v1"):
        _batch(ONE, kind, 0)
    with pytest.raises(ZeroDivisionError):
        _batch(ONE, V2, 0)


@pytest.mark.parametrize(
    "kind, digest",
    [
        ("column.v1", "6d1ee8d392b4be1b"),
        ("column.random.v1", "50d25946928e6b8a"),
        ("column.shuffled.v1", "3e4c9e81a59e1a63"),
    ],
)
def test_the_first_version_and_its_twins_draw_what_they_drew(kind, digest):
    """Digests taken at dc267fc0f, before column.v2 was built."""
    batches = [_batch(ONE, kind, o)[0] for o in (0, 9)]
    rows = [[list(u.w_in), u.threshold, u.window, u.sign] for b in batches for u in b]
    assert hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:16] == digest


def test_an_unknown_source_is_refused_before_anything_is_written(brain):
    with pytest.raises(LedgerError, match="SHARED_SETTING"):
        sh.teach(brain, ONE, SEED, source="column.v3")
    ledger = brain.grower.ledger
    assert ONE not in ledger.problem_ids()
    assert not [r for r in ledger.events() if r.get("kind") == sh.START_KIND]


def test_a_shared_problem_grows_on_the_source_it_names_and_keeps_it(brain, monkeypatch):
    seen, real = [], gl.column_batch
    monkeypatch.setattr(gl, "column_batch", lambda *a, **k: (seen.append(a[6]), real(*a, **k))[1])
    with monkeypatch.context() as m, pytest.raises(Stop):
        _levels(m, {ONE: "f" * 12})
        _stop(m, "before the exam", ONE, 5)
        sh.teach(brain, ONE, SEED, source=V2)
    assert seen == [V2]
    brain = _restarted(brain)
    try:
        with pytest.raises(LedgerError, match="SHARED_SOURCE"):
            sh.teach(brain, ONE, SEED)
        _levels(monkeypatch, {ONE: "f" * 8 + "p"})
        assert sh.teach(brain, ONE, SEED, source=V2).state == "SOLVED"
        assert set(seen) == {V2} and sh.outcome(brain, ONE)["source"] == V2
    finally:
        brain.close()
