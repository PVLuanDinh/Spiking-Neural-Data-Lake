"""Reds for the G10 pilot runner's READ half (design `g10-pilot-runner-DESIGN-1215.md` 4, 7, 8).

Every row here is planted: no brain, no engine. The real E6.3, E6.4 and E6.7 (G) steps are OWED, so
reds that need the later steps swap them for stubs through `read`'s `steps` seam.
"""

from __future__ import annotations

import inspect
import random
import statistics
import subprocess

import pytest

from snn_data_lake.instruments import g10_pilot as gp

C = 0.7317  # the planted constant LOOP adds to FROZEN (design 7 A5)
KEEP = {"cost": (5.0, 4.9), "solved": (1, 1)}  # a logged keep: kept at margin 0


def _seed_rows(
    seed,
    loop_of=lambda x: x,
    solved=True,
    loop_solved=None,
    cpu=0.5,
    ticks=10,
    aa=0.0,
    rev=False,
    keep=None,
):
    """One seed's planted result in `run_seed`'s shape. FROZEN's EXAM cost is drawn ONCE per
    (seed, generation); LOOP's is `loop_of` of that same value, so LOOP - FROZEN is exactly what
    is planted. `loop_solved(g)` plants LOOP's EXAM solved flag; `keep[arm]` each arm's keeps."""
    rng = random.Random(f"red:{seed}")
    n_gen = gp.fixture_spec()["G"]
    frozen = [5.0 + 3.0 * rng.random() for _ in range(n_gen)]
    res = {"seed": seed, "world": 99 + seed, "arms": {}, "loop_reads": [], "records": {}}
    res["void"] = None
    for arm in gp.ARMS:
        sittings, decisions = [], []
        k = (keep or {}).get(arm, KEEP)
        loop = arm == "LOOP"
        for g in range(n_gen):
            sittings.append(
                {
                    "role": "exam",
                    "generation": g,
                    "presentations": loop_of(frozen[g]) if loop else frozen[g],
                    "solved": loop_solved(g) if loop and loop_solved else solved,
                    "ticks": ticks,
                    "cpu_s": cpu,
                    "units_admitted": 1,
                }
            )
            if g == n_gen - 1:
                continue
            for role in gp.KEEP_ROLES:
                sittings.append(
                    {
                        "role": role,
                        "generation": g,
                        "presentations": 4.0,
                        "solved": solved,
                        "ticks": ticks,
                        "cpu_s": cpu,
                        "units_admitted": 1,
                    }
                )
            decisions.append(
                {
                    "generation": g,
                    "kind": "keep",
                    "cost": dict(zip(("before", "after"), k["cost"], strict=True)),
                    "solved": dict(zip(("before", "after"), k["solved"], strict=True)),
                    "kept": True,
                }
            )
            if loop:
                decisions.append(
                    {
                        "generation": g,
                        "kind": "aa",
                        "cost": {"before": 5.0, "after": 5.0 - aa},
                        "solved": {"before": 1, "after": 1},
                        "kept": aa > 0,
                    }
                )
        res["arms"][arm] = [
            {
                "generation": g,
                "id": (f"{gp.RATE}:up" if g < n_gen - 1 else None),
                "kept": True,
                "weights": [0.5, 0.5 + 0.1 * g],
            }
            for g in range(n_gen)
        ]
        res["records"][arm] = {
            "decisions": decisions,
            "forks": [],
            "sittings": sittings,
            "training": [],
        }
    res["loop_reads"] = [
        {"generation": g, "aa": aa, "redraw_reverses": rev} for g in range(n_gen - 1)
    ]
    return res


def _spec(**kw):
    return {**gp.fixture_spec(), "loose": {"B": 1000, "G": 10_000, "teach_ticks": 1}, **kw}


def _stub(status):
    return lambda ctx: (["stub"], status)


def _b_read(ctx):
    """E6.7 stubbed as read: B = the loose cap's 1000 ticks, G not read."""
    ctx["B"] = 1000
    return ["stub"], gp.REPORT


