"""addition.py: which brain runs, what is started again, and section 3's rule. No brain is taught here."""

import copy
import fcntl
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import addition as ad
import pytest
from snn_data_lake.readout import taught_problems as tp

nm, pr, ru = ad.nm, ad.pr, ad.ru
SEED = 9048
START = f"import sys; sys.path[:0] = {sys.path!r}; import addition as ad; run = ad.ru.Run({SEED}, sys.argv[2]); "
START += f"[ad.set_to({SEED}, sys.argv[1], run) for _ in range(300)]"


@pytest.fixture(autouse=True)
def names(monkeypatch):
    for name in ("OLD", "PLAN", "TRUTH"):
        monkeypatch.setattr(ru, name, getattr(ru, name))


@pytest.fixture
def part2(tmp_path):
    """Brain 9048's own two problems, as part 2 saves them."""
    folder = tmp_path / "part2" / f"2-{SEED}"
    os.makedirs(folder)
    rows = [{"problem": p, "units_in_use": n, "units_spent": n + 9} for p, n in (("gs.t0.p4.5", 108), ("gs.t1.q5.8", 99))]
    (folder / "grow.json").write_text(json.dumps({"solved": True, "problems": rows}))
    (folder / "recipes.json").write_text(json.dumps({"said": {}, "recipes": {}}))
    (folder / "search.json").write_text(json.dumps({"pair": ["E1", "E2"], "lessons": 48, "rival_a": {"lessons": 72}}))
    return folder


def test_a_and_b_become_the_brains_own_two_problems(part2, tmp_path):
    run = ru.Run(SEED, tmp_path / "root")
    ad.set_to(SEED, part2, run)
    assert {n: pid for n, (pid, _) in ru.OLD.items()} == {"A": "gs.t0.p4.5", "B": "gs.t1.q5.8"}
    # each lost a batch of nine: the twin grows to what its partner has, not to what it spent
    assert {n: p["units_spent"] for n, p in run.read("grow")["problems"].items()} == {"A": 108, "B": 99}
    one, two = (pr.step(*s) for _, s in ru.OLD.values())
    assert all(ru.TRUTH(i) == (one(i) & two(i)) for i in pr.TEXTS)
    with pytest.raises(SystemExit, match="refused"):
        ad.set_to(9015, part2, run)


def test_steps_that_start_together_do_not_share_a_file(part2, tmp_path):
    run = ru.Run(SEED, tmp_path / "root")
    with ThreadPoolExecutor(3) as pool:
        starts = [pool.submit(subprocess.run, [sys.executable, "-c", START, str(part2), str(tmp_path / "root")]) for _ in range(3)]
    assert [s.result().returncode for s in starts] == [0, 0, 0]
    assert set(run.read("grow")["problems"]) == {"A", "B"}


def test_a_stopped_growth_starts_from_an_empty_home_once(tmp_path):
    run = ru.Run(SEED, tmp_path)
    ad.empty_again(run, "twin_A")  # the first start: nothing to clear, nothing noted
    assert not os.path.exists(run.path("twin_A") + ".again")
    os.makedirs(run.home("twin_A"))
    ad.empty_again(run, "twin_A")
    assert not os.path.exists(run.home("twin_A"))
    os.makedirs(run.home("twin_A"))
    with pytest.raises(SystemExit, match="stopped twice"):
        ad.empty_again(run, "twin_A")


def test_a_twin_of_another_size_leaves_no_result(part2, tmp_path, monkeypatch):
    monkeypatch.setattr(ru, "do_twin", lambda run, name: {"units_in_use": 99})
    with pytest.raises(SystemExit, match="99 neurons, its partner 108"):
        ad.main([str(SEED), str(part2), str(tmp_path / "root"), "twin_A"])
    assert not os.path.exists(tmp_path / "root" / str(SEED) / "twin_A.json")
    ad.main([str(SEED), str(part2), str(tmp_path / "root"), "twin_B"])
    assert os.path.exists(tmp_path / "root" / str(SEED) / "twin_B.json")


