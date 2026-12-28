"""Does a brain that learned A and B learn "A and B" sooner? (DESIGN-r2.md beside this file, part 12 of the unbuilt
list, PLAN-FINAL row G3's reuse contract.) Practice on used seeds, throwaway homes, never evidence.

usage: reuse.py SEED ROOT STEP     one step of one seed (STEPS below, in order)
       reuse.py --read ROOT        the table and the rule of section 4, once every step of every seed is there

Every step is a process of its own and leaves ROOT/SEED/STEP.json; a step whose file exists does nothing. `grow`,
`twin_A`, `twin_B` and the `fresh` steps go on in their own homes after a stop. An item is (p, q, r1, r2, r3).
practice.py and stage1.py (the old-answers practice, read by C and D) are imported unchanged."""

import itertools
import json
import os
import random
import resource
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("OLD_ANSWERS", HERE))  # the folder that holds practice.py and stage1.py
import practice as pr  # noqa: E402
import stage1  # noqa: E402

PRACTICE = "58702827573a"
if not pr.PROGRAMS["practice"].startswith(PRACTICE):
    raise SystemExit(f"refused: practice.py is not {PRACTICE}")
SEEDS = (9923, 9938, 9953, 9983)
#: name: (its id, (0 for p or 1 for q, place, split)), from the signed set of brain25/DESIGN-r2.md
OLD = {
    "A": ("gs.t0.q3.9", (1, 0, 9)),
    "B": ("gs.t1.p5.4", (0, 2, 4)),
    "C": ("gs.t2.q4.3", (1, 1, 3)),
    "D": ("gs.t4.p4.2", (0, 1, 2)),
}
PLAN = {"q2": [OLD["A"][1], OLD["B"][1]]}  # practice.py's form of "both"
CURVE, DECIDING, MOST = (8, 16, 24, 32, 48, 64, 96, 128), 48, 128
FRESH = (48, 64, 128)  # lessons of the brain that never learned A and B
MARGIN, DRAWS = 20, 5
GROUP_PLACE = {s: 9908 + k for k, s in enumerate(SEEDS)}  # positions of the group's units; used seeds
LIMIT_H = 18.0  # core-hours over all seeds: no further step starts
STEPS = (
    "grow", "answers", "groups", "in_brain", "twin_A", "twin_B", "twin_groups",
    "fresh_48", "fresh_64", "fresh_128", "same_teaching",
)  # fmt: skip
HIDDEN = ("said", "quiet", "program", "code", "cost", "problems")  # not printed
AT_PARTNER = "stopped at its partner's size"
TRUTH = pr.rule(2, PLAN)
PROGRAM = pr._sha(os.path.abspath(__file__))


class PartnerSize(BaseException):
    """Not an Exception: growth counts those as crashes of the problem."""


class Run:
    def __init__(self, seed, root):
        self.seed, self.dir = seed, os.path.join(os.path.realpath(root), str(seed))
        self.order, self.exam, self.held = pr.dealt(seed)
        os.makedirs(self.dir, exist_ok=True)

    def path(self, name):
        return os.path.join(self.dir, f"{name}.json")

    def read(self, name):
        with open(self.path(name), encoding="utf-8") as f:
            return json.load(f)

    def write(self, name, value):
        with open(self.path(name) + ".new", "w", encoding="utf-8") as f:
            json.dump(value, f, indent=1)
        os.replace(self.path(name) + ".new", self.path(name))

    def home(self, name):
        return os.path.join(self.dir, f"home.{name}")

    def copy(self, name):
        """A fresh copy of the reuse brain's home; an earlier copy of this step is thrown away."""
        shutil.rmtree(self.home(name), ignore_errors=True)
        shutil.copytree(self.home("grow"), self.home(name))
        return self.home(name)

    def misses(self, answer):
        """[wrong of the 128 exam texts, wrong of the 96 kept ones, a wrong yes, a wrong no]. An answer that is
        neither yes nor no is wrong and counts in the first two alone."""
        said = [(answer(i), int(TRUTH(i))) for i in self.exam + self.held]
        by_text = [said[: len(self.exam)], said[len(self.exam) :]]
        return [sum(a != t for a, t in some) for some in by_text] + [said.count((1, 0)), said.count((0, 1))]

    def labels(self, n):
        return {i: int(TRUTH(i)) for i in self.order[:n]}