def _later(crossed=gp.REPORT):
    """The real steps with E6.3, E6.4 and E6.7 stubbed, so the later steps can be read."""
    swap = {
        "CROSSED CHECK": _stub(crossed),
        "LIVENESS": _stub(gp.REPORT),
        "B and G": _b_read,
    }
    return tuple((n, swap.get(n, f)) for n, f in gp.STEPS)


@pytest.fixture
def ok(monkeypatch):
    """--priced and --effect accepted without a repo (their own reds use a real git repo)."""
    monkeypatch.setattr(gp, "named_commit", lambda repo, sha, what: True)


def _results(n=8, **kw):
    return [_seed_rows(s, **kw) for s in range(1, n + 1)]


def _read(results, spec=None, steps=None):
    return gp.read(spec or _spec(), results, priced="x", effect="y", steps=steps or _later())


def test_every_line_carries_the_label(ok):
    lines, _ = _read(_results())
    label = f"[{gp.SPECS['cap4r']['label']}] "
    assert lines and all(x.startswith(label) for x in lines)


def _noise(x):
    return random.Random(str(x)).gauss(0, 0.05)


def _alternate(g):
    return g % 2 == 0


@pytest.mark.parametrize(
    "loop_of",
    [lambda x: x + C, lambda x: x + C + _noise(x), lambda x: 1.3 * x + C],
)
def test_no_difference_between_arms_is_printed(ok, loop_of):
    res = _results(loop_of=loop_of, loop_solved=_alternate, cpu=0.37)
    text = "\n".join(_read(res)[0])
    assert "paired SD LOOP vs FROZEN, presentations" in text
    window = range(1, 3)  # the last ceil(3/2) generations
    means = {}
    for r in res:
        for arm in ("LOOP", "FROZEN"):
            ex = [
                s
                for s in r["records"][arm]["sittings"]
                if s["role"] == "exam" and s["generation"] in window
            ]
            p = sum(s["presentations"] for s in ex) / len(ex)
            v = sum(bool(s["solved"]) for s in ex) / len(ex)
            means.setdefault(arm, []).append((p, v))
    values = {C}
    for k in (0, 1):  # presentations, solved rate
        lo = [m[k] for m in means["LOOP"]]
        fr = [m[k] for m in means["FROZEN"]]
        values |= {*lo, *fr, *(a - b for a, b in zip(lo, fr, strict=True))}
        values |= {sum(lo) / len(lo), sum(fr) / len(fr), (sum(lo) - sum(fr)) / len(lo)}
        values.add(sum(lo) - sum(fr))  # the summed difference
    forbidden = {f"{v:.{d}f}" for v in values for d in (2, 3, 4) if abs(v) not in (0.0, 1.0)}
    forbidden.add(f"{C:.1f}")  # the mean difference at one place: no "0.7" anywhere
    hits = sorted(f for f in forbidden if f in text)
    assert not hits, hits


def test_the_constant_plant_has_paired_sd_zero(ok):
    text = "\n".join(_read(_results(loop_of=lambda x: x + C))[0])
    assert "paired SD LOOP vs FROZEN, presentations: 0.0000" in text


def test_the_sd_helper_matches_statistics_and_takes_no_mean():
    rng = random.Random("sd")
    a = [(rng.random(), rng.random()) for _ in range(9)]
    b = [(rng.random(), rng.random()) for _ in range(9)]
    da, db = [x - y for x, y in a], [x - y for x, y in b]
    sa, sb_, corr = gp._paired_sd_corr(a, b)
    assert sa == pytest.approx(statistics.stdev(da))
    assert sb_ == pytest.approx(statistics.stdev(db))
    assert corr == pytest.approx(statistics.correlation(da, db))
    for fn in (gp._paired_sd_corr, gp._sd, gp._pair_sum):
        body = inspect.getsource(fn).split('"""')[-1]
        assert "/ len(" not in body and "mean" not in body, fn.__name__


