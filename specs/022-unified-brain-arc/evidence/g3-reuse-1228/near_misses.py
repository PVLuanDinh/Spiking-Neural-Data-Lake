"""Must a new group be handed exactly the right old answers? (ADDITION-r2.md beside this file, its three arms and the
other recipes that need no new growth.) Reads saved recipes.json files of practice.py's part 2; no brain is taught.

usage: near_misses.py SEED RECIPES HOME OUT [READING]    four groups of 36 neurons, 48 lessons each, leaves OUT/SEED.json
       near_misses.py --read OUT SEED...       the table and what lines 1 and 2 of the rule say

READING: what twenty.py --read printed, saved. Any brain but the eight practice ones is refused unless its part 2 says go.

HOME: any saved brain home with one `gs.` problem in it. It is copied, and serves for the reservoir alone."""

import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reuse as ru  # noqa: E402

pr = ru.pr
ARMS = {
    "right": ("E1", "E2"),
    "near": ("near1", "near2"),
    "one near": ("E1", "near2"),  # reported only (A)
    "other": ("other1a", "other2a"),
}
LESSONS = 48
SECOND_E1 = 36  # a near miss with fewer of the 864 texts wrong by the right step learned the right step (B); meant: 72


def by_a_table(one, two, truth, lessons, asked):
    """Wrong answers on `asked` of the commonest label of each pair of old answers, learned from `lessons` alone. A pair
    that is even or was never seen gets the commoner label of all lessons."""
    votes = {}
    for i in lessons:
        votes.setdefault((one[i], two[i]), []).append(int(truth(i)))
    most = int(2 * sum(int(truth(i)) for i in lessons) > len(lessons))
    says = {k: most if 2 * sum(v) == len(v) else int(2 * sum(v) > len(v)) for k, v in votes.items()}
    return sum(says.get((one[i], two[i]), most) != int(truth(i)) for i in asked)


def part_2_says_go(reading):
    return re.search(r"^part 2: \d+ of 20 brains won, go \(go at 16\)$", reading, re.M) is not None


def run_brain(seed, recipes, home, group=ru.group):
    """{arm: [exam wrong, kept wrong, wrong yes, wrong no], ...} for one brain's own problem and saved answers."""
    from snn_data_lake.readout import taught_problems as tp

    plan = pr.draw(seed)
    ru.PLAN, ru.TRUTH = plan, pr.rule(2, plan)  # `ru.group` and `Run.misses` read them
    parts = [recipes["recipes"][n]["problem"] for n in ("E1", "E2")]  # the same two names in every arm
    meant = [f"gs.t{n}.{'pq'[w]}{p + 3}.{c}" for n, (w, p, c) in enumerate(plan["q2"])]
    if parts != meant:
        raise SystemExit(f"refused: the recipes are {parts}, brain {seed} has {meant}")
    said = {n: ru.table(recipes["said"][n]) for names in ARMS.values() for n in names}
    neither = sorted(n for n, row in said.items() if set(row.values()) - {0, 1})
    if neither:
        return {"why": f"{neither} have an answer that is neither yes nor no, so it can't be handed over"}
    with tempfile.TemporaryDirectory() as tmp:
        run = ru.Run(seed, tmp)
        shutil.copytree(home, os.path.join(tmp, "home"))
        brain, out = pr.opened(run, os.path.join(tmp, "home")), {}
        try:
            for arm, names in ARMS.items():
                one, two = (said[n] for n in names)
                handed = {p: {i: tp.LABELS[x] for i, x in row.items()} for p, row in zip(parts, (one, two), strict=True)}
                actor = group(brain, seed, parts, handed, run.labels(LESSONS))
                wrong = run.misses(lambda i: ru.bit(ru.ask(actor, i, parts=[handed[p][i] for p in parts])))  # noqa: B023
                table = by_a_table(one, two, ru.TRUTH, run.order[:LESSONS], run.exam + run.held)
                out[arm] = {"wrong": wrong, "by_a_table": table}
                print(seed, arm, "done", flush=True)
        finally:
            brain.close()
    by_right = {n: recipes["recipes"][n]["wrong_of_864_by_the_right_step"] for n in ("near1", "near2")}
    return {"arms": out, "by_the_right_step": by_right}


def lines(r):
    """What fails in lines 1 and 2, and the other recipes' part of line 3 (section 3 of the text)."""
    if "why" in r:
        return [r["why"]]
    arms, out = {a: x["wrong"] for a, x in r["arms"].items()}, []
    if not ru.meets(arms["right"]):
        out.append(f"1: the right answers miss the bar, {arms['right']}")
    second = [n for n, wrong in r["by_the_right_step"].items() if wrong < SECOND_E1]
    if second:
        out.append(f"2: {second} learned the right step")
    elif ru.meets(arms["near"]):
        out.append(f"2: the near misses meet the bar, {arms['near']}")
    if sum(arms["other"][:2]) - sum(arms["right"][:2]) < ru.MARGIN:
        out.append(f"3: the other recipes have {arms['other']}")
    return out


def show(out, seeds):
    away = [s for s in seeds if not os.path.exists(os.path.join(out, f"{s}.json"))]
    if away:
        raise SystemExit(f"not read: {away} missing")
    for s in seeds:
        with open(os.path.join(out, f"{s}.json"), encoding="utf-8") as f:
            r = json.load(f)
        print(s, "; ".join(lines(r)) or "lines 1, 2 and the other recipes hold", r.get("by_the_right_step"), end=" ")
        print(r["program"][:12], r["code"]["commit"][:9], "recipes", r["recipes"][:12])
        for arm, x in r.get("arms", {}).items():
            print(f"   {arm}: {x['wrong']}, {sum(x['wrong'][:2])} of 224; a table over the same answers {x['by_a_table']}")


def main(argv):
    if argv[0] == "--read":
        show(argv[1], [int(s) for s in argv[2:]])
        return
    from snn_data_lake.instruments import growth_confirm as gc

    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    seed, (recipes, home, out) = int(argv[0]), argv[1:4]
    if seed not in pr.GO:
        if len(argv) < 5:
            raise SystemExit("refused: not a practice brain, and no reading of part 2 is given")
        with open(argv[4], encoding="utf-8") as f:
            if not part_2_says_go(f.read()):
                raise SystemExit("refused: part 2 does not say go")
    with open(recipes, encoding="utf-8") as f:
        result = run_brain(seed, json.load(f), home)
    result |= {"program": pr._sha(os.path.abspath(__file__)), "reuse": ru.PROGRAM, "recipes": pr._sha(recipes)}
    result["code"] = gc.code_identity()
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"{seed}.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
