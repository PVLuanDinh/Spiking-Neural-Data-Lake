"""E8, the crossed check's pure half (prereg 8e E8 as amended by N35, section 24): layout,
statistic, null, plants and outcomes, on fixture rows; then the run half (`e8_run`) on a fixture
sitting and step E6.3."""

import contextlib
import random

import pytest

from snn_data_lake.instruments import g10_pilot as gp

CAP = 400.0


def _rows(
    world_effect=None,
    seed_effect=3.0,
    noise=1.0,
    problems=4,
    rng_key="e8-fixture",
    k=4,
    base=100,
    n=16,
):
    rng = random.Random(rng_key)
    world_effect = world_effect or {}
    rows = []
    for pos, ws in gp.e8_layout(base, n, k):
        for w in ws:
            for _ in range(problems):
                c = 50.0 + seed_effect * pos + world_effect.get(w, 0.0) + rng.gauss(0, noise)
                rows.append((pos, w, min(c, CAP)))
    return rows


def test_layout_k4_cyclic_balanced():
    lay = gp.e8_layout(100)
    assert (
        len(lay) == 16
        and lay[0] == (0, (100, 101, 102, 103))
        and lay[15] == (15, (115, 100, 101, 102))
    )
    count, at_pos = {}, {}
    for _, ws in lay:
        assert len(set(ws)) == 4
        for j, w in enumerate(ws):
            count[w] = count.get(w, 0) + 1
            at_pos.setdefault(w, set()).add(j)
    assert set(count) == set(range(100, 116)) and set(count.values()) == {4}
    assert all(p == {0, 1, 2, 3} for p in at_pos.values())  # slot balance


def test_reserve_layout_is_cyclic_mod_8():
    lay = gp.e8_layout(116, n=8)
    assert lay[7] == (7, (123, 116, 117, 118))
    assert {w for _, ws in lay for w in ws} == set(range(116, 124))


def test_the_statistic_removes_seed_effects_and_sees_world_effects():
    flat = [(s, w, 10.0 * s) for s, w, _ in _rows()]  # seed effect only
    assert gp.e8_ss(flat) == pytest.approx(0.0, abs=1e-9)
    base = _rows(noise=0.0, seed_effect=0.0)
    shifted = [(s, w, c + 7.0 * s) for s, w, c in base]
    assert gp.e8_ss(shifted) == pytest.approx(gp.e8_ss(base), abs=1e-9)
    hard = [(s, w, c + (5.0 if w == 103 else 0.0)) for s, w, c in base]
    assert gp.e8_ss(hard) > 0


def test_the_statistic_by_hand():
    rows = [(0, 1, 1.0), (0, 1, 3.0), (0, 2, 6.0), (1, 2, 4.0), (1, 3, 2.0)]
    m0, m1 = 10 / 3, 3.0
    r = {1: [1 - m0, 3 - m0], 2: [6 - m0, 4 - m1], 3: [2 - m1]}
    want = sum(len(v) * (sum(v) / len(v)) ** 2 for v in r.values())
    assert gp.e8_ss(rows) == pytest.approx(want, abs=1e-12)


def test_the_null_is_seeded_sorted_and_keyed():
    rows = _rows()
    a, b = gp.e8_null(rows, "cap4r"), gp.e8_null(rows, "cap4r")
    assert a == b and len(a) == gp.E8_DRAWS == 2000 and a == sorted(a)
    assert gp.e8_null(rows, "cap4d:pre") != a


def test_golden_first_draw_cap4r():
    """N35.3's pinned first draw (lens B, key cap4r, worlds 100-115, 16 seeds)."""
    worlds = gp._e8_worlds(_rows())
    first = gp.e8_relabels(worlds, "cap4r")[0]
    assert [first[0][w] for w in (100, 101, 102, 103)] == [100, 102, 101, 103]
    assert [first[1][w] for w in (101, 102, 103, 104)] == [104, 103, 102, 101]


def test_the_null_permutes_each_seeds_own_worlds_only():
    worlds = gp._e8_worlds(_rows())
    for draw in gp.e8_relabels(worlds, "spy")[:50]:
        for s, m in draw.items():
            assert sorted(m) == sorted(m.values()) == list(worlds[s])