def test_the_q90_is_the_ceiling_rank():
    assert gp._q90(list(range(1, 11))) == 9
    assert gp._q90([5, 1, 3]) == 5


def test_a_planted_positive_control_fail_stops_at_step_2(ok):
    lines, stop = _read(_results(solved=False))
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


def test_price_keeps_aa_and_redraw_cpu_apart(ok):
    res = _results()
    for r in res:
        r["records"]["LOOP"]["sittings"].append(
            {"role": "aa-before", "generation": 0, "solved": True, "ticks": 1, "cpu_s": 7.0}
        )
    lines = _read(res)[0]
    assert any("A/A, redraw and live sittings (apart): g0 7.000" in x for x in lines)
    assert any(
        "LOOP: examinee CPU s per seed by generation, EXAM and KEEP sittings: g0 1.500" in x
        for x in lines
    )


def test_sd_refuses_without_the_claimed_effect_commit(ok):
    lines, stop = gp.read(_spec(), _results(), priced="x", steps=_later())
    assert stop == 8 and not any("paired SD" in x for x in lines)


def test_a_crossed_check_fail_suppresses_every_exam_sd(ok):
    lines, stop = _read(_results(), steps=_later(crossed=gp.SUPPRESS))
    assert stop is None
    text = "\n".join(lines)
    assert "SUPPRESSED" in text and "paired SD" not in text and "KEEP sittings" in text


def test_the_sd_window_is_the_last_half(ok):
    # LOOP differs from FROZEN only in generation 0, outside the window: the paired SD reads 0
    res = _results()
    for r in res:
        for s in r["records"]["LOOP"]["sittings"]:
            if s["role"] == "exam" and s["generation"] == 0:
                s["presentations"] += r["seed"]
    text = "\n".join(_read(res)[0])
    assert "paired SD LOOP vs FROZEN, presentations: 0.0000" in text


def _rate(lines, name):
    got = [x for x in lines if f"E6.6 KEEP RATES: {name}: keep rate" in x]
    assert len(got) == 1, got
    return float(got[0].split("keep rate ")[1].split()[0])


def test_keep_rates_are_recomputed_under_the_aa_margin(ok):
    lines, _ = _read(_results(aa=0.2))  # margin 0.2: the logged keep (5.0 -> 4.9) is not kept
    assert any("margin 0.2000" in x for x in lines)
    assert _rate(lines, "LOOP") == 0.0
    assert _rate(_read(_results())[0], "LOOP") == 1.0


def test_a_keep_with_fewer_solved_is_not_kept(ok):
    keep = {"LOOP": {"cost": (5.0, 4.0), "solved": (2, 1)}}
    assert _rate(_read(_results(keep=keep))[0], "LOOP") == 0.0


def test_the_r11_triggers(ok):
    never = {"cost": (5.0, 5.0), "solved": (1, 1)}
    text = "\n".join(_read(_results(keep={"SHAM-SELECT": never, "LOOP": never}))[0])
    assert "QUESTION to A and B: SHAM-RANDOM shadow above 0.25" in text
    assert "SHAM-SELECT above" not in text
    assert "LOOP keep rate below 0.05" in text
    assert "A/A above" not in text
    # every A/A pair ties (margin 0); one seed's A/A row logs a lower cost: 1 of 16 kept, under 0.10
    res = _results()
    res[0]["records"]["LOOP"]["decisions"][1]["cost"]["after"] = 4.0
    assert "A/A above" not in "\n".join(_read(res)[0])
    for r in res[:2]:  # 2 of 16 = 0.125, above 0.10
        r["records"]["LOOP"]["decisions"][1]["cost"]["after"] = 4.0
    assert "QUESTION to A and B: A/A above 0.1" in "\n".join(_read(res)[0])


def test_the_aa_margin_exists_before_liveness(ok):
    seen = {}

    def live(ctx):
        seen["margin"] = ctx["margin"]
        return ["stub"], gp.REPORT

    steps = tuple((n, live if n == "LIVENESS" else f) for n, f in _later())
    _read(_results(aa=0.3), steps=steps)
    assert seen["margin"] == pytest.approx(0.3)


