"""The brain grows only when its existing neurons fail (row and design r3:
specs/022-unified-brain-arc/evidence/g3-grow-on-failure-ROW-1223.md, signed by reviewers A and B).

Three test-only problems in the five-word form, and the exam check that decides growth. Exposed
fixture seed 9900 and throwaway homes only; nothing here is measured."""

import io
import json
from types import SimpleNamespace

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
RULES = {
    "gf.easy": lambda p, q, a, b, c: p,
    "gf.hard": lambda p, q, a, b, c: (p & q) ^ (a & 1),
    "gf.mid": lambda p, q, a, b, c: p ^ q,
}
SPLITS = ("teach", "validation", "future")


# ---- the three problems ----------------------------------------------------------------------------


@pytest.mark.parametrize("pid", sorted(RULES))
def test_a_problem_labels_by_its_own_rule_over_all_five_words(pid):
    problem = tp.GF_PROBLEMS[pid]
    for split in SPLITS:
        for item in problem.items(SEED, split):
            (turn,) = problem._episode(item, problem.label(SEED, item))
            assert turn.text == tp.combo_text(tp.C1DW, item) and len(turn.text.split()) == 5
            assert turn.label == tp.LABELS[RULES[pid](*item)]
    odd = {w for i, w in enumerate(tp.C1DW_WORDS["R1"]) if i % 2}
    assert odd == {"ark", "ash", "bag", "bed"}


@pytest.mark.parametrize("seed", [9900, 9907, 8000])
def test_the_split_is_its_own_and_holds_no_reserved_texts(seed):
    parts = {n: tp.gf_partition(seed, n) for n in (16, 32, 64)}
    for n, p in parts.items():
        assert {k: len(v) for k, v in p.items()} == {"validation": 16, "future": 24, "teach": n}
        groups = [g for part in p.values() for g in part]
        assert len(set(groups)) == len(groups)
        # the exam and the held-out texts are the same at every taught size, and the sizes nest
        assert (p["validation"], p["future"]) == (parts[16]["validation"], parts[16]["future"])
        assert p["teach"][:16] == parts[16]["teach"]
        for k, size in enumerate((8, 8, 3)):  # no exam ever holds an untaught word
            assert {g[k] for g in p["teach"]} == set(range(size))
    assert parts[16]["validation"] != tp.c1dw_partition(seed, 64)[0]["validation"]
    with pytest.raises(ValueError):
        tp.gf_partition(seed, 17)


@pytest.mark.parametrize("pid", sorted(RULES))
def test_the_problems_share_one_split_and_none_can_be_read_past_it(pid):
    problem, easy = tp.GF_PROBLEMS[pid], tp.GF_PROBLEMS["gf.easy"]
    for split in SPLITS:
        assert problem.items(SEED, split) == easy.items(SEED, split)
    assert [len(problem.items(SEED, s)) for s in SPLITS] == [4 * tp.GF_TEACH, 64, 96]
    for read in (problem.items, problem.episodes):
        with pytest.raises(PermissionError):
            read(SEED, "future_d")
    with pytest.raises(KeyError):
        problem.construction_episodes(SEED, "future_d")


def test_the_ids_are_posable_for_growth_but_not_registered():
    assert tuple(tp.GF_PROBLEMS) == ("gf.easy", "gf.hard", "gf.mid")
    assert not set(tp.GF_PROBLEMS) & (set(tp.PROBLEMS) | set(tp.DEV_PROBLEMS))
    for pid, problem in tp.GF_PROBLEMS.items():
        assert tp.growth_refusal(pid) is None and tp.growth_problem(pid) is problem
        assert tp.is_growth_problem(problem) and tp.resolve(pid) is problem
        copy = tp.Problem(pid, "combo", family=tp.GF, labelling=problem.labelling)
        assert not tp.is_growth_problem(copy)
    assert tp.growth_refusal("c1dw.t64") is not None
    assert not set(tp.GF_PROBLEMS) & set((*gl.CANONICAL_PROBLEMS, *gl.CONFIRM_PROBLEMS))


@pytest.mark.parametrize("other", ["c1d", "c1dw.t64", "gc.easy", "gf.mid"])
def test_a_problem_never_shares_a_home(other):
    assert "SOLO_HOME" in tp.solo_home([other], "gf.easy")
    assert "SOLO_HOME" in tp.solo_home(["gf.easy"], other)
    assert tp.solo_home(["gf.easy"], "gf.easy") is None


def test_the_grower_and_the_binder_refuse_a_shared_home():
    from test_c1dw_large_item_kind import _grower

    from snn_data_lake.growth.grower import AdmissionRefused
    from snn_data_lake.instruments.g10_engine_binder import BinderRefused, EngineBinder

    for held, pid in ((["c1d"], "gf.easy"), (["gf.easy"], "c1d")):
        with pytest.raises(AdmissionRefused, match="SOLO_HOME"):
            _grower(held)(pid)
        fake = SimpleNamespace(
            _problems={"train": lambda g, pid=pid: [pid]}, _used={held[0]: ("train", 0)}
        )
        with pytest.raises(BinderRefused, match="SOLO_HOME"):
            EngineBinder._ids(fake, "train", 0)


@pytest.mark.parametrize("pid", sorted(RULES))
def test_the_sealed_exam_never_scores_one(tmp_path, pid):
    from snn_data_lake.instruments import sealed_exam as se

    store, home = tmp_path / "store", tmp_path / "home"
    home.mkdir()
    job = {"tag": "t", "problem": pid, "seed": SEED, "split": "future", "cap": 10**6}
    with pytest.raises(se.Unsealed, match="never sat"):
        se.serve(store, home, io.StringIO(json.dumps(job) + "\n"), io.StringIO())
    assert se.read_scores(store) == []