def test_exchangeable_worlds_pass_and_a_world_effect_fails():
    ok = gp.e8_check(_rows(), "cap4r", CAP)
    assert ok["status"] == "PASS" and ok["observed"] <= ok["q95"]
    alternating = {w: 6.0 * (-1) ** w for w in range(100, 116)}
    bad = gp.e8_check(_rows(world_effect=alternating), "cap4r", CAP)
    assert bad["status"] == "FAIL" and bad["observed"] > bad["q95"]


def test_at_the_quantile_is_a_pass(monkeypatch):
    monkeypatch.setattr(gp, "_e8_ss_cells", lambda cells, relabel=None: 5.0)
    fail, observed, q = gp._e8_fails(_rows(), "k")
    assert not fail and observed == q == 5.0


def test_noiseless_cap_plant_is_caught_on_every_world():
    """N35: at k = 4 the single-world floor is 4^-4, so the cap plant is caught on 16 of 16."""
    out = gp.e8_check(_rows(noise=0.0), "cap4r", CAP)
    assert out["status"] == "PASS" and all(out["cap_plant_caught"].values())
    assert len(out["cap_plant_caught"]) == 16


def test_finding_the_two_world_ring_cannot_catch_a_single_world_plant():
    """FINDING (2026-12-15, the k = 2 record behind N35): with each seed on two ring-adjacent
    worlds and the within-seed swap null, a single-world plant has null p of 1/2 when noiseless,
    so the cap plant is not caught and E8 as first written reads VOID."""
    rows = _rows(noise=1.0, k=2)
    out = gp.e8_check(rows, "cap4r", CAP, k=2)
    assert out["status"] == "VOID" and not out["cap_plant_caught"][105]


def test_every_sitting_at_the_cap_is_void():
    rows = [(s, w, CAP) for s, w, _ in _rows()]
    out = gp.e8_check(rows, "cap4r", CAP)
    assert out["status"] == "VOID" and not any(out["cap_plant_caught"].values())
    assert out["censored_fraction"] == 1.0


def test_fail_is_read_before_void(monkeypatch):
    calls = []
    real = gp._e8_fails

    def fake(rows, key, k=gp.E8_K, relabels=None):
        calls.append(1)
        f, o, q = real(rows, key, k, relabels)
        return (len(calls) == 1), o, q  # unplanted read fails; no plant is caught

    monkeypatch.setattr(gp, "_e8_fails", fake)
    assert gp.e8_check(_rows(), "cap4r", CAP)["status"] == "FAIL"


def test_refused_on_a_fault_a_missing_cell_or_a_wrong_world_count():
    rows = _rows()
    assert (
        gp.e8_check(rows[:-1] + [(rows[-1][0], rows[-1][1], None)], "k", CAP)["status"] == "REFUSED"
    )
    assert "missing sitting" in gp.e8_check(rows[1:], "k", CAP)["reason"]
    assert "exactly 4 worlds" in gp.e8_check(rows + [(0, 115, 50.0)] * 4, "k", CAP)["reason"]
    gone = [r for r in rows if not (r[0] == 3 and r[1] == 104)]
    assert gp.e8_check(gone, "k", CAP)["status"] == "REFUSED"


def test_hard_for_every_seed_is_descriptive():
    out = gp.e8_check(_rows(world_effect={107: 20.0}), "cap4r", CAP)
    assert 107 in out["hard_for_every_seed"] and out["status"] == "FAIL"


def test_realistic_plants_are_reported():
    out = gp.e8_check(_rows(), "cap4r", CAP)
    assert set(out["plant_catch_fraction"]) == set(gp.E8_PLANTS)
    assert out["smallest_plant_caught_every_world"] in (None, *gp.E8_PLANTS)


def test_e8_with_no_sittings_is_owed_in_the_read():
    assert gp.E8_BUILT is True and gp.PRICE_BUILT is False  # 13c's two prices keep real rows out
    assert gp.step_crossed({"spec": gp.fixture_spec()})[1] == gp.OWED