def test_a_reversal_rate_above_02_is_a_question_not_a_stop(ok):
    lines, stop = _read(_results(rev=True))
    assert stop is None and any("QUESTION to A and B: the KEEP count" in x for x in lines)


def test_no_aa_rows_is_owed_not_a_halt(ok):
    res = _results()
    for r in res:
        r["loop_reads"] = []
    lines, stop = _read(res)
    assert stop == 5 and any("E6.5 A/A MARGIN, K: OWED" in x for x in lines)


def _real_bg():
    return tuple((n, gp.step_bg if n == "B and G" else f) for n, f in _later())


def test_b_at_its_loose_cap_halts_and_g_is_owed(ok):
    tight = _spec(loose={"B": 10, "G": 10_000, "teach_ticks": 1})
    lines, stop = _read(_results(), spec=tight, steps=_real_bg())
    assert stop == 7 and any("B at its loose cap" in x for x in lines)
    lines, stop = _read(_results(), steps=_real_bg())
    assert stop == 7 and any("E6.7 B and G: OWED" in x for x in lines)
    assert any("B 10 ticks" in x for x in lines)


def test_b_counts_unsolved_at_the_loose_cap(ok):
    res = _results()
    for r in res:  # 2 of 14 FROZEN+LOOP sittings unsolved per seed: above 0.10, at the loose cap;
        for s in r["records"]["FROZEN"]["sittings"]:  # the positive control still passes (26 of 28)
            if s["role"] == "exam" and s["generation"] < 2:
                s["solved"] = False
    lines, stop = _read(res, steps=_real_bg())
    assert stop == 7 and any("B at its loose cap" in x for x in lines)


def test_b_and_g_without_their_dated_line_are_owed():
    lines, status = gp.step_bg({"spec": gp.fixture_spec(), "seeds": []})
    assert status == gp.OWED and "E5.12" in lines[0]


def test_void_seeds_enter_no_sd_or_price_and_are_counted(ok):
    good = _results(n=4)
    void = _seed_rows(5, loop_of=lambda x: x + 1000.0, cpu=99.0)
    void["void"] = {"arm": "LOOP", "why": "SEED VOID: planted"}
    a = _read(good)[0]
    b = _read([*good, void])[0]
    for key in ("paired SD", "E6.1 PRICE"):
        assert [x for x in a if key in x] == [x for x in b if key in x], key
    assert any("VOID seeds 1" in x for x in b) and any("SEED VOID: planted" in x for x in b)


def _no_carry(res):
    res["arms"], res["records"], res["loop_reads"] = {}, {}, []
    res["outcome"] = {"arm": "FROZEN", "what": gp.NO_CARRY, "why": "NO CARRY SUBSTRATE: planted"}
    return res


def test_red_a_no_carry_seed_leaves_every_keep_contrast_with_its_denominator(ok):
    good = _results(n=4)
    a = _read(good)[0]
    b, stop = _read([*good, _no_carry(_seed_rows(5, loop_of=lambda x: x + 1000.0, cpu=99.0))])
    assert stop is None
    for key in ("paired SD", "keep rate", "E6.1 PRICE"):
        assert [x for x in a if key in x] == [x for x in b if key in x], key
    assert any("NO CARRY SUBSTRATE: 1 of 5 run seeds" in x for x in b)
    assert not any("VOID seed 5" in x for x in b)


def test_red_no_carry_on_2_of_the_first_4_run_seeds_blocks_the_stream(ok):
    rs = _results()
    _no_carry(rs[1])
    assert _read(rs)[1] is None  # 1 of the first 4: read on
    _no_carry(rs[4])
    assert _read(rs)[1] is None  # the second is seed 5, outside the first 4
    _no_carry(rs[3])
    lines, stop = _read(rs[::-1])  # the first 4 are the run block's, whatever the order handed in
    assert stop == gp.BLOCKED and any("BLOCKED (returns to A and B)" in x for x in lines)
    assert any("E6.1 PRICE: NOT OPENED (stop at BLOCKED)" in x for x in lines)
    rs = _results()
    _no_carry(rs[1]), _no_carry(rs[4])  # seed 3 not handed in: seed 5 never takes its place
    with pytest.raises(gp.PilotRefused, match="NOT READABLE: a seed past the first 4"):
        _read([r for r in rs if r["seed"] != 3])