def meets(wrong):
    """The signed bar: 2 of 128 exam texts, 4 of all 224, 2 of the 96 kept questions."""
    return wrong[0] <= 2 and pr.within_bar(wrong[:2])


def bit(said):
    """0 or 1 for the reader's no and yes, -1 for anything else."""
    from snn_data_lake.readout import taught_problems as tp

    return tp.LABELS.index(said) if said in tp.LABELS else -1


def ask(actor, item, **kw):
    return actor.read_held([[pr.words(item), "probe", None]], **kw)


# ---- growing -------------------------------------------------------------------------------------------------
def taught(brain, pid, seed, most=None):
    """Growth's own rules until it ends. `most`: it also ends before a unit more than that is grown."""
    from snn_data_lake.growth.growth_loop import GrowthLoop
    from snn_data_lake.instruments import shared_home as sh

    real, stopped = GrowthLoop._may_grow, False

    def may_grow(self, rec):
        if rec.spend_units >= most:
            raise PartnerSize
        return real(self, rec)

    if most is not None:
        GrowthLoop._may_grow = may_grow
    try:
        sh.teach(brain, pid, seed, **pr.SETTING)
    except PartnerSize:
        stopped = True
    finally:
        GrowthLoop._may_grow = real
    out = {"problem": pid, **sh.outcome(brain, pid)}
    return out | {"result": AT_PARTNER} if stopped else pr.ended(out)


def do_grow(run):
    """A, B, C, D in one brain, each until it is solved."""
    brain, rows = pr.opened(run, run.home("grow")), {}
    try:
        for name, (pid, _) in OLD.items():
            rows[name] = taught(brain, pid, run.seed)
            print(name, rows[name], flush=True)
            if rows[name]["result"] != "passed":
                break
    finally:
        brain.close()
    return {"solved": len(rows) == 4 and all(r["result"] == "passed" for r in rows.values()), "problems": rows}


def shuffled(name, seed):
    """{item: 0 or 1}: the right answers of one old problem dealt out again among all 864 texts."""
    says = pr.step(*OLD[name][1])
    right = [says(i) for i in pr.TEXTS]
    mixed = random.Random(f"reuse:shuffled:{name}:{seed}").sample(right, len(right))
    return dict(zip(pr.TEXTS, mixed, strict=True))


def do_twin(run, name):
    """`name` grown the same way with shuffled answers, alone in a home, to its partner's number of units."""
    from snn_data_lake.readout import taught_problems as tp

    pid, says = OLD[name][0], shuffled(name, run.seed)
    tp.GS_PROBLEMS[pid] = tp.EXAM_PROBLEMS[pid] = tp.Problem(
        pid, "combo", family=tp.GS, labelling=lambda *i: says[i]
    )
    most = run.read("grow")["problems"][name]["units_spent"]
    brain = pr.opened(run, run.home(f"twin_{name}"))
    try:
        out = taught(brain, pid, run.seed, most)
        actor = brain._g9_actors[pid]
        out["said"] = [ask(actor, i) for i in pr.TEXTS]
        out["wrong_on_its_lessons"] = sum(
            bit(ask(actor, i)) != says[i] for i in tp.GS_PROBLEMS[pid].items(run.seed, "teach")
        )
        return out
    finally:
        brain.close()


def do_fresh(run, n):
    """A brain that never learned A or B grows its own units for A+B, on `n` lessons."""
    pid = pr.register(2, PLAN, run.order[:n])
    brain = pr.opened(run, run.home(f"fresh_{n}"))
    try:
        out = taught(brain, pid, run.seed)
        actor = brain._g9_actors[pid]
        return out | {"lessons": n, "wrong": run.misses(lambda i: bit(ask(actor, i)))}
    finally:
        brain.close()


