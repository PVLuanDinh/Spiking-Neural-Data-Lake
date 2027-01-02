"""c1dw, the wide C1-d (design g10-large-item-kind-DESIGN-1221.md r1): a G4-dev kind with 256 / 512
teach items per id, for the O2 earned-credit gate. Reds for the r1 build: texts, B1 against itself,
ranks, B2(b) additivity on every combo, the float LP on the 768-text union, the nested partition,
sizes, label, DEV_PROBLEMS kept out of PROBLEMS, and the solo-home refusal at teach admission
(grower, binder) and at the sealed scorer."""

from fractions import Fraction
from types import SimpleNamespace

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp

T64, T128 = tp.DEV_PROBLEMS["c1dw.t64"], tp.DEV_PROBLEMS["c1dw.t128"]
ITEMS = tp.combo_items(tp.C1DW_COMBOS)
TEXTS = [tp.combo_text(tp.C1DW, it) for it in ITEMS]
WORDS = tuple(w for slot, _ in tp.C1DW_SLOTS for w in tp.C1DW_WORDS[slot])


def _derive_words():
    """The r1 word rule, re-derived (sec 3, fold 9, and the Q-interval rule beside C1DW_WORDS)."""
    out, used, k, cur = {}, set(), 0, []
    for w in pg.WORDS:
        if k == len(tp.C1DW_SLOTS):
            break
        b = pg.bucket(w)
        if b < pg.MIN_BUCKET or b in used or dc.firewall_kind(w) != "reject":
            continue
        name, size = tp.C1DW_SLOTS[k]
        if name == "Q":
            lo, hi = sorted(pg.bucket(x) for x in out["P"])
            pair = [b, *(pg.bucket(x) for x in cur)]
            if lo < b < hi or (len(pair) == 2 and any(min(pair) < x < max(pair) for x in (lo, hi))):
                continue
        used.add(b)
        cur.append(w)
        if len(cur) == size:
            out[name], cur, k = tuple(cur), [], k + 1
    return out


def test_words_follow_the_pinned_rule():
    assert _derive_words() == tp.C1DW_WORDS


def test_768_distinct_texts_b1_clean_against_themselves():
    assert len(TEXTS) == 768 == len(set(TEXTS))
    r = dc.check_b1(WORDS, TEXTS)
    assert r["ok"], {k: v for k, v in r["conditions"].items() if not v}
    assert len(set(r["buckets"].values())) == 23