def test_red_a_reserve_seed_never_stands_in_for_a_no_carry_seed(ok):
    rs = _results(n=4)
    _no_carry(rs[1])
    with pytest.raises(gp.PilotRefused, match="reserve seed never stands in"):
        _read([*rs, _seed_rows(17)])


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
    head = ["git", "-C", str(repo), "rev-parse", "HEAD"]
    return subprocess.run(head, capture_output=True, text=True).stdout.strip()


def _commit(repo, line, replace=None):
    p = repo / gp.PREREG
    p.parent.mkdir(parents=True, exist_ok=True)
    text = p.read_text(encoding="ascii") if p.exists() else ""
    text = text.replace(replace, "") if replace else text + line + "\n"
    p.write_text(text, encoding="ascii")
    _git(repo, "add", "-A")
    return _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")


PRICED = "AFFORDABILITY RULING (dated 2026-12-15): AFFORDABLE as priced"
EFFECT = (
    "| 14b CLAIMED EFFECT, presentations (dated 2026-12-15) | d = 1.0 |\n"
    "| 14b CLAIMED EFFECT, solved rate (dated 2026-12-15) | d = 0.05 |"
)


def test_named_commits_must_be_ancestors_that_add_the_dated_line(tmp_path):
    _git(tmp_path, "init", "-q")
    base = _commit(tmp_path, "header")
    prose = _commit(tmp_path, "the coordinator rules it not affordable; the claimed effect is owed")
    priced = _commit(tmp_path, PRICED)
    effect = _commit(tmp_path, EFFECT)
    removed = _commit(tmp_path, "", replace=PRICED + "\n")
    assert gp.named_commit(tmp_path, priced, "priced")
    assert gp.named_commit(tmp_path, effect, "effect")
    undated = _commit(tmp_path, "AFFORDABILITY RULING: AFFORDABLE")
    refused = _commit(tmp_path, "AFFORDABILITY RULING (dated 2026-12-15): NOT AFFORDABLE")
    half = _commit(tmp_path, EFFECT.splitlines()[0].replace("1.0", "2.0"))
    cases = [(prose, "priced"), (prose, "effect"), (priced, "effect")]
    cases += [(undated, "priced"), (refused, "priced"), (half, "effect")]
    for sha, what in cases:
        with pytest.raises(gp.PilotRefused, match="adds no prereg line"):
            gp.named_commit(tmp_path, sha, what)
    with pytest.raises(gp.PilotRefused, match="adds no prereg line"):  # a removal is not an add
        gp.named_commit(tmp_path, removed, "priced")
    with pytest.raises(gp.PilotRefused, match="no such commit"):
        gp.named_commit(tmp_path, "0" * 40, "priced")
    with pytest.raises(gp.PilotRefused, match="root or merge"):
        gp.named_commit(tmp_path, base, "priced")
    _git(tmp_path, "checkout", "-q", "-b", "side", base)
    with pytest.raises(gp.PilotRefused, match="not an ancestor"):
        gp.named_commit(tmp_path, effect, "effect")


def test_a_shallow_clone_refuses(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    _git(src, "init", "-q")
    _commit(src, "header")
    head = _commit(src, "unrelated")
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "-q", "--depth", "1", f"file://{src}", str(shallow)],
        check=True,
        capture_output=True,
    )
    with pytest.raises(gp.PilotRefused, match="shallow"):
        gp.named_commit(shallow, head, "effect")


