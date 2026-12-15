"""Reds for the G10 pilot runner's READ half (design `g10-pilot-runner-DESIGN-1215.md` 4, 7, 8).

Every row here is planted: no brain, no engine. The real E6.3 and E6.4 steps are OWED, so reds
that need the later steps swap those two for stubs through `read`'s `steps` seam.
"""

from __future__ import annotations

import random
import subprocess

import pytest

from snn_data_lake.instruments import g10_pilot as gp

C = 0.7317  # the planted constant LOOP adds to FROZEN (design 7 A5)


def _seed_rows(seed, loop_of=lambda x: x, solved=True, cpu=0.5, ticks=10, aa=0.0, rev=False):
    """One seed's planted result in `run_seed`'s shape. FROZEN's EXAM cost is seed-dependent;
    LOOP's is `loop_of(frozen)`."""
    rng = random.Random(f"red:{seed}")
    n_gen = gp.fixture_spec()["G"]
    res = {
        "seed": seed,
        "world": 99 + seed,
        "arms": {},
        "loop_reads": [],
        "records": {},
        "void": None,
    }
    for arm in gp.ARMS:
        sittings, decisions, gens = [], [], []
        for g in range(n_gen):
            fr = 5.0 + 3.0 * rng.random()
            pres = loop_of(fr) if arm == "LOOP" else fr
            sittings.append(
                {
                    "role": "exam",
                    "generation": g,
                    "presentations": pres,
                    "solved": solved,
                    "ticks": ticks,
                    "cpu_s": cpu,
                }
            )
            gens.append({"generation": g, "base_ticks": 100, "replay_asked": 5 + g})
            if g < n_gen - 1:
                for role in gp.KEEP_ROLES:
                    sittings.append(
                        {
                            "role": role,
                            "generation": g,
                            "presentations": 4.0,
                            "solved": solved,
                            "ticks": ticks,
                            "cpu_s": cpu,
                        }
                    )
                decisions.append(
                    {
                        "generation": g,
                        "kind": "keep",
                        "cost": {"before": 5.0, "after": 4.9},
                        "solved": {"before": 1, "after": 1},
                        "kept": True,
                    }
                )
                if arm == "LOOP":
                    decisions.append(
                        {
                            "generation": g,
                            "kind": "aa",
                            "cost": {"before": 5.0, "after": 5.0 - aa},
                            "solved": {"before": 1, "after": 1},
                            "kept": aa > 0,
                        }
                    )
        rows = [
            {
                "generation": g,
                "id": (f"{gp.RATE}:up" if g < n_gen - 1 else None),
                "kept": True,
                "weights": [0.5, 0.5 + 0.1 * g],
            }
            for g in range(n_gen)
        ]
        res["arms"][arm] = rows
        res["records"][arm] = {
            "decisions": decisions,
            "forks": [],
            "sittings": sittings,
            "training": [],
            "generations": gens,
        }
    res["loop_reads"] = [
        {"generation": g, "aa": aa, "redraw_reverses": rev} for g in range(n_gen - 1)
    ]
    return res


def _spec(**kw):
    return {**gp.fixture_spec(), "loose": {"B": 1000, "G": 10_000, "teach_ticks": 1}, **kw}


def _stub(status):
    return lambda ctx: (["stub"], status)


def _later(steps=gp.STEPS, crossed=gp.REPORT):
    """The real steps with E6.3 and E6.4 stubbed, so the later steps can be read."""
    swap = {"CROSSED CHECK": _stub(crossed), "LIVENESS": _stub(gp.REPORT)}
    return tuple((n, swap.get(n, f)) for n, f in steps)


@pytest.fixture
def ok(monkeypatch):
    """--priced and --effect accepted without a repo (their own reds use a real git repo)."""
    monkeypatch.setattr(gp, "named_commit", lambda repo, sha, what: True)


def _results(n=8, **kw):
    return [_seed_rows(s, **kw) for s in range(1, n + 1)]