def test_only_the_eight_run_without_a_go(part2, tmp_path):
    no = tmp_path / "no.txt"
    no.write_text("part 1: 20 of 20 brains won, go (go at 16)\npart 2: 12 of 20 brains won, in between (go at 16)\n")
    start = ["9610", str(part2), str(tmp_path / "root"), "fresh_48"]
    for more, why in (([], "no reading of part 2"), ([str(no)], "part 2 does not say go")):
        with pytest.raises(SystemExit, match=why):
            ad.main(start + more)
    no.write_text("part 1: 20 of 20 brains won, go (go at 16)\npart 2: 17 of 20 brains won, go (go at 16)\n")
    with pytest.raises(SystemExit, match="brain 9610 has"):  # past the go; the folder is another brain's
        ad.main([*start, str(no)])


def test_a_step_that_still_runs_is_not_started_again(part2, tmp_path, monkeypatch):
    monkeypatch.setattr(ru, "do_twin", lambda run, name: {"units_in_use": 108})
    run = ru.Run(SEED, tmp_path / "root")
    os.makedirs(run.home("twin_A"))
    with open(run.path("twin_A") + ".running", "w") as other:
        fcntl.flock(other, fcntl.LOCK_EX)
        with pytest.raises(SystemExit, match="running already"):
            ad.main([str(SEED), str(part2), str(tmp_path / "root"), "twin_A"])
    assert os.path.exists(run.home("twin_A"))


class Brain:
    def close(self):
        pass


def test_the_twins_group_hears_each_twin_in_its_partners_place(part2, tmp_path, monkeypatch):
    run = ru.Run(SEED, tmp_path / "root")
    ad.set_to(SEED, part2, run)
    os.makedirs(run.home("twin_A"))
    words = ru.table([None] * len(pr.TEXTS))
    yes, no = (next(x for x in tp.LABELS if ru.bit(x) == b) for b in (1, 0))
    says = {"A": [yes if k % 2 else no for k in range(len(words))], "B": [yes if k % 3 else no for k in range(len(words))]}
    for n, row in says.items():
        run.write(f"twin_{n}", {"said": row})
    heard = {}
    monkeypatch.setattr(nm, "run_brain", lambda *a: {"arms": {}})
    monkeypatch.setattr(pr, "opened", lambda run, home: Brain())
    monkeypatch.setattr(ru, "group", lambda brain, seed, ids, parts, labels: heard.update(ids=ids, parts=parts, labels=labels))
    monkeypatch.setattr(ru, "ask", lambda actor, i, parts: yes if parts == [says["A"][at[i]], says["B"][at[i]]] else None)
    at = {i: k for k, i in enumerate(pr.TEXTS)}
    out = ad.do_groups(run, part2)
    assert heard["ids"] == ["gs.t0.p4.5", "gs.t1.q5.8"] and len(heard["labels"]) == 48
    assert heard["parts"] == {"gs.t0.p4.5": ru.table(says["A"]), "gs.t1.q5.8": ru.table(says["B"])}
    asked = run.exam + run.held
    assert sum(out["twin"][:2]) == sum(not ru.TRUTH(i) for i in asked)  # always yes: each part's answers came in its place
    run.write("twin_B", {"said": [None, *says["B"][1:]]})
    out = ad.do_groups(run, part2)
    assert out["twin"] is None and out["neither"] == ["B"]


def result():
    arms = {a: {"wrong": w, "by_a_table": 0} for a, w in zip(nm.ARMS, ([0, 1, 0, 1], [9, 6, 5, 10], [3, 1, 2, 2], [30, 24, 0, 54]), strict=True)}
    kept = {"programs": "p", "code": {"commit": "c", "clean": True}, "cost": {"cpu_s": 3600}, "units_in_use": 99}
    near = {"near1": 72, "near2": 72}
    return {
        "grow": {},
        "twin_A": dict(kept),
        "twin_B": dict(kept),
        "fresh_48": kept | {"wrong": [12, 9, 0, 21]},
        "groups": kept | {"arms": arms, "by_the_right_step": near, "twin": [12, 9, 0, 21]},
    }