def test_a_merge_commit_refuses(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "main")
    base = _commit(tmp_path, "header")
    _git(tmp_path, "checkout", "-q", "-b", "side")
    _commit(tmp_path, PRICED)
    _git(tmp_path, "checkout", "-q", "main")
    (tmp_path / "other.txt").write_text("x\n", encoding="ascii")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "other")
    _git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-edit", "side")
    head = _git(tmp_path, "rev-parse", "HEAD")
    assert head != base
    with pytest.raises(gp.PilotRefused, match="root or merge"):
        gp.named_commit(tmp_path, head, "priced")


def test_the_window_holds_generation_1_of_3(ok):
    res = _results()
    for r in res:
        for s in r["records"]["LOOP"]["sittings"]:
            if s["role"] == "exam" and s["generation"] == 1:
                s["presentations"] += r["seed"]
    text = "\n".join(_read(res)[0])
    assert "paired SD LOOP vs FROZEN, presentations: 0.0000" not in text


def test_an_exam_generation_outside_the_stream_refuses(ok):
    res = _results()
    res[0]["records"]["LOOP"]["sittings"][0]["generation"] = 3
    with pytest.raises(gp.PilotRefused, match="outside 0..2"):
        _read(res)


def test_the_weight_spread_prints_per_decision(ok):
    text = "\n".join(_read(_results())[0])
    assert "weight spread per decision d0 0.0000, d1 0.1000; max 0.1000" in text


def test_solved_counts_only_within_b(ok):
    res = _results()
    for r in res:  # LOOP solves every EXAM, but at seed-many thousand ticks past B on generation 2
        for s in r["records"]["LOOP"]["sittings"]:
            if s["role"] == "exam" and s["generation"] == 2 and r["seed"] % 2:
                s["ticks"] = 5000
    text = "\n".join(_read(res)[0])
    assert "solved rate within B = 1000 ticks: 0.0000" not in text
    assert "solved rate within B = 1000 ticks: n/a" not in text


def test_the_sd_step_needs_b(ok):
    steps = tuple((n, _stub(gp.REPORT) if n == "B and G" else f) for n, f in _later())
    lines, stop = _read(_results(), steps=steps)
    assert stop == 8 and any("B was not read" in x for x in lines)


def test_live_sittings_do_not_enter_b(ok):
    res = _results()
    for r in res:  # unsolved live-knob sittings would put B at its cap if they counted
        r["records"]["LOOP"]["sittings"] += [
            {"role": "live-before", "generation": 0, "solved": False, "ticks": 1, "cpu_s": 0.0}
            for _ in range(20)
        ]
    lines, stop = _read(res, steps=_real_bg())
    assert stop == 7 and any("E6.7 B and G: OWED" in x for x in lines)


def test_selection_cpu_prints_for_every_arm_with_keep_sittings(ok):
    text = "\n".join(_read(_results())[0])
    for arm in ("LOOP", "SHAM-SELECT", "SHAM-RANDOM"):
        assert f"{arm}: seed-to-seed SD of examinee-side CPU s on KEEP sittings" in text


def _set_admitted(res, value, arm=None, seed=None):
    for r in res:
        if seed is not None and r["seed"] != seed:
            continue
        for a, rec in r["records"].items():
            if arm is None or a == arm:
                for s in rec["sittings"]:
                    if value is None:
                        s.pop("units_admitted", None)
                    else:
                        s["units_admitted"] = value


def test_no_unit_admitted_reads_not_readable_and_stops(ok):
    """N36.3: a capacity-family positive control with zero admitted units cannot read."""
    res = _results()
    _set_admitted(res, 0)
    lines, stop = _read(res)
    assert stop == 2 and any("E6.2" in x and x.endswith(gp.NOT_READABLE) for x in lines)
    assert not any("E6.3" in x and "NOT OPENED" not in x for x in lines)


def test_one_arm_admitting_nothing_reads_not_readable_not_halt(ok):
    res = _results()
    _set_admitted(res, 0, arm="SHAM-RANDOM")
    lines, stop = _read(res)
    assert stop == 2 and any("no unit admitted on arm SHAM-RANDOM" in x for x in lines)
    assert not any(x.endswith(gp.HALT) for x in lines)


