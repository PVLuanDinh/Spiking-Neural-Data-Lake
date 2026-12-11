"""Reds for the never-forget judged-read driver (docs/handoff/readout-encoding/never-forget/nf_driver.py.txt; pre-data
NEVER-FORGET-POSED-PREDATA-R0-1211.md frozen at bf3bc75f, section 3 and section 5). The driver is a dev instrument
kept out of src/; it is loaded here by path."""

import copy
import importlib.util
import pathlib
import random

import pytest

from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.readout import taught_problems as tp

_P = pathlib.Path(__file__).resolve().parents[1] / "docs/handoff/readout-encoding/never-forget/nf_driver.py.txt"


def _load():
    from importlib.machinery import SourceFileLoader

    loader = SourceFileLoader("nf_driver", str(_P))
    spec = importlib.util.spec_from_loader("nf_driver", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


nf = _load()


def _teach(u, seed=8000, n=200):
    p = tp.PROBLEMS["ac1d"]
    r, k = tp.Reader(u), 0
    for epoch in p.teach_epochs(seed, 40):
        for ep in epoch:
            r.teach(ep, ep[-1].label)
            k += 1
            if k >= n:
                return u
    return u


@pytest.mark.parametrize("ei", [True, False])
def test_share_one_is_byte_identical_to_parent(ei):
    """s = 1 everywhere reproduces today's stabilizer byte-for-byte on the real learner path."""
    a = tp.canonical_incumbent(8000)
    a.stack = PlasticityRuleStack(n_neurons=len(a.responses), seed=8000, ei=ei)
    b = tp.canonical_incumbent(8000)
    b.stack = nf.ShareWeightedRuleStack(len(b.responses), seed=8000, ei=ei, force_share_one=True)
    _teach(a), _teach(b)
    assert [n.w for n in a.neurons] == [n.w for n in b.neurons]


def test_zero_delta_leaves_row_unchanged():
    """A deposit that adds nothing (d = 0) gets s = 0 on every line: the stabilizers leave the row exactly as it was."""
    st = nf.ShareWeightedRuleStack(3, seed=1)
    rng = random.Random(0)
    act = [rng.random() for _ in range(8)]
    w = st.stabilize(0, [rng.uniform(0.5, 3.0) for _ in range(8)], act)  # first sight: s = 1 (today's)
    before = list(w)
    st2 = copy.deepcopy(st)
    st2._cons = None  # consolidation is unchanged by C2 and pulls toward its own store; isolate the share rule
    assert st2.stabilize(0, list(before), act) == before


def test_f_one_is_identity():
    """f = 1 (no scaling, no trim) leaves every line exactly x, whatever the share."""
    x = [0.3, -1.2, 2.5, 0.0]
    assert nf.ShareWeightedRuleStack._apply(x, list(x), [0.0, 0.4, 0.9, 0.5]) == x


def test_share_formula():
    st = nf.ShareWeightedRuleStack(1, seed=0)
    st._row[0] = [1.0, 2.0, 0.0, -1.0]
    s = st.shares(0, [1.5, 2.0, 0.0, -0.5])
    assert s == [0.5 / 1.5, 0.0, 1.0, 0.5 / 1.5]
    y = [1.5 * 0.9, 2.0 * 0.9, 0.0, -0.5 * 0.9]
    out = nf.ShareWeightedRuleStack._apply([1.5, 2.0, 0.0, -0.5], y, s)
    assert out[1] == 2.0 and out[2] == 0.0
    assert out[0] == pytest.approx(1.5 * (1 - 0.1 * (0.5 / 1.5)))


def test_backstop_refuses_a_losing_event_and_keeps_live_unchanged():
    """Decision 2: an event that changes a saved answer on the copy is refused; the live learner is not touched."""
    seed = 8000
    p1 = tp.PROBLEMS["ac1d"]
    u = nf.learner("ANCHOR-DEF", seed)
    assert nf.teach_to_stable(u, p1, seed, "shared") is not None
    saved = nf.read(u, p1, seed, "validation")[3]
    bs = nf.Backstop(p1, seed, saved)
    snap = [list(n.w) for n in u.neurons]
    ep = next(iter(p1.teach_epochs(seed, 1)))[0]
    flipped = "GREET" if ep[-1].label == "GOAL" else "GOAL"
    v = u
    for _ in range(400):  # hammer one probe with the wrong label until a saved answer would move
        v = bs.teach(v, ep, flipped)
        if bs.refused:
            break
    assert bs.refused >= 1
    assert nf.read(v, p1, seed, "validation")[3] == saved
    assert [list(n.w) for n in u.neurons] == snap  # the original object was never mutated


def test_untaught_answer_counts_as_loss():
    """Frozen section 6: an untaught label is a loss under (i) and (i')."""
    u = tp.canonical_incumbent(8000)
    acc, solved, untaught, _ = nf.read(u, tp.PROBLEMS["ac1d"], 8000, "validation")
    assert not solved and untaught > 0  # a fresh learner answers untaught labels and is not solved


def test_correction_rule_matches_finding_note():
    seed = 8000
    corr = {P2 for P2 in tp.PROBLEMS if P2 != "i.S0C0" and nf.correction_pair(tp.PROBLEMS["i.S0C0"], tp.PROBLEMS[P2], seed)}
    assert corr == {"i.S1C0", "i.S0C1", "i.S1C1", "U", "U_S"}
    assert not any(nf.correction_pair(tp.PROBLEMS["ac1d"], tp.PROBLEMS[P2], seed) for P2 in tp.PROBLEMS if P2 != "ac1d")


def test_anchor_def_loses_on_shared_c2_runs():
    """The finding stays visible through the driver (ANCHOR-DEF, ac1d then c1d, shared labels, seed 8000)."""
    r = nf.pair_run("ANCHOR-DEF", 8000, "ac1d", "c1d", "shared")
    assert r["p1_stable"] and r["p1_lost"]


def _load_reader():
    from importlib.machinery import SourceFileLoader

    p = _P.parent / "nf_read.py.txt"
    loader = SourceFileLoader("nf_read", str(p))
    spec = importlib.util.spec_from_loader("nf_read", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


def _pair(P1, P2, cond, lost=False, flost=False, fstart=True, p2=None, corr=False, refused=None, gain=0.5):
    return {"P1": P1, "P2": P2, "cond": cond, "p1_stable": True, "correction": corr, "p1_lost": lost,
            "p1f_lost": flost, "p1f_start": fstart, "p2_stable_at": p2, "refused": refused,
            "p2_acc_start": 0.5, "p2_acc_end": 0.5 + gain,
            "bs_events": None if refused is None else 100, "band_breach": False, "events": 100}


def _arm(pairs, shams_lost=False):
    return {"p1_set": ["ac1d"], "fresh": {"shared": {"i.S0C0": 5}, "new": {"i.S0C0": 5}}, "pairs": pairs,
            "shams": [{"p1_lost": shams_lost}], "sham_events": 100}


def test_reader_bars_bound_and_wording_on_synthetic_rows():
    """Reader red on SYNTHETIC rows (no real data): seed bound 1 - 0.05**(1/S); (ii) counts only P2s ANCHOR-NONE
    learns; a backstop-OFF loss switches the wording; correction pairs never count; restricted rows are refused."""
    rd = _load_reader()
    seeds = {}
    for s in range(24):
        good = [_pair("ac1d", "i.S0C0", c, p2=10, refused=2) for c in ("shared", "new")]
        good.append(_pair("ac1d", "U", "shared", lost=True, corr=True, refused=0))
        seeds[s] = {"C2-BS": _arm(good), "C2-OFF": _arm([_pair("ac1d", "i.S0C0", "shared", lost=(s == 0), p2=10)]),
                    "ANCHOR-NONE": _arm([_pair("ac1d", "i.S0C0", c, p2=5) for c in ("shared", "new")])}
    r = rd.read(seeds)
    b = r["arms"]["C2-BS"]["bars"]
    assert b["i_shared"]["holds"] and b["i_shared"]["seeds"] == 24
    assert b["i_shared"]["bound95"] == pytest.approx(1 - 0.05 ** (1 / 24), abs=1e-6)
    assert b["ii_shared"]["holds"] and b["ii_shared"]["opportunities"] == 24
    assert b["ii'_shared"]["holds"]
    assert r["arms"]["C2-BS"]["reports"]["correction_pairs"]["shared"] == {"n": 24, "p1_moved": 24}
    assert r["arms"]["C2-BS"]["reports"]["p2_ratio_median"] == 2.0
    v = r["verdict"]["C2-BS"]
    assert v["system_claim_passes"] and not v["mechanism_off_passes"]
    assert v["wording"].startswith("zero loss held by the backstop")
    seeds[3]["C2-BS"]["pairs"][0]["p2_stable_at"] = None
    assert not rd.read(seeds)["arms"]["C2-BS"]["bars"]["ii_shared"]["holds"]
    few = {s: seeds[s] for s in range(5)}  # 5 opportunities < 8 -> NOT MEASURABLE, cannot pass
    v5 = rd.read(few)["verdict"]["C2-BS"]
    assert not v5["system_claim_passes"] and v5["ii_not_measurable"] == ["shared", "new"]
    assert v5["wording"].startswith("kept P1, learning not shown")


def test_planted_all_refusing_backstop_fails_ii():
    """Amendment 1 item 8 (real learner, seed 8000, ac1d <-> i.S0C0, both conditions): a backstop that refuses every
    P2 event must fail (ii'), and (ii) must read NOT MEASURABLE or fail."""
    rd = _load_reader()
    rows = {"PLANT-REFUSE-ALL": [], "ANCHOR-NONE": []}
    for arm in rows:
        for P1, P2 in (("ac1d", "i.S0C0"), ("i.S0C0", "ac1d")):
            for c in ("shared", "new"):
                rows[arm].append(nf.pair_run(arm, 8000, P1, P2, c))
    plant = rows["PLANT-REFUSE-ALL"]
    assert all(r["refused"] == r["bs_events"] == r["events"] for r in plant)
    assert all(r["p2_acc_end"] == r["p2_acc_start"] for r in plant)
    fresh = {c: {"ac1d": 5, "i.S0C0": 5} for c in ("shared", "new")}
    arm = lambda rs: {"p1_set": ["ac1d", "i.S0C0"], "fresh": fresh, "pairs": rs, "shams": [], "sham_events": 0}
    seeds = {s: {"PLANT-REFUSE-ALL": arm(plant), "ANCHOR-NONE": arm(rows["ANCHOR-NONE"])} for s in range(8)}
    b = rd.read(seeds)["arms"]["PLANT-REFUSE-ALL"]["bars"]
    # dated line 3: on seed 8000, i.S0C0 -> ac1d shared starts solved in both arms -> excluded
    assert b["ii'_shared"]["excluded_count"] == 8
    for c in ("shared", "new"):
        t = b[f"ii'_{c}"]
        assert not t["holds"]
        if t["differing"] >= 5 and t["pairs"] >= 8:
            assert t["p"] <= 0.05  # FAIL, not merely NOT MEASURABLE
        else:
            assert t["not_measurable"]
        assert b[f"ii_{c}"]["not_measurable"] or not b[f"ii_{c}"]["holds"]


def test_sign_test_shifted_form():
    """Amendment 1 dated line 2 (A's shifted form; supersedes the band-drop line of 08d8b762)."""
    rd = _load_reader()
    r = rd.sign_test([-0.2] * 10 + [0.0] * 2)
    assert (r["differing"], r["worse_than_margin"], r["p_exact"]) == (12, 10, "79/4096") and not r["holds"]
    r = rd.sign_test([-0.2] * 5)
    assert (r["differing"], r["worse_than_margin"], r["p_exact"]) == (5, 5, "1/32") and not r["holds"]
    r = rd.sign_test([-0.2] * 5 + [0.0] * 10)  # the known dilution case: does not fail, kept visible
    assert r["holds"] and r["d_below_zero"] == 5
    r = rd.sign_test([-0.1] * 3 + [0.5])  # exact tie at d' = 0 drops out (no float compare): m = 1, k = 0
    assert (r["differing"], r["worse_than_margin"]) == (1, 0)


def test_ii_prime_exclusion_both_arms_only():
    """Dated line 3: a pair solved at P2 start in BOTH arms is excluded; solved in only one arm is kept and listed;
    fewer than 8 pairs or m < 5 -> NOT MEASURABLE."""
    rd = _load_reader()

    def p(start, end, P2="i.S0C0"):
        r = _pair("ac1d", P2, "shared", p2=10)
        r["p2_acc_start"], r["p2_acc_end"] = start, end
        return r

    seeds = {}
    for s in range(10):
        cand = [p(1.0, 1.0), p(1.0, 1.0, "aii"), p(0.5, 0.5, "U")]
        none = [p(1.0, 1.0), p(0.5, 1.0, "aii"), p(0.5, 1.0, "U")]
        seeds[s] = {"C2-BS": _arm(cand), "ANCHOR-NONE": _arm(none)}
    t = rd.read(seeds)["arms"]["C2-BS"]["bars"]["ii'_shared"]
    assert t["excluded_count"] == 10 and all(e[2] == "i.S0C0" for e in t["excluded_both_solved"])
    assert len(t["kept_one_arm_solved"]) == 10 and t["pairs"] == 20
    assert t["differing"] == 20 and not t["holds"] and not t["not_measurable"]  # 20 of 20 worse by > 0.1
    few = rd.read({s: seeds[s] for s in range(3)})["arms"]["C2-BS"]["bars"]["ii'_shared"]
    assert few["pairs"] == 6 and few["not_measurable"] and not few["holds"]