def test_the_rule_for_one_brain():
    assert ad.judge(result()) == []
    for path, why in ((("groups", "twin"), "3: the twins"), (("fresh_48", "wrong"), "3: the never-learned")):
        r = copy.deepcopy(result())
        r[path[0]][path[1]] = [12, 8, 0, 20]  # 19 more than the right answers' one
        assert [line for line in ad.judge(r) if line.startswith(why)] and len(ad.judge(r)) == 1
    r = result()
    r["groups"] |= {"twin": None, "neither": ["B"]}
    assert ad.judge(r) == ["3: ['B'] of the twins gave an answer that is neither yes nor no"]
    r = result()
    r["groups"]["arms"]["near"]["wrong"] = [0, 0, 0, 0]
    assert ad.judge(r)[0].startswith("2: ")
    assert ad.judge({"why": "lost"}) == ["lost"] and ad.judge(result() | {"groups": {"why": "neither"}}) == ["neither"]


@pytest.mark.parametrize(("unusable", "says"), [(0, "16 of 20 brains show it: SHOWN"), (1, "15 of 20 brains show it: NOT SHOWN")])
def test_the_verdict_counts_a_lost_brain_as_not_shown(tmp_path, capsys, unusable, says):
    seeds, lost = list(range(9000, 9020)), 4
    for k, s in enumerate(seeds):
        for folder in (tmp_path / "p" / f"2-{s}", tmp_path / "root" / str(s)):
            os.makedirs(folder)
        if k >= lost:
            (tmp_path / "p" / f"2-{s}" / "recipes.json").write_text(json.dumps({"said": {}}))
            found = {"pair": ["E1", "E2"], "lessons": 48 if k % 2 else 52, "rival_a": {"lessons": 72}}
            (tmp_path / "p" / f"2-{s}" / "search.json").write_text(json.dumps(found))
            r = result()
            if s == 9019 and unusable:  # one brain more is not shown, for an unusable twin alone
                r["groups"] |= {"twin": None, "neither": ["B"]}
            for name, x in r.items():
                (tmp_path / "root" / str(s) / f"{name}.json").write_text(json.dumps(x))
    settings = tmp_path / "settings.json"
    settings.write_text(json.dumps({"brains": seeds}))
    read = ["--read", str(tmp_path / "p"), str(tmp_path / "root"), str(settings)]
    with pytest.raises(SystemExit, match="nobody ruled 2-9000 lost"):  # a folder that wasn't copied is no lost brain
        ad.main(read)
    ruled = {f"2-{s}": "growth crashed" for s in seeds[1:lost]}
    (tmp_path / "p" / "ruled-lost.json").write_text(json.dumps(ruled))
    (tmp_path / "p" / "2-9000" / "recipes.json").write_text(json.dumps({"why": "E1 was not solved"}))
    (tmp_path / "root" / "9019" / "twin_B.json.again").touch()
    ad.main(read)
    said = capsys.readouterr().out
    assert f"neither yes nor no: {unusable}\n" in said
    assert said.count("empty home: twin_B") == 1 and "growth crashed" in said and "E1 was not solved" in said
    assert said.strip().endswith(says) and "part 2 lost it" in said and "in 8 of 20 brains" in said
    os.remove(tmp_path / "root" / "9019" / "fresh_48.json")
    with pytest.raises(SystemExit, match="9019 fresh_48"):
        ad.main(read)
    assert capsys.readouterr().out == ""
    ad.main([*read[:3], *["9018"] * 20])  # one brain named twenty times
    assert "1 of 1 brains show it: no verdict" in capsys.readouterr().out
    settings.write_text(json.dumps({"brains": [9018] * 20}))
    with pytest.raises(SystemExit, match="20 different"):
        ad.main(read)
