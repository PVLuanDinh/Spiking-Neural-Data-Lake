"""T131 N8 (2026-12-21): G2 2.21's varied-filler delayed cue (kind `if`, PR 105 e2b94fe9b),
ported into readout/taught_problems.py and registered only at the two cells G5's live-pool row
runs: i.S1C0 at delay_turns 16 (no-harm) and 64 (judged), PR 25 1960a5d2 section 6. One filler
word re-drawn on 2026-12-22 (N8 r2: "ash" -> "auk", off the compose cue's bucket 10). Seeds 0,
8000 and 8001 are dev seeds, used only as generator inputs; no board block is read."""

import hashlib

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.readout import taught_problems as tp

NEW = ("i.S1C0.f16", "i.S1C0.f64")
#: the 17 ids registered before N8; their episodes' and labels' digest, taken on PR 149 ec14b6c4e
#: (PR 169's four gc.* ids, landing batch 6, came after it)
LATER = ("gc.m1", "gc.u", "gc.easy", "gc.m1x6")
OLD = sorted(set(tp.PROBLEMS) - set(NEW) - set(LATER))
OLD_DIGEST = "a0f0e13f8c821e8bd509054c967263843185108fed44d35d2690cbc223e3f6a3"
#: the new ids' streams as PR 25's instruments copy (8e4005910, G5's fixtures) generates them
PR25_DIGEST = "bced4e47f5126f351e81b7330da76a03d0da0c8fb11e812ac9cd98db64cef59e"
#: the same streams with the re-drawn filler (N8 r2, 2026-12-22)
IF_DIGEST = "7e38bb23f4406d5cf264e52a3764d4e806d037a21325e37db81dd92d32244d77"
#: G2 2.21's own filler words (PR 105 and PR 25's copy hold "ash")
FILLERS_2_21 = (tp.FILLER, "ash", "axe", "fun")
#: the registry's filler buckets (PR 105's BUCKETS_V with "ash": 10 re-drawn), read off the encoder
BUCKETS_V = {"auk": 46, "axe": 12, "fun": 36}


def _split(p, seed, name):
    """A split's episodes (teach as two epochs), or its refusal's message (hx.draw refuses)."""
    try:
        if name == "teach":
            return list(p.teach_epochs(seed, 2))
        return p.construction_episodes(seed, name, purpose="construction_check")
    except Exception as e:
        return f"{type(e).__name__}: {e}"


def _registry_digest(pids):
    """Every split of every id at seeds 0 and 8000."""
    h = hashlib.sha256()
    for pid in sorted(pids):
        p = tp.PROBLEMS[pid]
        for seed in (0, 8000):
            for name in ("teach", *tp.SPLIT_OFFSETS):
                out = _split(p, seed, name)
                h.update(repr((pid, p.kind, p.delay_turns, seed, name, out)).encode())
    return h.hexdigest()


def _if_digest():
    """The new ids' 30 teach epochs and both held-out splits at three dev seeds."""
    h = hashlib.sha256()
    for pid in NEW:
        p = tp.PROBLEMS[pid]
        for seed in (0, 8000, 8001):
            teach = list(p.teach_epochs(seed, 30))
            h.update(repr((pid, p.kind, p.delay_turns, seed, "teach", teach)).encode())
            for s in ("validation", "future"):
                h.update(repr((pid, seed, s, p.episodes(seed, s))).encode())
    return h.hexdigest()


def test_n8_registers_exactly_the_two_cells_g5s_row_runs():
    assert len(OLD) == 17 and set(NEW) <= set(tp.PROBLEMS)
    assert sorted(pid for pid, p in tp.PROBLEMS.items() if p.kind == "if") == sorted(NEW)
    for pid, f in zip(NEW, (16, 64), strict=True):
        p = tp.PROBLEMS[pid]
        assert (p.kind, p.cell, p.delay_turns, p.id) == ("if", "S1C0", f, pid)


def test_every_existing_problem_is_byte_identical():
    assert _registry_digest(OLD) == OLD_DIGEST


def test_the_port_generates_what_g5s_fixture_generator_generates_but_one_word(monkeypatch):
    """N8 r2: the re-draw changes one filler word and nothing else. With 2.21's words put back the
    streams hash equal to PR 25's copy; as registered they hash to their own pin."""
    assert [w for w, old in zip(tp.FILLERS_V, FILLERS_2_21, strict=True) if w != old] == ["auk"]
    assert _if_digest() == IF_DIGEST
    monkeypatch.setattr(tp, "FILLERS_V", FILLERS_2_21)
    assert _if_digest() == PR25_DIGEST