def test_every_line_carries_the_label(ok):
    lines, _ = gp.read(_spec(), _results(), priced="x", effect="y", steps=_later())
    label = f"[{gp.SPECS['cap4r']['label']}] "
    assert lines and all(x.startswith(label) for x in lines)


@pytest.mark.parametrize(
    "loop_of",
    [
        lambda x: x + C,
        lambda x: x + C + random.Random(str(x)).gauss(0, 0.05),
        lambda x: 1.3 * x + C,
    ],
)
def test_no_difference_between_arms_is_printed(ok, loop_of):
    res = _results(loop_of=loop_of)
    text = "\n".join(gp.read(_spec(), res, priced="x", effect="y", steps=_later())[0])
    assert "paired SD LOOP vs FROZEN, presentations" in text
    window = range(1, 3)  # last ceil(3/2) generations
    forbidden = {f"{C:.4f}"}
    loops, frozens = [], []
    for r in res:
        means = {}
        for arm in ("LOOP", "FROZEN"):
            ex = [
                s["presentations"]
                for s in r["records"][arm]["sittings"]
                if s["role"] == "exam" and s["generation"] in window
            ]
            means[arm] = sum(ex) / len(ex)
        loops.append(means["LOOP"])
        frozens.append(means["FROZEN"])
        forbidden |= {
            f"{means['LOOP'] - means['FROZEN']:.4f}",
            f"{means['LOOP']:.4f}",
            f"{means['FROZEN']:.4f}",
        }
    forbidden.add(f"{sum(loops) / len(loops) - sum(frozens) / len(frozens):.4f}")
    forbidden |= {f"{sum(loops) / len(loops):.4f}", f"{sum(frozens) / len(frozens):.4f}"}
    hits = [f for f in forbidden if f in text]
    assert not hits, hits


def test_a_planted_positive_control_fail_stops_at_step_2(ok):
    lines, stop = gp.read(_spec(), _results(solved=False), priced="x", effect="y", steps=_later())
    assert stop == 2
    text = "\n".join(lines)
    for n in range(3, 10):
        assert f"E6.{n} " in text and "NOT OPENED (stop at E6.2)" in text
    assert not any("paired SD" in x for x in lines)


def test_the_real_steps_stop_at_the_owed_crossed_check(ok):
    lines, stop = gp.read(_spec(), _results(), priced="x", effect="y")
    assert stop == 3
    assert any("E6.3 CROSSED CHECK: OWED" in x for x in lines)
    assert any("E6.9 COUNTS: NOT OPENED (stop at E6.3)" in x for x in lines)


def test_price_halts_without_an_affordability_line():
    lines, stop = gp.read(_spec(), _results())
    assert stop == 1 and any("--priced" in x for x in lines)


def test_sd_refuses_without_the_claimed_effect_commit(monkeypatch):
    monkeypatch.setattr(gp, "named_commit", lambda repo, sha, what: True)
    lines, stop = gp.read(_spec(), _results(), priced="x", steps=_later())
    assert stop == 8 and not any("paired SD" in x for x in lines)


def test_a_crossed_check_fail_suppresses_every_exam_sd(ok):
    lines, stop = gp.read(
        _spec(), _results(), priced="x", effect="y", steps=_later(crossed=gp.SUPPRESS)
    )
    assert stop is None
    text = "\n".join(lines)
    assert "SUPPRESSED" in text and "paired SD" not in text and "SELECTION CPU" in text


def test_keep_rates_are_recomputed_under_the_aa_margin(ok):
    # A/A diffs 0.2 give margin 0.2: the logged keep (5.0 -> 4.9, kept at margin 0) is not kept
    lines, _ = gp.read(_spec(), _results(aa=0.2), priced="x", effect="y", steps=_later())
    assert any("margin 0.2000" in x for x in lines)
    assert any("E6.6 KEEP RATES: LOOP: keep rate 0.0000" in x for x in lines)
    lines, _ = gp.read(_spec(), _results(), priced="x", effect="y", steps=_later())
    assert any("E6.6 KEEP RATES: LOOP: keep rate 1.0000" in x for x in lines)
    assert any("QUESTION to A and B: SHAM-SELECT above 0.25" in x for x in lines)