def test_one_seed_admitting_nothing_reads_not_readable(ok):
    res = _results()
    _set_admitted(res, 0, seed=res[0]["seed"])
    lines, stop = _read(res)
    assert stop == 2 and any(f"seed {res[0]['seed']}" in x and "no unit" in x for x in lines)


def test_a_missing_units_admitted_record_reads_not_recorded(ok):
    res = _results()
    _set_admitted(res, None, arm="LOOP", seed=res[0]["seed"])
    lines, stop = _read(res)
    assert stop == 2 and any("units admitted NOT RECORDED" in x for x in lines)


@pytest.mark.parametrize("bad", [0.9, -1, True, "3"])
def test_a_malformed_units_admitted_refuses(ok, bad):
    res = _results()
    _set_admitted(res, bad, arm="LOOP", seed=res[0]["seed"])
    with pytest.raises(gp.PilotRefused, match="units_admitted"):
        _read(res)


def _live(results, move):
    """Each seed's live comparisons, moving the KEEP cost by `move(seed)` between the range ends."""
    for r in results:
        r["live_reads"] = [
            {"generation": g, "cost": {"before": 5.0, "after": 5.0 + move(r["seed"])}}
            for g in range(gp.fixture_spec()["G"] - 1)
        ]
    return results


def _live_ctx(results, margin=0.5, spec=None):
    return {"spec": spec or _spec(), "seeds": results, "margin": margin}


def test_liveness_needs_more_than_half_of_the_seeds_above_the_margin():
    for n_live, verdict in ((5, ": LIVE (5 of 8"), (4, ": NOT LIVE (4 of 8"), (0, ": NOT LIVE (0")):
        res = _live(_results(8), lambda s, n=n_live: -1.0 if s <= n else 0.5)  # 0.5 = the margin
        lines, status = gp.step_liveness(_live_ctx(res))
        assert status == gp.REPORT and any(verdict in x for x in lines)
        assert any("INCONCLUSIVE" in x for x in lines) == (n_live < 5)


def test_liveness_without_its_rows_or_a_margin_is_owed_and_blocked_on_the_port_stream():
    res = _live(_results(4), lambda s: 1.0)
    assert gp.step_liveness(_live_ctx(res, margin=None))[1] == gp.OWED
    res[1]["live_reads"].pop()
    lines, status = gp.step_liveness(_live_ctx(res))
    assert status == gp.OWED and "seed 2" in lines[0]
    lines, status = gp.step_liveness(_live_ctx([], spec=gp.SPECS["cap4d"]))
    assert status == gp.REPORT and "BLOCKED, not run" in lines[0]


def _priced(results, cpu=2.0):
    for r in results:
        for arm, rec in r["records"].items():
            rec["prices"] = [
                {
                    "generation": g,
                    "train_wall_s": 3.0,
                    "train_cpu_s": cpu,
                    "exam_wall_s": 1.0,
                    "exam_cpu_s": 0.5,
                    "hash_s": 0.1,
                    "copy_and_two_hashes_s": 0.4,
                    "home_bytes": 1000 + g,
                    "peak_rss": 10**9,
                    "replay_asked": 0,
                    "ticks": 20,
                    "tick_cpu_s": 0.5,
                    "replay_steps": 10,
                    "replay_cpu_s": 0.1,
                }
                for g in range(gp.fixture_spec()["G"])
            ]
            for s in rec["sittings"]:
                s["examinee_peak_rss"] = 5 * 10**8
            if arm != "FROZEN":
                rec["forks"] = [
                    {"generation": g, "kind": "keep", "side": s, "ticks": 4, "cpu_s": 1.0}
                    for g in range(gp.fixture_spec()["G"] - 1)
                    for s in ("before", "after")
                ]
    return results