def test_ranks_by_position_p4_q3_r1_2_r2_1_r3_0():
    for item in ITEMS[:: len(ITEMS) // 12]:
        r = dc.ranks(tp.combo_text(tp.C1DW, item))
        for slot, k, rank in zip(("P", "Q", "R1", "R2", "R3"), item, (4, 3, 2, 1, 0), strict=True):
            assert r[pg.bucket(tp.C1DW_WORDS[slot][k])] == rank
        assert r[0] == 5  # the filler, bucket 0 at rank 5


def test_b2b_additive_on_every_combo():
    devs = [
        dc.additivity(lambda p, q, c=c: tp.combo_text(tp.C1DW, (p, q, *c))) for c in tp.C1DW_COMBOS
    ]
    assert len(devs) == 192
    assert all(d[0] == 0 for d in devs) and all(d[2] for d in devs)
    assert max(d[1] for d in devs) <= dc.ADDITIVITY_TOL


def test_union_float_lp_infeasible():
    """The frozen readout's CAPACITY on the 768 texts, measured in float (D2's form, cp1 #20)."""
    pairs = [(t, tp.combo_label(tp.C1DW, it)) for t, it in zip(TEXTS, ITEMS, strict=True)]
    assert dc.float_separability_lp(pairs) == "infeasible"


def _four_corner_farkas(texts, xs):
    """The certificate's own exact check (Fraction, one-hot (synapse, rank) lift) of ONE multiplier:
    1 on each of four texts against the other label. It cancels iff the label-0 pair and the label-1
    pair hold the same (synapse, rank) pairs, so it holds for any PSP kernel and any read time."""
    keys = [cc.lift_keys(dc.ranks(t)) for t in texts]
    return cc.check_farkas(keys, xs, {(k, 1 - y): Fraction(1) for k, y in enumerate(xs)})


def _corner_texts(words, c):
    return [
        " ".join(
            (
                words["P"][p],
                words["Q"][q],
                *(words[s][k] for s, k in zip(("R1", "R2", "R3"), c, strict=True)),
            )
        )
        for p, q in tp.PQ
    ]


def test_exact_farkas_witness_on_every_combo():
    """CAPACITY for the frozen rank code, exactly (design sec 10). Every c1dw split is a set of
    whole combos, so one combo's witness (0 elsewhere) certifies every split, id and seed."""
    xor = [p ^ q for p, q in tp.PQ]
    for c in tp.C1DW_COMBOS:
        assert _corner_texts(tp.C1DW_WORDS, c) == [
            tp.combo_text(tp.C1DW, (*pq, *c)) for pq in tp.PQ
        ]
        assert _four_corner_farkas(_corner_texts(tp.C1DW_WORDS, c), xor), c
    for prob in (T64, T128):
        for split in ("teach", "validation", "future"):
            items = prob.items(8000, split)
            assert {(*pq, *it[2:]) for it in items for pq in tp.PQ} == set(items)


def test_exact_farkas_reds():
    """The check can fail: a separable label (p alone), and the plain first-fit words the Q-interval
    clause rejects (P ace act, Q add age: buckets 50, 36 and 11, 42 interleave)."""
    good = _corner_texts(tp.C1DW_WORDS, (0, 0, 0))
    assert not _four_corner_farkas(good, [p for p, _ in tp.PQ])
    keys = [cc.lift_keys(dc.ranks(t)) for t in good]
    assert cc.farkas_witness(keys, [p for p, _ in tp.PQ], 2) is None
    plain = {**tp.C1DW_WORDS, "P": ("ace", "act"), "Q": ("add", "age")}
    assert not _four_corner_farkas(_corner_texts(plain, (0, 0, 0)), [p ^ q for p, q in tp.PQ])


def test_exact_ranks_are_the_canonical_learners():
    """The certified code is the one the taught reader reads (52 lines), not a second copy."""
    learner = tp.canonical_incumbent(8000)
    assert cc.item_ranks(learner, TEXTS) == [tuple(dc.ranks(t)) for t in TEXTS]


def test_label_is_p_xor_q():
    for item in ITEMS:
        assert tp.combo_label(tp.C1DW, item) == tp.LABELS[item[0] ^ item[1]]


@pytest.mark.parametrize("seed", [8000, 9001, 12345])
def test_partition_nested_sizes_and_coverage(seed):
    a, _ = tp.c1dw_partition(seed, 64)
    b, _ = tp.c1dw_partition(seed, 128)
    for split in ("validation", "future", "future_d"):
        assert a[split] == b[split]
    assert b["teach"][:64] == a["teach"]
    every = [c for part in b.values() for c in part]
    assert len(every) == len(set(every)) == 16 + 24 + 24 + 128
    for k, n in enumerate((8, 8, 3)):
        assert {c[k] for c in a["teach"]} == set(range(n))
    assert len(T64.items(seed, "teach")) == 256 and len(T128.items(seed, "teach")) == 512
    assert T64.n_union_codes() == T128.n_union_codes() == 768


def test_one_quarter_cell_fixes_the_label():
    teach = T128.items(8000, "teach")
    for pq in tp.PQ:
        cell = [it for it in teach if it[:2] == pq]
        assert len(cell) * 4 == len(teach)
        assert len({tp.combo_label(tp.C1DW, it) for it in cell}) == 1


def test_dev_ids_are_not_registered():
    assert not set(tp.DEV_PROBLEMS) & set(tp.PROBLEMS)
    assert len(tp.PROBLEMS) == 23 and tp.resolve("c1dw.t64") is T64
    assert tp.resolve("c1d") is tp.PROBLEMS["c1d"]
    assert not {"c1dw"} & set(tp.CAP_SCOREABLE)
    with pytest.raises(KeyError):
        tp.growth_problem("c1dw.t64")


# ---- solo home (r1 fold 2) ----------------------------------------------------------------
def test_solo_home_rule():
    assert tp.solo_home([], "c1dw.t64") is None
    assert tp.solo_home(["c1dw.t64"], "c1dw.t64") is None
    assert "SOLO_HOME" in tp.solo_home(["ii.xor"], "c1dw.t64")
    assert "SOLO_HOME" in tp.solo_home(["c1dw.t64"], "ii.xor")
    assert "SOLO_HOME" in tp.solo_home(["c1dw.t64"], "c1dw.t128")
    assert tp.solo_home(["ii.xor", "percept"], "ii.twin") is None


class _Past(Exception):
    """Raised by the fake grower's live-home check: the call got past the solo-home guard."""


def _grower(held):
    from snn_data_lake.growth.grower import Grower

    fake = SimpleNamespace(
        percept=object(),
        ledger=SimpleNamespace(problem_ids=lambda: list(held), mixed_terms=dict),
        problems={"percept": object()},
    )
    fake._refuse_live_home = lambda: (_ for _ in ()).throw(_Past())
    fake.solo_refusal = lambda *args: Grower.solo_refusal(fake, *args)
    owner = SimpleNamespace(grower=fake)
    return lambda pid: Grower.pose_taught(
        fake,
        owner,
        SimpleNamespace(id=pid),
        factory={},
        teach_schedule=None,
        projections={},
        unit_arm="RSTDP_BRAIN",
        k=1,
    )


def test_grower_refuses_c1dw_beside_another_problem_each_way():
    from snn_data_lake.growth.grower import AdmissionRefused

    with pytest.raises(AdmissionRefused, match="SOLO_HOME"):
        _grower(["ii.xor"])("c1dw.t64")
    with pytest.raises(AdmissionRefused, match="SOLO_HOME"):
        _grower(["c1dw.t128"])("ii.xor")
    with pytest.raises(_Past):  # alone on its home (beside the percept grower) it passes the guard
        _grower([])("c1dw.t64")
    with pytest.raises(_Past):
        _grower(["ii.xor"])("ii.twin")


def test_binder_refuses_c1dw_beside_another_problem_each_way():
    from snn_data_lake.instruments.g10_engine_binder import BinderRefused, EngineBinder

    def ids(used, problems):
        fake = SimpleNamespace(_problems={"train": lambda g: problems}, _used=dict(used))
        return EngineBinder._ids(fake, "train", 0)

    with pytest.raises(BinderRefused, match="SOLO_HOME"):
        ids({"ii.xor": ("train", 0)}, ["c1dw.t64"])
    with pytest.raises(BinderRefused, match="SOLO_HOME"):
        ids({"c1dw.t64": ("train", 0)}, ["ii.xor"])
    assert ids({}, ["c1dw.t64"]) == ["c1dw.t64"]


def test_sealed_scorer_never_scores_c1dw(tmp_path):
    """r1 fold 1 / Q4 (lens A fold 1): G4-dev only. `sealed_exam.serve` itself refuses a c1dw job as
    Unsealed before any row is written (explicit DEV_PROBLEMS refusal, so a later switch of serve to
    `tp.resolve` still cannot score it); pg.resolve knows no c1dw id either."""
    import io
    import json

    from snn_data_lake.instruments import sealed_exam as se

    store, home = tmp_path / "store", tmp_path / "home"
    home.mkdir()
    for pid in ("c1dw.t64", "c1dw.t128"):
        job = {"tag": "t", "problem": pid, "seed": 9000, "split": "future", "cap": 10**6}
        with pytest.raises(se.Unsealed, match="G4-dev"):
            se.serve(store, home, io.StringIO(json.dumps(job) + "\n"), io.StringIO())
        assert se.read_scores(store) == []
    with pytest.raises((pg.Refused, KeyError)):
        pg.resolve("c1dw.t64")