def test_an_if_episode_is_the_cue_f_fillers_and_the_labelled_probe():
    for pid in NEW:
        p = tp.PROBLEMS[pid]
        (epoch,) = p.teach_epochs(8000, 1)
        for ep in epoch:
            assert len(ep) == p.delay_turns + 2 and ep[0].text in tp.CUE
            assert all(t.role == "context" and t.label is None for t in ep[:-1])
            assert ep[-1].role == "probe" and ep[-1].label == tp.LABELS[tp.CUE.index(ep[0].text)]


@pytest.mark.parametrize("seed", (0, 8000))
@pytest.mark.parametrize("pid", NEW)
def test_b3_if_holds_on_both_new_ids(pid, seed):
    assert tp.check_b3_if(tp.PROBLEMS[pid], seed) == {
        "ok": True,
        "conditions": {"cue_balanced": True, "fillers_clean": True, "length_f_plus_2": True},
    }


@pytest.mark.parametrize(
    "plant,fails",
    [
        (
            lambda d, seed, stream, item, j: tuple(tp.FILLERS_V[item[0]] for _ in range(d)),
            "cue_balanced",
        ),
        (lambda d, seed, stream, item, j: (tp.CUE[0],) * d, "fillers_clean"),
        (lambda d, seed, stream, item, j: (tp.FILLER,) * (d - 1), "length_f_plus_2"),
    ],
)
def test_b3_if_fires_on_each_planted_defect(monkeypatch, plant, fails):
    monkeypatch.setattr(tp, "filler_draw", plant)
    result = tp.check_b3_if(tp.PROBLEMS["i.S1C0.f16"], 8000)
    assert not result["ok"] and [k for k, v in result["conditions"].items() if not v] == [fails]


def test_b1_the_filler_buckets_are_distinct_and_outside_every_other_family():
    words = (*tp.CUE, *tp.FILLERS_V, *tp.P_WORDS, *tp.Q_WORDS)
    texts = sorted({*tp.CUE, *tp.FILLERS_V, *(tp.probe_text(it) for it in tp.ITEMS_I)})
    result = dc.check_b1(words, texts, dc._others("i"), {**dc.BUCKETS_I, **BUCKETS_V})
    assert result["ok"], result["conditions"]


def test_b1_the_filler_buckets_are_outside_the_compose_cue():
    """N8 r2 (2026-12-22): 2.21's "ash" and 2.19.8's cue word "rum" both encoded to bucket 10
    (PR 105 was built without the compose kind); "auk" takes bucket 46, the last free one."""
    cue = {dc.bucket(w) for w in tp.CQ_CUE.split()}
    assert not {dc.bucket(w) for w in tp.FILLERS_V} & cue
    assert {dc.bucket(w) for w in FILLERS_2_21} & cue == {10}  # the red this fixed, still reachable


@pytest.mark.xfail(
    strict=True,
    reason="'axe' is also the generator's own word for bucket 12 (pg.WORDS, first fit; 'ash' for "
    "10 was, until N8 r2 re-drew it), and PR 105's _family_buckets join is not ported, so the "
    "generator does not see the fillers; lens C, measured 2026-12-21, routed to G2",
)
def test_the_fillers_are_not_generator_words():
    assert not set(tp.FILLERS_V) & set(pg.WORDS)


def test_b11_holds_with_the_new_entries():
    """Reviewer B (12:32Z): check_b11 loops over every registered problem."""
    result = tp.check_b11()
    assert result["ok"] and all(result["floors"][pid] == 8 for pid in NEW)


@pytest.mark.pool
@pytest.mark.parametrize("pid", NEW)
def test_a_vrls_posed_actor_binds_and_learns_an_if_episode(monkeypatch, pid):
    """G5's row poses these ids on the posed path: a marked actor binds on each and learns one F + 2
    turn teach episode."""
    from test_g9_posed_actor import _bind, _teach
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout import posed_problem

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D"}),
        )
        _, _, actor = _bind(brain, problem_id=pid)
        (epoch,) = tp.PROBLEMS[pid].teach_epochs(0, 1)
        _teach(brain, actor, epoch[0])
        assert sum(actor.reader.learner._vrls["taught"]) == 1