def test_the_prices_print_and_the_campaign_price_names_its_borrowed_cap(ok, monkeypatch):
    monkeypatch.setattr(gp, "_worked_cap", lambda: 60)
    text = "\n".join(
        gp.step_price({"spec": _spec(), "seeds": _priced(_results(4)), "priced": 1})[0]
    )
    assert "TRAIN CPU s per seed by generation: g0 2.000, g1 2.000, g2 2.000" in text
    assert "without its replay 0.020000 over 240 ticks; per replay step 0.010000 over 120" in text
    assert "home size in bytes by generation: g0 1000, g1 1001, g2 1002" in text
    assert "peak memory of one examinee, bytes: 500000000" in text
    # the two arms' planted rows differ only in LOOP's 4 KEEP forks of 1.0 s
    frozen = gp._arm_seed_cpu(_priced(_results(1))[0]["records"]["FROZEN"])
    loop = gp._arm_seed_cpu(_priced(_results(1))[0]["records"]["LOOP"])
    assert loop - frozen == pytest.approx(4 * 1.0)
    assert "x 60 seeds" in text and "NOT the campaign's" in text
    assert text.count("NOT RECORDED: not run") == 2 and gp.PRICE_BUILT is True


def test_13c_prints_seconds_and_counts_or_the_reason_and_never_a_score(ok):
    res = _priced(_results(4))
    res[0]["prices_13c"] = {
        "twin": {
            "status": "PRICED",
            "wall_s": 9.5,
            "cpu_s": 8.25,
            "yoke": [{"problem": "p", "taught": 20, "units": 18}],
            "rows": [{"taught": 20, "units_admitted": 9}],
        },
        "silenced": {"status": "NOT RECORDED", "why": "generation 2 carries no grown unit"},
    }
    twin, counts, silenced = gp._lines_13c({"seeds": res})
    assert twin.endswith("wall s 9.500, CPU s 8.250") and "SHUFFLED-TWIN" in twin
    assert "20 of FROZEN's 20 lessons, 9 of its 18 units: SHORT" in counts
    assert silenced.endswith("NOT RECORDED: generation 2 carries no grown unit")
    res[0]["prices_13c"]["twin"]["rows"][0]["units_admitted"] = 18
    ordinary = {"wall_s": 3.0, "cpu_s": 2.0}
    res[0]["prices_13c"]["silenced"] = {
        "status": "PRICED", "wall_s": 5.0, "cpu_s": 4.0, "ordinary": ordinary
    }  # fmt: skip
    _, counts, silenced, same = gp._lines_13c({"seeds": res})
    assert "SHORT" not in counts and silenced.endswith("wall s 5.000, CPU s 4.000")
    assert same.endswith("wall s 3.000, CPU s 2.000")


def test_red_a_missing_price_is_named_never_zero(ok):
    res = _priced(_results(4))
    res[2]["records"]["LOOP"]["prices"].pop()
    res[1]["records"]["FROZEN"]["sittings"][0]["examinee_peak_rss"] = None
    text = "\n".join(gp.step_price({"spec": _spec(), "seeds": res, "priced": 1})[0])
    assert "LOOP: per-generation prices NOT RECORDED" in text
    assert "campaign price at the design instrument's cap: NOT RECORDED" in text
    assert "peak memory of one examinee, bytes: NOT RECORDED" in text


def test_the_sd_step_prints_cpu_and_unit_spreads_and_names_what_is_missing(ok):
    text = "\n".join(_read(_priced(_results()))[0])
    for arm in gp.ARMS:
        assert f"{arm}: seed-to-seed SD of TRAINING CPU s: 0.0000" in text
        assert f"{arm}: seed-to-seed SD of units admitted per sitting: 0.0000" in text
    assert "LOOP: seed-to-seed SD of SELECTION CPU s, KEEP forks and sittings: 0.0000" in text
    assert "FROZEN: seed-to-seed SD of SELECTION" not in text
    assert "LOOP: seed-to-seed SD of TRAINING CPU s: NOT RECORDED" in "\n".join(
        _read(_results())[0]
    )