PROBLEMS = {w: [f"w{w}p{j}" for j in range(4)] for w in range(100, 116)}
LAYOUT = gp.e8_layout(100)


def _sittings(rows=None, admitted=1):
    out = [
        {"seed": s, "world": w, "presentations": c, "solved": True, "units_admitted": admitted}
        for s, w, c in (rows or _rows())
    ]
    for i, x in enumerate(out):  # _rows gives each (seed, world) cell its 4 problems in slot order
        x["problem"] = PROBLEMS[x["world"]][i % 4]
    return out


def _read(sit):
    return gp.e8_read(sit, "cap4r", CAP, PROBLEMS, LAYOUT)


def test_run_half_reads_clean_sittings_as_the_pure_half():
    """N36.3 site 2, clean: every sitting admitted a unit, so the read is e8_check's own."""
    out = _read(_sittings())
    assert out == gp.e8_check(_rows(), "cap4r", CAP) and out["status"] == "PASS"


def test_run_half_missing_units_admitted_reads_not_readable():
    """N36.3 site 2, planted: one sitting with no record reads NOT READABLE (NOT RECORDED),
    never a verdict."""
    sit = _sittings()
    del sit[5]["units_admitted"]
    out = _read(sit)
    assert out["status"] == gp.NOT_READABLE and "NOT RECORDED on 1 of 256" in out["reason"]


def test_run_half_zero_units_admitted_reads_not_readable():
    """N36.3 site 2, planted: every sitting at the cap with nothing admitted reads NOT READABLE,
    not VOID; one seed admitting zero across its sittings is enough."""
    capped = [(s, w, CAP) for s, w, _ in _rows()]
    out = _read([dict(x, solved=False) for x in _sittings(capped, admitted=0)])
    assert out["status"] == gp.NOT_READABLE and "seed 0, 1," in out["reason"]
    sit = [dict(x, units_admitted=0) if x["seed"] == 3 else x for x in _sittings()]
    out = _read(sit)
    assert out["status"] == gp.NOT_READABLE and "no unit admitted on seed 3:" in out["reason"]


@pytest.mark.parametrize("bad", [0.9, -1, True, "3"])
def test_run_half_malformed_units_admitted_refuses(bad):
    sit = _sittings()
    sit[0]["units_admitted"] = bad
    out = _read(sit)
    assert out["status"] == "REFUSED" and "units_admitted" in out["reason"]


def test_run_half_fault_refuses_first_and_unsolved_is_censored_at_the_cap():
    sit = _sittings(admitted=0)
    sit[0]["presentations"] = None
    assert _read(sit)["status"] == "REFUSED"
    sit = _sittings()
    sit[0]["solved"] = False
    assert _read(sit)["censored_fraction"] == 1 / 256


def test_run_half_problem_on_the_row_and_cells_against_the_served_list():
    """N43.1 items 1-2: a missing or a duplicate (seed, world, problem) cell refuses BEFORE NOT
    READABLE (every sitting here admitted zero, which alone would read NOT READABLE)."""
    clean = _sittings(admitted=0)
    assert _read(clean)["status"] == gp.NOT_READABLE
    out = _read(clean[1:])
    assert out["status"] == "REFUSED" and "missing sitting: seed 0 world 100" in out["reason"]
    dup = clean[:-1] + [dict(clean[-2])]
    out = _read(dup)
    assert out["status"] == "REFUSED" and "duplicate sitting" in out["reason"]
    off = [dict(x, problem="w100p9") if i == 0 else x for i, x in enumerate(clean)]
    assert "missing sitting" in _read(off)["reason"]
    no_problem = [dict(x) for x in clean]
    del no_problem[3]["problem"]
    assert _read(no_problem)["status"] == "REFUSED"


def test_run_half_world_layout_not_e8_layouts_refuses_before_not_readable():
    """N43.1 item 2 (B6): every seed on 4 worlds, every cell full, but two seeds' world sets
    swapped against e8_layout's positions: REFUSED, not NOT READABLE."""
    sit = _sittings(admitted=0)
    swap = {0: 1, 1: 0}
    moved = [dict(x, seed=swap.get(x["seed"], x["seed"])) for x in sit]
    out = _read(moved)
    assert out["status"] == "REFUSED" and "layout is not e8_layout's" in out["reason"]
    out = _read([x for x in sit if x["seed"] != 15])
    assert out["status"] == "REFUSED" and "layout" in out["reason"]