def test_the_aa_margin_exists_before_liveness(ok):
    seen = {}

    def live(ctx):
        seen["margin"] = ctx["margin"]
        return ["stub"], gp.REPORT

    steps = tuple((n, live if n == "LIVENESS" else f) for n, f in _later())
    gp.read(_spec(), _results(aa=0.3), priced="x", effect="y", steps=steps)
    assert seen["margin"] == pytest.approx(0.3)


def test_a_reversal_rate_above_02_is_a_question_not_a_stop(ok):
    lines, stop = gp.read(_spec(), _results(rev=True), priced="x", effect="y", steps=_later())
    assert stop is None and any("QUESTION to A and B: the KEEP count" in x for x in lines)


def test_b_at_its_loose_cap_halts(ok):
    spec = _spec(loose={"B": 10, "G": 10_000, "teach_ticks": 1})
    lines, stop = gp.read(spec, _results(), priced="x", effect="y", steps=_later())
    assert stop == 7 and any("loose cap (rerun" in x for x in lines)


def test_b_and_g_without_their_dated_line_are_owed(ok):
    lines, stop = gp.read(gp.fixture_spec(), _results(), priced="x", effect="y", steps=_later())
    assert stop == 7 and any("E5.12" in x for x in lines)


def test_void_seeds_enter_no_sd_and_are_counted(ok):
    good = _results(n=4)
    void = _seed_rows(5, loop_of=lambda x: x + 1000.0)
    void["void"] = {"arm": "LOOP", "why": "SEED VOID: planted"}
    a = gp.read(_spec(), good, priced="x", effect="y", steps=_later())[0]
    b = gp.read(_spec(), [*good, void], priced="x", effect="y", steps=_later())[0]
    sd = [x for x in a if "paired SD" in x]
    assert sd == [x for x in b if "paired SD" in x]
    assert any("VOID seeds 1" in x for x in b) and any("SEED VOID: planted" in x for x in b)


def test_planted_forgetting_rows_foreign_and_repeated_seeds_refuse(ok):
    bad = _seed_rows(1)
    bad["arms"]["PLANTED-FORGETTING"] = []
    with pytest.raises(gp.PilotRefused, match="not pilot arms"):
        gp.read(_spec(), [bad])
    with pytest.raises(gp.PilotRefused, match="outside the run block"):
        gp.read(_spec(), [_seed_rows(17)])
    with pytest.raises(gp.PilotRefused, match="read twice"):
        gp.read(_spec(), [_seed_rows(1), _seed_rows(1)])


def test_real_rows_refuse_until_e5_and_every_instrument():
    with pytest.raises(gp.PilotRefused, match="every E6 instrument"):
        gp.read(gp.SPECS["cap4r"], [])


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()


def _commit(repo, line):
    p = repo / gp.PREREG
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="ascii") as f:
        f.write(line + "\n")
    _git(repo, "add", "-A")
    return _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", line)


def test_named_commits_must_be_ancestors_that_add_the_line(tmp_path):
    _git(tmp_path, "init", "-q")
    base = _commit(tmp_path, "header")
    priced = _commit(tmp_path, "Dated 2026-12-15: affordability ruled by the coordinator")
    effect = _commit(tmp_path, "14b: the claimed effect is d = 1.0")
    assert gp.named_commit(tmp_path, priced, "priced")
    assert gp.named_commit(tmp_path, effect, "effect")
    with pytest.raises(gp.PilotRefused, match="adds no prereg line"):
        gp.named_commit(tmp_path, base, "priced")
    with pytest.raises(gp.PilotRefused, match="adds no prereg line"):
        gp.named_commit(tmp_path, priced, "effect")
    _git(tmp_path, "checkout", "-q", "-b", "side", base)
    with pytest.raises(gp.PilotRefused, match="not an ancestor"):
        gp.named_commit(tmp_path, effect, "effect")