# ---- the answers of the old problems, and the search ---------------------------------------------------------
def off_sets(units, seed):
    """{name: unit ids to switch off}. `units`: {old problem: its ids, in birth order}. Both sides the same size:
    the larger loses its last batches. Then DRAWS seeded draws of half the batches of A and B (B's word: switching
    off C and D costs nothing by construction, so they need no more draws)."""
    used, other = (units["A"] + units["B"], units["C"] + units["D"])
    size = min(len(used), len(other))
    out = {"used": used[:size], "other": other[:size]}
    batches = [used[k : k + 9] for k in range(0, size, 9)]
    for d in range(DRAWS):
        drawn = random.Random(f"reuse:off:{seed}:{d}").sample(batches, len(batches) // 2)
        out[f"used_half_{d}"] = sorted(i for b in drawn for i in b)
    return out


def do_answers(run):
    """What A, B, C and D say to all 864 texts, what A and B say with units off, and the pair the search ends with."""
    from snn_data_lake.readout import taught_problems as tp

    if not run.read("grow")["solved"]:
        return {"why": "A, B, C or D was not solved"}
    brain = pr.opened(run, run.copy("answers"))
    try:
        actors = {name: brain._g9_actors[pid] for name, (pid, _) in OLD.items()}
        said = {name: [ask(a, i) for i in pr.TEXTS] for name, a in actors.items()}
        units = {name: list(a.segment_ids()) for name, a in actors.items()}
        off, asked = off_sets(units, run.seed), run.exam + run.held
        side = {"A": "used", "B": "used", "C": "other", "D": "other"}
        quiet = {
            key: {
                name: [
                    brain.read_part_d_episode(
                        OLD[name][0], [tp.Turn(pr.words(i), "probe", None)], silenced=[i for i in ids if i in units[name]], **pr.masks(actors[name])
                    )
                    for i in asked
                ]
                for name in (OLD if key in side.values() else "AB")
            }
            for key, ids in off.items()
        }
    finally:
        brain.close()
    known = {name: dict(zip(pr.TEXTS, map(bit, row), strict=True)) for name, row in said.items()}
    found = pr.search(known, TRUTH, run.order)
    rules = {n: pr.step(*s) for n, (_, s) in OLD.items()}
    wrong = {n: sum(known[n][i] != rules[n](i) for i in pr.TEXTS) for n in OLD}
    own = {}  # A's word: does the switch work? Each old problem by its own rule, its own side on and off
    for n in OLD:
        silent = dict(zip(asked, map(bit, quiet[side[n]][n]), strict=True))
        own[n] = [sum(says(i) != rules[n](i) for i in asked) for says in (known[n].get, silent.get)]
    return {
        "said": said,
        "quiet": quiet,
        "units": {n: len(u) for n, u in units.items()},
        "off": {k: len(v) for k, v in off.items()},
        "wrong_of_864": wrong,
        "own_wrong_of_224_on_and_off": own,
        "search": found,
    }


# ---- the groups ------------------------------------------------------------------------------------------------
def group(brain, seed, parts, said, labels):
    """A group of 36 neurons beside the brain, handed the answers `said` ({part id: {item: answer}}), taught `labels`
    for 25 rounds. The lesson and the reads are the brain's own (`PosedActor.effect`, `read_held`)."""
    from snn_data_lake.growth.pairs_group import pairs_factory
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    pid = pr.register(2, PLAN, labels)
    factory = pairs_factory(brain, pr.group_start(brain, pid, seed, parts))
    actor = pp.PosedActor(factory, {}, brain._reservoir_of)
    offsets, by_text = factory["composite"]["offsets"], {pr.words(i): i for i in labels}
    for n, epoch in enumerate(tp.GS_PROBLEMS[pid].teach_epochs(seed, pr.ROUNDS)):
        for m, (turn,) in enumerate(epoch):
            item = by_text[turn.text]
            actor.effect(
                {
                    "op": "teach",
                    "problem_id": pid,
                    "turns": [[turn.text, turn.role, tp.LABELS[labels[item]]]],
                    "shifted_label": None,
                    **pr.masks(actor),
                    "part_events": [f"handed:{p}" for p in parts],
                    "part_solved": [True] * len(parts),
                    "delivered": [[f"{p}:{said[p][item]}", o] for p, o in zip(parts, offsets, strict=True)],
                },
                event_id=f"{n}-{m}",
            )
    return actor


def curve(run, brain, names, said):
    """{lessons: `Run.misses`}: a new group for each number of lessons."""
    parts = [OLD[n][0] for n in names]
    told, out = {OLD[n][0]: said[n] for n in names}, {}
    for n in CURVE:
        actor = group(brain, run.seed, parts, told, run.labels(n))
        out[str(n)] = run.misses(lambda i: bit(ask(actor, i, parts=[told[p][i] for p in parts])))  # noqa: B023
        print(names, n, out[str(n)], flush=True)
    return out


def table(row):
    return dict(zip(pr.TEXTS, row, strict=True))


def do_groups(run):
    """The curves of the reuse group (hears A and B) and of the other history (hears C and D)."""
    old = run.read("answers")
    if "why" in old:
        return old
    said = {n: table(row) for n, row in old["said"].items()}
    brain = pr.opened(run, run.copy("groups"))
    try:
        return {"reuse": curve(run, brain, "AB", said), "other": curve(run, brain, "CD", said)}
    finally:
        brain.close()


def do_twin_groups(run):
    """The curve of the group that hears the shuffled twin's A and B. The brain is there for the reservoir alone."""
    if not run.read("grow")["solved"]:
        return {"why": "A, B, C or D was not solved"}
    said = {n: table(run.read(f"twin_{n}")["said"]) for n in "AB"}
    brain = pr.opened(run, run.copy("twin_groups"))
    try:
        return {"twin": curve(run, brain, "AB", said)}
    finally:
        brain.close()


def do_in_brain(run):
    """The reuse group born in the brain, 48 lessons: does it answer as the one beside it, do A to D keep their
    answers, and what do units switched off cost."""
    from snn_data_lake.readout import taught_problems as tp

    old = run.read("answers")
    if "why" in old:
        return old
    parts, labels = [OLD[n][0] for n in "AB"], run.labels(DECIDING)
    said = {OLD[n][0]: table(old["said"][n]) for n in "AB"}
    brain = pr.opened(run, run.copy("in_brain"))
    asked = run.exam + run.held

    def kept():
        return {
            n: [
                brain.held_output_record(pid)["digest"],
                [ask(brain._g9_actors[pid], i) for i in tp.GS_PROBLEMS[pid].items(run.seed, "future")],
                [ask(brain._g9_actors[pid], i) for i in asked],
            ]
            for n, (pid, _) in OLD.items()
        }

    try:
        beside = group(brain, run.seed, parts, said, labels)
        pid = pr.register(2, PLAN, labels)
        before = kept()
        actor = pr.born_group(brain, pid, run.seed, parts, GROUP_PLACE[run.seed], lambda start: None)
        pr.teach_group(brain, pid, run.seed, parts, labels)
        fresh = pr.ask_group(brain, pid)
        answers = [fresh(i) for i in asked]
        handed = [bit(ask(beside, i, parts=[said[p][i] for p in parts])) for i in asked]
        quiet = {}
        for key, row in old["quiet"].items():
            told = dict(zip(asked, zip(row["A"], row["B"], strict=True), strict=True))
            quiet[key] = run.misses(lambda i, t=told: bit(ask(actor, i, parts=list(t[i]))))
        return {
            "wrong": run.misses(dict(zip(asked, answers, strict=True)).get),
            "beside_answers_the_same": answers == handed,
            "old_answers_kept": kept() == before,
            "new_neurons": len(actor.segment_ids()),
            "quiet": quiet,
        }
    finally:
        brain.close()


def do_same_teaching(run):
    """Report only: no history, all the lessons on A+B itself. As many hand-placed neurons as the reuse brain used
    for A, B and the group, taught 256 more texts than the 48; the best that today's reader does with them."""
    if not run.read("grow")["solved"]:
        return {"why": "A, B, C or D was not solved"}
    away = {*run.exam, *run.held, *run.order[:DECIDING]}
    more = random.Random(f"reuse:same:{run.seed}").sample([i for i in pr.TEXTS if i not in away], 256)
    labels = {i: int(TRUTH(i)) for i in (*run.order[:DECIDING], *more)}
    rows = run.read("grow")["problems"]
    units = rows["A"]["units_in_use"] + rows["B"]["units_in_use"] + 36
    pid = pr.register(2, PLAN)
    brain = pr.opened(run, run.copy("same_teaching"))
    try:
        actor = pr.plain(brain, run.seed, pid, (0, 1, 2, 4), units, labels)
        return {"units": units, "lessons": len(labels), "wrong": run.misses(lambda i: bit(ask(actor, i)))}
    finally:
        brain.close()


DO = {
    "grow": do_grow,
    "answers": do_answers,
    "groups": do_groups,
    "in_brain": do_in_brain,
    "twin_A": lambda run: do_twin(run, "A"),
    "twin_B": lambda run: do_twin(run, "B"),
    "twin_groups": do_twin_groups,
    "fresh_48": lambda run: do_fresh(run, 48),
    "fresh_64": lambda run: do_fresh(run, 64),
    "fresh_128": lambda run: do_fresh(run, 128),
    "same_teaching": do_same_teaching,
}


# ---- the rule --------------------------------------------------------------------------------------------------
def first_met(curve_):
    """The fewest lessons from which on every point of the curve meets the bar, or None."""
    good = None
    for n in reversed(CURVE):
        if not meets(curve_[str(n)]):
            break
        good = n
    return good


def twin_sizes(r):
    """{old problem: (its units in use, its twin's)}. A batch lost to a stop shows here (reviewers E and F)."""
    return {n: (r["grow"]["problems"][n]["units_in_use"], r[f"twin_{n}"]["units_in_use"]) for n in "AB"}


def judge(r):
    """[what failed] by section 4 of DESIGN-r2.md; empty: this brain reuses what it learned. `r`: {step: result}."""
    if not r["grow"]["solved"]:
        return ["A, B, C or D was not solved"]
    at, out = str(DECIDING), []
    found, ours = r["answers"]["search"], r["groups"]["reuse"][at]
    if tuple(found.get("pair", ())) != ("A", "B") or found["lessons"] > DECIDING:
        out.append(f"the search ended with {found.get('pair', found['end'])} at {found['lessons']} lessons")
    if not meets(ours):
        out.append(f"the reuse group misses the bar: {ours}")

    def ahead(wrong):
        return sum(wrong[:2]) - sum(ours[:2]) >= MARGIN

    fresh = r["fresh_48"]["wrong"]
    if meets(fresh) or not ahead(fresh):
        out.append(f"no speed-up: the brain that never learned A and B has {fresh}")
    for arm, wrong in (("shuffled twin", r["twin_groups"]["twin"][at]), ("other history", r["groups"]["other"][at])):
        if not ahead(wrong):
            out.append(f"more units, not what they learned: the {arm} has {wrong}")
    quiet = r["in_brain"]["quiet"]
    if sum(quiet["used"][:2]) - sum(quiet["other"][:2]) < MARGIN:
        out.append(f"switching off A and B costs {quiet['used']}, C and D {quiet['other']}")
    own = r["answers"]["own_wrong_of_224_on_and_off"]
    dead = [n for n, (on, off) in own.items() if off - on < MARGIN]
    if dead:
        out.append(f"void: switching off their own units does not break {dead}: {own}")
    sizes = twin_sizes(r)
    if any(partner != twin for partner, twin in sizes.values()):
        out.append(f"void: a twin has not its partner's number of units: {sizes}")
    if not r["in_brain"]["old_answers_kept"]:
        out.append("A, B, C or D changed its answers")
    if not r["in_brain"]["beside_answers_the_same"] or r["in_brain"]["wrong"] != ours:
        out.append("void: the group beside the brain does not answer as the one in it")
    return out


def show(root):
    """The verdict of every brain. A never-learned brain at 64 or 128 lessons may be missing: `judge` doesn't use it."""
    results, codes = {}, set()
    for seed in SEEDS:
        folder = os.path.join(root, str(seed))
        away = [s for s in STEPS if not os.path.exists(os.path.join(folder, f"{s}.json"))]
        if away:
            print(f"planned, not run (core-hours): {seed} {away}")
        if set(away) - {"fresh_64", "fresh_128"}:
            print(f"not complete: {seed} lacks {away}")
            return None
        results[seed] = {}
        for s in (s for s in STEPS if s not in away):
            with open(os.path.join(folder, f"{s}.json"), encoding="utf-8") as f:
                results[seed][s] = json.load(f)
            codes.add((results[seed][s]["program"], results[seed][s]["code"]["commit"], results[seed][s]["code"]["clean"]))
    yes = 0
    for seed, r in results.items():
        failed = judge(r)
        yes += not failed
        void = any(line.startswith("void") for line in failed)
        print(f"{seed}: {'REUSE' if not failed else ('VOID: ' if void else 'NOT SHOWN: ') + '; '.join(failed)}")
        if r["grow"]["solved"]:
            both = r["same_teaching"]  # straight under the verdict, whichever way it falls (A)
            end = "meets the bar too: the history moved the lessons, it saved none" if meets(both["wrong"]) else "misses the bar"
            print(f"   all {both['lessons']} lessons on A+B itself, {both['units']} neurons, no history: {both['wrong']}, {end}")
            print("   always the commoner answer:", pr.commoner(TRUTH, Run(seed, root).order, *pr.dealt(seed)[1:]))
            curves = r["groups"] | r["twin_groups"]
            bars = {k: first_met(curves[k]) for k in ("reuse", "other", "twin")}
            ran = [n for n in FRESH if f"fresh_{n}" in r]
            good = [meets(r[f"fresh_{n}"]["wrong"]) for n in ran]
            bars[f"never learned ({ran} only)"] = next((n for k, n in enumerate(ran) if all(good[k:])), None)
            print("   lessons to the bar:", bars)
            print("   (the never-learned brain's growth stops on a pass of the 128 exam texts it is judged on: its advantage)")
            print("   units of A and B and of their twins:", twin_sizes(r))
        for s, x in r.items():
            kept = {k: v for k, v in x.items() if k not in HIDDEN or (s, k) == ("in_brain", "quiet")}
            print(f"   {s}: {kept}; {x['cost']['cpu_s'] / 3600:.2f} core-hours")
    hours = sum(x["cost"]["cpu_s"] for r in results.values() for x in r.values()) / 3600
    print(f"with the processes that were stopped: {spent(root):.1f} core-hours")
    print(f"{yes} of {len(SEEDS)} brains reuse what they learned; {hours:.1f} core-hours; programs and code: {sorted(codes)}")
    return results


def spent(root):
    """Core-hours of every process so far, also of steps that were stopped."""
    most = {}
    for seed, step in itertools.product(SEEDS, STEPS):
        path = os.path.join(root, str(seed), f"{step}.json.cost")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    row = json.loads(line)
                    most[path, row["process"]] = row["cpu_s"]
    return sum(most.values()) / 3600


def main(argv):
    if argv[0] == "--read":
        show(argv[1])
        return
    seed, root, name = int(argv[0]), argv[1], argv[2]
    if seed not in SEEDS or name not in STEPS:
        raise SystemExit("refused: another seed or step")
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    run = Run(seed, root)
    if os.path.exists(run.path(name)):
        print(f"{name}: done already")
        return
    if spent(root) > LIMIT_H:
        raise SystemExit(f"stopped: {LIMIT_H} core-hours are used; ask before going on")
    from snn_data_lake.instruments import growth_confirm as gc

    cost, code = stage1.Cost(run.path(name) + ".cost"), gc.code_identity()
    result = DO[name](run)
    result |= {"program": PROGRAM, "code": code, "cost": cost.total()}
    result["peak_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    run.write(name, result)


if __name__ == "__main__":
    main(sys.argv[1:])