@pytest.mark.parametrize("solved", ["absent", None, 1])
def test_run_half_row_without_a_bool_solved_refuses_not_keyerror(solved):
    """Reviewer D low: a row with no `solved` key reads REFUSED, never a KeyError."""
    sit = _sittings()
    if solved == "absent":
        del sit[7]["solved"]
    else:
        sit[7]["solved"] = solved
    out = _read(sit)
    assert out["status"] == "REFUSED" and "malformed E8 row" in out["reason"]


# ---- the run half (`e8_run`) and step E6.3 ----

LOOSE = {"B": 400, "G": 10_000, "teach_ticks": 1}


def _spec(family="cap4r"):
    block, reserve = gp.FIXTURE_BLOCK, tuple(range(17, 25))
    return dict(gp.SPECS[family], block=block, reserve=reserve, loose=LOOSE)


def _sit(seed, world, problem):
    """Noiseless: a seed's cost is the same on every world, so the statistic is 0."""
    return {"presentations": 50 + 3 * seed, "solved": True, "units_admitted": 1}


def _opens(sit):
    return lambda *cell: contextlib.nullcontext(lambda: sit(*cell))


def _run(spec, key, sit, log, **kw):
    return gp.e8_run(spec, key, _opens(sit), log, **kw)


def test_the_plan_is_n35s_sittings():
    """9 sittings per (seed, world) cell on cap4r; 28 and 49 on cap4d's two phases (N35.7)."""
    for family, key, m, base, n in (
        ("cap4r", "cap4r", 9, 100, 16),
        ("cap4r", "cap4r:reserve", 9, 116, 8),
        ("cap4d", "cap4d:pre", 28, 200, 16),
        ("cap4d", "cap4d:post", 49, 200, 16),
        ("cap4d", "cap4d:reserve:post", 49, 216, 8),
    ):
        seeds, layout, problems = gp.e8_plan(_spec(family), key)
        assert len(seeds) == n and layout == gp.e8_layout(base, n), key
        assert sorted(problems) == list(range(base, base + n)), key
        assert {len(set(p)) for p in problems.values()} == {m}, key
    with pytest.raises(gp.PilotRefused, match="keys"):
        gp.e8_plan(_spec(), "cap4d:pre")


def test_a_run_sits_every_cell_once_and_reads_pass(tmp_path):
    spec, asked = _spec(), []

    def sit(*cell):
        asked.append(cell)
        return _sit(*cell)

    got = _run(spec, "cap4r", sit, tmp_path / "e8")
    assert len(asked) == len(set(asked)) == len(got["rows"]) == 16 * 4 * 9 and got["reruns"] == 0
    assert _run(spec, "cap4r", sit, tmp_path / "e8") == got  # every row is on file
    assert len(asked) == 16 * 4 * 9
    lines, status = gp.step_crossed({"spec": spec, "e8": {"cap4r": got}})
    assert status == gp.REPORT and any("null p of the cap plant per world" in x for x in lines)


class _Stopped(BaseException):
    """The machine stops: no `except Exception` sees it."""


def _stop_at(n):
    left = [n]

    def sit(*cell):
        left[0] -= 1
        if left[0] < 0:
            raise _Stopped
        return _sit(*cell)

    return sit


def test_a_lost_sitting_is_rerun_once_counted_and_a_second_miss_refuses(tmp_path):
    spec, whole = _spec(), _run(_spec(), "cap4r", _sit, tmp_path / "whole")
    log = tmp_path / "e8"
    with pytest.raises(_Stopped):
        _run(spec, "cap4r", _stop_at(5), log)
    got = _run(spec, "cap4r", _sit, log)
    assert got["reruns"] == 1 and got["rows"] == whole["rows"]
    log = tmp_path / "twice"
    for n in (5, 0):
        with pytest.raises(_Stopped):
            _run(spec, "cap4r", _stop_at(n), log)
    with pytest.raises(gp.PilotRefused, match="lost twice"):
        _run(spec, "cap4r", _sit, log)


