"""The reuse controls on the 20 brains of the old-answers test (ADDITION-r2.md and its dated note in NOTES.md).

usage: addition.py SEED PART2 ROOT STEP [READING]    one step of one brain, in this order: twin_A twin_B fresh_48 groups
       addition.py --read PART2S ROOT SETTINGS       the table and section 3's verdict on the 20 brains of SETTINGS
       addition.py --read PART2S ROOT SEED...        the table alone, for practice brains

PART2: the brain's saved folder of part 2 (grow.json, recipes.json, search.json); PART2S: the folder that holds them all
as 2-SEED, with ruled-lost.json if A and B ruled a brain lost. SETTINGS: the frozen settings of the 20. READING: what twenty.py --read printed, saved; without its "go" only the eight practice brains run. A step
whose file exists does nothing. No figure is printed while brains run. The growths are reuse.py's own `do_twin` and
`do_fresh`, with the brain's own two old problems in the place of A and B."""

import fcntl
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import near_misses as nm  # noqa: E402
import reuse as ru  # noqa: E402

pr = ru.pr
STEPS, GO = ("twin_A", "twin_B", "fresh_48", "groups"), 16


def load(folder, name):
    """A saved file, or None where part 2 lost the brain before it."""
    path = os.path.join(folder, f"{name}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lost(part2):
    """Why this brain has nothing to hand over, if part 2 says so itself, or None. A folder that is only missing is
    refused: it must not count as a brain that doesn't show it."""
    recipes, name = load(part2, "recipes"), os.path.basename(os.path.normpath(part2))
    if recipes:
        return None if "said" in recipes else f"part 2 lost it: {recipes['why']}"
    ruled = load(os.path.dirname(os.path.normpath(part2)), "ruled-lost") or {}
    if name not in ruled:
        raise SystemExit(f"refused: {part2} has no recipes.json, and nobody ruled {name} lost")
    return f"part 2 lost it: {ruled[name]}"


def set_to(seed, part2, run):
    """reuse.py's names for this brain: A and B are its E1 and E2."""
    plan, grown = pr.draw(seed), {p["problem"]: p for p in load(part2, "grow")["problems"]}
    ids = [f"gs.t{n}.{'pq'[w]}{p + 3}.{c}" for n, (w, p, c) in enumerate(plan["q2"])]
    if set(ids) != set(grown):
        raise SystemExit(f"refused: {part2} grew {sorted(grown)}, brain {seed} has {ids}")
    for row in grown.values():  # a twin grows to the neurons its partner has, without a batch that the partner lost
        row["units_spent"] = row["units_in_use"]
    ru.PLAN, ru.TRUTH = plan, pr.rule(2, plan)
    ru.OLD = {name: (pid, step) for name, pid, step in zip("AB", ids, plan["q2"], strict=True)}
    mine = f"{run.path('grow')}.{os.getpid()}"  # the steps of one brain may start together
    with open(mine, "w", encoding="utf-8") as f:
        json.dump({"solved": True, "problems": {n: grown[pid] for n, (pid, _) in ru.OLD.items()}}, f)
    os.replace(mine, run.path("grow"))


def empty_again(run, step):
    """A growth that was stopped from outside starts again from an empty home, once (sections 3 and 7.3)."""
    if not os.path.exists(run.home(step)):
        return
    mark = run.path(step) + ".again"
    if os.path.exists(mark):
        raise SystemExit(f"refused: {step} was stopped twice, to A and B")
    with open(mark, "w", encoding="utf-8"):
        pass
    shutil.rmtree(run.home(step))


def do_groups(run, part2):
    """The groups from saved answers, and the group that hears the two twins; the first twin's home is the reservoir."""
    recipes, home = load(part2, "recipes"), run.home("twin_A")
    out = nm.run_brain(run.seed, recipes, home)
    if "why" in out:
        return out
    said = {n: ru.table(run.read(f"twin_{n}")["said"]) for n in "AB"}
    neither = [n for n, row in said.items() if set(map(ru.bit, row.values())) - {0, 1}]
    if neither:
        return out | {"twin": None, "neither": neither}
    shutil.rmtree(run.home("groups"), ignore_errors=True)
    shutil.copytree(home, run.home("groups"))
    brain = pr.opened(run, run.home("groups"))
    try:
        parts = {ru.OLD[n][0]: said[n] for n in "AB"}
        actor = ru.group(brain, run.seed, list(parts), parts, run.labels(nm.LESSONS))
        out["twin"] = run.misses(lambda i: ru.bit(ru.ask(actor, i, parts=[row[i] for row in parts.values()])))
    finally:
        brain.close()
    return out


def judge(r):
    """What fails for one brain, section 3; empty: it shows it. `r`: {step: result}."""
    if "why" in r:
        return [r["why"]]
    out = nm.lines(r["groups"])
    if "why" in r["groups"]:
        return out
    right = sum(r["groups"]["arms"]["right"]["wrong"][:2])
    for arm, wrong in (("twins", r["groups"]["twin"]), ("never-learned brain", r["fresh_48"]["wrong"])):
        if wrong is None:
            out.append(f"3: {r['groups']['neither']} of the twins gave an answer that is neither yes nor no")
        elif sum(wrong[:2]) - right < ru.MARGIN:
            out.append(f"3: the {arm} has {wrong}")
    return out


def show(part2s, root, seeds, verdict=False):
    brains, away = {}, []
    if verdict and len(set(seeds)) != 20:
        raise SystemExit("refused: the settings don't name 20 different brains")
    for s in seeds:
        part2, mine = os.path.join(part2s, f"2-{s}"), os.path.join(root, str(s))
        why = lost(part2)
        brains[s] = {"why": why} if why else {x: load(mine, x) for x in ("grow", *STEPS)}
        away += [f"{s} {x}" for x, r in brains[s].items() if r is None]
    if away:
        raise SystemExit(f"not read: {len(away)} steps are missing, the first is {away[0]}")
    shown, named, unusable, used = 0, 0, 0, set()
    for s, r in brains.items():
        failed = judge(r)
        shown += not failed
        unusable += len(failed) == 1 and r.get("groups", {}).get("twin", 0) is None
        print(s, "SHOWS IT" if not failed else "not shown: " + "; ".join(failed))
        if "why" in r:
            continue
        again = [x for x in STEPS if os.path.exists(os.path.join(root, str(s), f"{x}.json.again"))]
        print("   started again from an empty home:", ", ".join(again) or "none")
        found = load(os.path.join(part2s, f"2-{s}"), "search")
        early = set(found.get("pair", ())) == {"E1", "E2"} and found["lessons"] <= nm.LESSONS
        named += early
        used |= {(r[x]["programs"], r[x]["code"]["commit"], r[x]["code"]["clean"]) for x in STEPS}
        for arm, x in r["groups"].get("arms", {}).items():
            print(f"   {arm}: {x['wrong']}, {sum(x['wrong'][:2])} of 224; a table over the same answers {x['by_a_table']}")
        order, exam, held = pr.dealt(s)
        always = pr.commoner(pr.rule(2, pr.draw(s)), order, exam, held)
        print(f"   twins {r['groups'].get('twin')}; never learned {r['fresh_48']['wrong']}, {r['fresh_48']['units_in_use']} neurons")
        print(f"   always the commoner answer {always}; the search had named the pair by {nm.LESSONS} lessons: {early}")
        print(f"   the counting program with no history needed {found['rival_a']['lessons']} lessons")
    hours = sum(r[x]["cost"]["cpu_s"] for r in brains.values() if "why" not in r for x in STEPS) / 3600
    print(f"the search had named the pair by {nm.LESSONS} lessons in {named} of {len(brains)} brains")
    print(f"not shown only because a twin gave an answer that is neither yes nor no: {unusable}")
    print(f"{hours:.1f} core-hours; programs and code {sorted(used)}")
    print(f"{shown} of {len(brains)} brains show it: " + (("SHOWN" if shown >= GO else "NOT SHOWN") if verdict else "no verdict"))


def main(argv):
    if argv[0] == "--read":
        settings = argv[3].endswith(".json")
        if settings:
            with open(argv[3], encoding="utf-8") as f:
                seeds = json.load(f)["brains"]
        show(argv[1], argv[2], seeds if settings else [int(s) for s in argv[3:]], settings)
        return
    seed, (part2, root, step) = int(argv[0]), argv[1:4]
    if step not in STEPS:
        raise SystemExit("refused: no such step")
    if seed not in pr.GO:
        if len(argv) < 5:
            raise SystemExit("refused: not a practice brain, and no reading of part 2 is given")
        with open(argv[4], encoding="utf-8") as f:
            if not nm.part_2_says_go(f.read()):
                raise SystemExit("refused: part 2 does not say go")
    if lost(part2):
        print(seed, lost(part2))
        return
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    from snn_data_lake.instruments import growth_confirm as gc

    run = ru.Run(seed, root)
    running = open(run.path(step) + ".running", "w")  # noqa: SIM115  held until this process ends
    try:
        fcntl.flock(running, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"refused: {step} of brain {seed} is running already") from None
    if os.path.exists(run.path(step)):
        print(seed, step, "done already")
        return
    set_to(seed, part2, run)
    cost, code = ru.stage1.Cost(run.path(step) + ".cost"), gc.code_identity()
    if step == "groups":
        result = do_groups(run, part2)
    else:
        empty_again(run, step)
        result = ru.do_fresh(run, 48) if step == "fresh_48" else ru.do_twin(run, step[-1])
        partner = run.read("grow")["problems"].get(step[-1], result)
        if result["units_in_use"] != partner["units_in_use"]:
            raise SystemExit(f"{step} has {result['units_in_use']} neurons, its partner {partner['units_in_use']}: once more")
    mine = [pr._sha(os.path.join(HERE, f"{m}.py"))[:12] for m in ("addition", "near_misses", "reuse")]
    result |= {"programs": " ".join(mine), "code": code, "cost": cost.total()}
    run.write(step, result)
    print(seed, step, "done")


if __name__ == "__main__":
    main(sys.argv[1:])