def test_a_row_cut_short_by_the_stop_is_no_row(tmp_path):
    spec, log = _spec(), tmp_path / "e8"
    with pytest.raises(_Stopped):
        _run(spec, "cap4r", _stop_at(2), log)
    lines = log.read_text().splitlines(keepends=True)
    log.write_text("".join(lines[:-2]) + lines[-2][:20])  # the second row is torn
    assert _run(spec, "cap4r", _sit, log)["reruns"] == 1


def test_a_fault_ends_the_run_is_never_rerun_and_suppresses(tmp_path):
    def faulty(*cell):
        raise ValueError("planted fault")

    spec, log = _spec(), tmp_path / "e8"
    got = _run(spec, "cap4r", faulty, log)
    assert [r["presentations"] for r in got["rows"]] == [None]
    assert _run(spec, "cap4r", _sit, log) == got  # not rerun
    lines, status = gp.step_crossed({"spec": spec, "e8": {"cap4r": got}})
    assert status == gp.SUPPRESS and any("REFUSED: fault" in x for x in lines)


def test_red_no_real_seed_other_code_or_undue_reserve_runs(tmp_path, monkeypatch):
    real = dict(gp.SPECS["cap4r"], loose=LOOSE)
    with pytest.raises(gp.PilotRefused, match="not all shown"):
        _run(real, "cap4r", _sit, tmp_path / "real")
    assert not (tmp_path / "real").exists()
    _run(_spec(), "cap4r", _sit, tmp_path / "e8")
    monkeypatch.setattr(gp, "source_digest", lambda: "other")
    with pytest.raises(gp.PilotRefused, match="other code"):
        _run(_spec(), "cap4r", _sit, tmp_path / "e8")
    monkeypatch.undo()
    free = {"B": False, "G": False}
    for main, cap in (
        ({"cap4r": "PASS"}, free),
        ({"cap4r": "FAIL"}, free),
        ({"cap4r": "REFUSED"}, free),
        ({"cap4r": "VOID"}, {"B": True, "G": False}),
    ):
        with pytest.raises(gp.PilotRefused, match="not due"):
            _run(_spec(), "cap4r:reserve", _sit, tmp_path / "r", main=main, at_cap=cap)
    with pytest.raises(gp.PilotRefused, match="waits for E6.7"):
        _run(_spec(), "cap4r:reserve", _sit, tmp_path / "r", main={"cap4r": "VOID"})
    got = _run(_spec(), "cap4r:reserve", _sit, tmp_path / "r", main={"cap4r": "VOID"}, at_cap=free)
    assert {r["seed"] for r in got["rows"]} == set(range(17, 25))
    assert not gp.e8_reserve_due({"cap4d:pre": "VOID", "cap4d:post": "FAIL"}, free)
    assert gp.e8_reserve_due({"cap4d:pre": "VOID", "cap4d:post": "PASS"}, free)


def test_step_e6_3_maps_each_outcome(monkeypatch):
    """One phase of cap4d is enough to suppress; NOT READABLE stops; a reserve PASS lifts none."""
    spec, said = _spec("cap4d"), {}

    def planted(rows, key, *a):
        return {"status": said[key], "reason": "planted"}

    monkeypatch.setattr(gp, "e8_read", planted)
    monkeypatch.setattr(gp, "e8_plan", lambda spec, key: ([1], None, None))
    rows = {"rows": [{"seed": 1}], "reruns": 0, "memory": 0, "source": "s"}
    rows["cap"] = gp.e8_cap(spec)

    def full(**states):
        said.update({f"cap4d:{k.replace('_', ':')}": v for k, v in states.items()})
        e8 = {f"cap4d:{k.replace('_', ':')}": rows for k in states}
        return gp.step_crossed({"spec": spec, "e8": e8})

    def step(**states):
        return full(**states)[1]

    assert step(pre="PASS", post="PASS") == gp.REPORT
    for bad in ("FAIL", "VOID", "REFUSED"):
        assert step(pre="PASS", post=bad) == step(pre=bad, post="PASS") == gp.SUPPRESS
    assert step(pre=gp.NOT_READABLE, post="FAIL") == gp.NOT_READABLE
    assert any(
        "STOP" in x for x in full(pre=gp.NOT_READABLE, post="FAIL")[0]
    )  # the FAIL keeps its stop
    assert not any("STOP" in x for x in full(pre=gp.NOT_READABLE, post="PASS")[0])
    assert "E8 on the main worlds: VOID" in full(pre="PASS", post="VOID")[0]
    assert step(pre="PASS") == gp.OWED
    assert step(pre="PASS", post="VOID", reserve_pre="PASS", reserve_post="PASS") == gp.SUPPRESS
    with pytest.raises(gp.PilotRefused, match="without a VOID main"):
        step(pre="PASS", post="PASS", reserve_pre="PASS", reserve_post="PASS")
    with pytest.raises(gp.PilotRefused, match="every phase"):
        step(pre="PASS", post="VOID", reserve_pre="PASS")


def test_a_setup_error_writes_nothing_and_the_sitting_is_not_lost(tmp_path):
    spec, log = _spec(), tmp_path / "e8"

    def broken(*cell):
        raise TypeError("the binder was built wrong")

    for _ in range(3):  # never "lost twice"
        with pytest.raises(TypeError, match="built wrong"):
            gp.e8_run(spec, "cap4r", broken, log)
    assert len(log.read_text().splitlines()) == 1  # the head alone
    assert _run(spec, "cap4r", _sit, log)["reruns"] == 0


def test_the_sitter_runs_at_the_start_rate_and_refuses_another_cap():
    class Binder:
        cap = 400

        def fresh_home(self, problem, values):
            assert values[gp.RATE] == gp.PILOT_START
            return lambda: {
                "presentations": 7,
                "solved": True,
                "units_admitted": 2,
                "role": "e8",
            }

    b = Binder()
    opens = gp.e8_sitter(_spec(), lambda *cell: contextlib.nullcontext(b))
    with opens(1, 100, "p") as sit:
        assert sit() == {"presentations": 7, "solved": True, "units_admitted": 2}
    b.cap = 399
    with pytest.raises(gp.PilotRefused, match="cap 399"):
        with opens(1, 100, "p"):
            pass


def test_red_sittings_under_another_cap_or_other_code_are_not_read(tmp_path):
    spec = _spec()
    got = _run(spec, "cap4r", _sit, tmp_path / "e8")
    assert got["cap"] == gp.e8_cap(spec) and got["source"] == gp.source_digest()
    with pytest.raises(gp.PilotRefused, match="under caps"):
        gp.step_crossed({"spec": spec, "e8": {"cap4r": {**got, "cap": got["cap"] - 1}}})
    two = {f"cap4d:{k}": {**got, "source": k} for k in ("pre", "post")}
    with pytest.raises(gp.PilotRefused, match="different code"):
        gp.step_crossed({"spec": _spec("cap4d"), "e8": two})


def test_a_full_memory_is_a_miss_and_only_a_new_process_goes_on(tmp_path, monkeypatch):
    spec, log = _spec(), tmp_path / "e8"
    monkeypatch.setattr(gp, "_E8_FULL", [])

    def full(*cell):
        raise MemoryError

    with pytest.raises(MemoryError):
        _run(spec, "cap4r", full, log)
    with pytest.raises(gp.PilotRefused, match="in a new one"):
        _run(spec, "cap4r", _sit, log)
    gp._E8_FULL.clear()  # a new process
    got = _run(spec, "cap4r", _sit, log)
    assert (got["reruns"], got["memory"]) == (1, 1) and all(r["presentations"] for r in got["rows"])
    log = tmp_path / "twice"
    with pytest.raises(MemoryError):
        _run(spec, "cap4r", full, log)
    gp._E8_FULL.clear()
    with pytest.raises(_Stopped):  # one limit of two starts for both kinds of miss
        _run(spec, "cap4r", _stop_at(0), log)
    with pytest.raises(gp.PilotRefused, match="lost twice"):
        _run(spec, "cap4r", _sit, log)
