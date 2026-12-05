"""Reader for the shared driver: aggregates unit files into BOTH texts' tables
PR 48; answers re-read, PR 31). Refuses a set it cannot read honestly. Written and pinned before
any claimed seed; `selfcheck` runs it on planted rows only.

    python read.py <out_dir> [--stage1]     # every unit file of every seed in one directory
    python read.py selfcheck
"""

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drive as d  # noqa: E402

PROBLEMS = d.rr.PROBLEM_IDS
ONE_TURN = ("ii.xor", "ii.twin", "aii", "c1d", "ac1d")
GROUPS = {"one-turn": ONE_TURN, "three-turn": tuple(p for p in PROBLEMS if p not in ONE_TURN)}
LEARNERS = (0, 1, 2, 3)
EQUAL_TICKS_CAP = {1: d.E_MAX, 2: d.E_MAX // 2}  # two ticks per read: half the epochs
JOINS = (*(f"JOIN1.{s}" for s in range(7, 13)), "JOIN8")


class Refused(Exception):
    pass


def key(r):
    return (r["problem"], r["brain"], r["learner"], r["cell"], r["arm"], bool(r["shuffled"]))


def check(rows, seeds=d.SEEDS):
    """Every refusal the set owes before a table is printed. Returns rows by key."""
    if len({r.get("driver") for r in rows}) != 1:
        raise Refused("mixed driver hashes")
    if len({r.get("src") for r in rows}) != 1:
        raise Refused("mixed posed code trees")
    if rows and rows[0].get("src") != d.READER_SRC:
        raise Refused(f"posed code tree {rows[0].get('src')} is not the pin {d.READER_SRC}")
    if len({json.dumps(r.get("env"), sort_keys=True) for r in rows}) != 1:
        raise Refused("mixed native module, python or numpy")
    for r in rows:
        if r.get("dirty") is not False:
            raise Refused(f"dirty or unknown tree: {key(r)}")
        if r.get("e_max") != d.E_MAX:
            raise Refused(f"epoch cap {r.get('e_max')} is not {d.E_MAX}: {key(r)}")
        if r["brain"] not in seeds:
            raise Refused(f"brain seed outside the claimed block: {key(r)}")
    by = {}
    for r in rows:
        if key(r) in by:
            raise Refused(f"duplicate unit {key(r)}")
        by[key(r)] = r
    need = [
        (p, b, lr, c, "intact", False)
        for p in PROBLEMS
        for b in seeds
        for lr in LEARNERS
        for c in d.CELLS
    ]
    need += [(p, b, d.ENC0_LEARNER, "R1", "ENC0", False) for p in PROBLEMS for b in seeds]
    missing = [k for k in need if k not in by]
    if missing:
        raise Refused(f"{len(missing)} stage-1 units missing, first {missing[0]}")
    return by


def voids(by):
    """Seeds voided by a SAME mismatch (for every problem, in both texts) and units voided by a
    closed fault latch. An error row is NOT BOUND for its cell, kept apart from both."""
    void_seeds = set()
    for k, r in by.items():
        same = (r.get("ro") or {}).get("SAME")
        if same is not None and same != {"changed": 0, "lines_moved": 0}:
            void_seeds.add(k[1])
    void_units = {k for k, r in by.items() if r.get("fault")}
    not_bound = {k for k, r in by.items() if "error" in r}
    return void_seeds, void_units, not_bound


def solved_by(r, cap):
    return d.stable_by(r["solved"], cap)


def read_length(by, void_seeds, void_units, not_bound):
    out = {}
    bad = void_units | not_bound
    for group, problems in GROUPS.items():
        for cell in ("R2", "K1", "K2"):
            t_in = d.CELLS[cell][0]
            views, acc, epochs = {}, [], []
            for view, cap in (("equal ticks", EQUAL_TICKS_CAP[t_in]), ("equal epochs", d.E_MAX)):
                pairs = []
                for p in problems:
                    for b in d.SEEDS:
                        if b in void_seeds:
                            continue
                        for lr in LEARNERS:
                            k1, kc = (
                                (p, b, lr, "R1", "intact", False),
                                (p, b, lr, cell, "intact", False),
                            )
                            if k1 in bad or kc in bad:
                                continue
                            r1, rc = by[k1], by[kc]
                            pairs.append((b, solved_by(r1, d.E_MAX), solved_by(rc, cap)))
                            if view == "equal ticks":
                                acc.append(rc["acc"][-1] - r1["acc"][-1])
                                if pairs[-1][1] and pairs[-1][2]:
                                    epochs.append((len(r1["solved"]), len(rc["solved"])))
                views[view] = d.label(pairs)
            out[(group, cell)] = {
                "label": views["equal ticks"]["label"],
                "views": views,
                "acc_note": "accuracy at each unit's last epoch, not epoch 50; described only",
                "acc_diff_mean": statistics.fmean(acc) if acc else None,
                "acc_diff_sd": statistics.stdev(acc) if len(acc) > 1 else None,
                "epochs_median_r1_cell": (
                    statistics.median(e[0] for e in epochs),
                    statistics.median(e[1] for e in epochs),
                )
                if epochs
                else None,
                "not_bound": sorted(k for k in not_bound if k[3] == cell and k[0] in problems),
            }
    return out


def enc0_check(by, void_seeds, void_units, not_bound):
    """C: the encoder-zero unit against R1 on learner 0 shows a HARM reading is reachable."""
    pairs = []
    for p in PROBLEMS:
        for b in d.SEEDS:
            k1, ke = (
                (p, b, d.ENC0_LEARNER, "R1", "intact", False),
                (p, b, d.ENC0_LEARNER, "R1", "ENC0", False),
            )
            if b in void_seeds or {k1, ke} & (void_units | not_bound):
                continue
            pairs.append((b, solved_by(by[k1], d.E_MAX), solved_by(by[ke], d.E_MAX)))
    return d.label(pairs)


def stage2_only(table):
    """Stage 2 is chosen by rule: the cells of every contrast that reads CANDIDATE."""
    return sorted({cell for (_g, cell), v in table.items() if v["label"].startswith("CANDIDATE")})


def answers(by, void_seeds, void_units, not_bound):
    """The answers re-read's table, per problem (its r1 text at PR 31 0b834215)."""
    out = {}
    bad = void_units | not_bound
    for p in PROBLEMS:
        counted, refused = [], 0
        units = [(p, b, lr, "R1", "intact", False) for b in d.SEEDS for lr in LEARNERS]
        for k in units:
            if k[1] in void_seeds or k in bad:
                continue
            ro = by[k]["ro"]
            if any("refused" in ro[a] for a in ("NEG", "ZERO", "ENC0")):
                refused += 1  # a refused NEG, ZERO or ENC0 arm drops the unit from counted cells
                continue
            if solved_by(by[k], d.E_MAX) and ro["ENC0"]["changed"] >= 1:
                counted.append((k[1], ro))
        seeds = {}
        for b, _ro in counted:
            seeds[b] = seeds.get(b, 0) + 1
        neg = [b for b, ro in counted if ro["NEG"]["changed"] >= 1]
        zero = [b for b, ro in counted if ro["ZERO"]["changed"] >= 1]
        row = {
            "counted": len(counted),
            "counted_per_brain_seed": seeds,
            "brain_seeds": len(seeds),
            "refused": refused,
            "not_bound": sum(k in not_bound for k in units),
            "void_units": sum(k in void_units for k in units),
            "void_seed_units": sum(k[1] in void_seeds for k in units),
            "neg_rate": len(neg) / len(counted) if counted else None,
            "zero_rate": len(zero) / len(counted) if counted else None,
        }
        if len(counted) < 8 or len(seeds) < 4:
            row["label"] = "answers NOT READ"
        elif len(neg) >= 0.75 * len(counted) and all(b in neg for b, n in seeds.items() if n >= 2):
            # a refused join arm on a counted cell drops that cell from the join line only
            join_read = [ro for _b, ro in counted if not any("refused" in ro[j] for j in JOINS)]
            flips = sum(ro[j]["changed"] >= 1 for ro in join_read for j in JOINS)
            row["join_flips"], row["join_not_read"] = flips, len(counted) - len(join_read)
            if row["join_not_read"]:
                suffix = f" (join flips NOT READ on {row['join_not_read']} cells)"
            elif flips:
                suffix = ""
            else:
                suffix = " (gross wiring change only; join-sized changes flip nothing)"
            row["label"] = "REACHES ANSWERS" + suffix
        elif not neg and not zero:
            row["label"] = "NO ANSWER REACH"
        else:
            row["label"] = "MIXED"
        out[p] = row
    held = {}
    for p in ONE_TURN:
        moved = unmeasured = False
        for b in d.SEEDS:
            for lr in LEARNERS:
                k = (p, b, lr, "R1", "intact", False)
                if b in void_seeds or k in bad:
                    continue
                arms = [by[k]["ro"][a] for a in ("NEG", "ZERO")]
                unmeasured |= any("refused" in a for a in arms)
                moved |= any(a.get("changed") or a.get("lines_moved") for a in arms)
        held[p] = "VOID" if moved else "NOT MEASURED" if unmeasured else "stands"
    out["one-turn HELD BY STRUCTURE"] = held
    return out


def report(rows, seeds=d.SEEDS):
    by = check(rows, seeds)
    vs, vu, nb = voids(by)
    table = read_length(by, vs, vu, nb)
    return {
        "void_seeds": sorted(vs),
        "void_units": len(vu),
        "not_bound": len(nb),
        "read_length": {f"{g} {c}": v for (g, c), v in table.items()},
        "enc0_vs_r1": enc0_check(by, vs, vu, nb),
        "stage2_only": stage2_only(table),
        "answers": answers(by, vs, vu, nb),
    }


def _planted():
    """A complete stage-1 set: R1 solves every three-turn unit and no one-turn unit; R2 solves
    one-turn units early (in equal ticks too) on learners 0-1; K2 solves one-turn units late
    (equal epochs only); NEG flips one answer on every three-turn unit; joins flip nothing."""
    rows = []
    env = {"native": {"_native.pyd": "n"}, "numpy": "2", "python": "3"}
    base = {"driver": "x", "src": d.READER_SRC, "dirty": False, "e_max": d.E_MAX}
    base.update(shuffled=False, env=env)
    early, late, never = [False] * 5 + [True] * 10, [False] * 60 + [True] * 10, [False] * 100
    for p in PROBLEMS:
        one = p in ONE_TURN
        for b in d.SEEDS:
            for lr in LEARNERS:
                for cell in d.CELLS:
                    if cell == "R1":
                        s = never if one else early
                    elif cell == "R2" and one and lr < 2:
                        s = early
                    elif cell == "K2" and one and lr < 2:
                        s = late
                    else:
                        s = never if one else early
                    r = {
                        **base,
                        "problem": p,
                        "brain": b,
                        "learner": lr,
                        "cell": cell,
                        "arm": "intact",
                        "solved": s,
                        "acc": [0.5] * len(s),
                        "fault": None,
                    }
                    if cell in ("R1", "R2"):
                        r["ro"] = {
                            "SAME": {"changed": 0, "lines_moved": 0},
                            "ZERO": {"changed": 0, "lines_moved": 0},
                        }
                    if cell == "R1":
                        r["ro"].update(
                            NEG={"changed": 0 if one else 1, "lines_moved": 0 if one else 9},
                            ENC0={"changed": 3, "lines_moved": 99},
                            **{j: {"changed": 0, "lines_moved": 0} for j in JOINS},
                        )
                    rows.append(r)
            rows.append(
                {
                    **base,
                    "problem": p,
                    "brain": b,
                    "learner": d.ENC0_LEARNER,
                    "cell": "R1",
                    "arm": "ENC0",
                    "solved": never,
                    "acc": [0.0] * 100,
                    "fault": None,
                }
            )
    return rows


def selfcheck():
    import copy

    rep = report(_planted())
    rl = rep["read_length"]
    assert rl["one-turn R2"]["label"] == "CANDIDATE EFFECT", rl["one-turn R2"]
    assert rl["one-turn K2"]["views"]["equal epochs"]["label"] == "CANDIDATE EFFECT"
    assert rl["one-turn K2"]["label"] == "NO SIGNAL (unpowered)"  # late solves miss epoch 50
    assert rl["one-turn K1"]["label"] == "NO SIGNAL (unpowered)"
    assert rl["three-turn R2"]["label"] == "NO SIGNAL (unpowered)"  # all ties
    assert rep["stage2_only"] == ["R2"]
    assert rep["enc0_vs_r1"]["label"] == "CANDIDATE HARM", rep["enc0_vs_r1"]  # HARM is reachable
    a = rep["answers"]
    assert a["i.S1C0"]["label"].startswith("REACHES ANSWERS (gross"), a["i.S1C0"]
    assert a["i.S1C0"]["counted_per_brain_seed"] == {b: 4 for b in d.SEEDS}
    assert a["ii.xor"]["label"] == "answers NOT READ"
    assert set(a["one-turn HELD BY STRUCTURE"].values()) == {"stands"}
    # every answers label has a planted reachable red, one three-turn problem each
    rows = _planted()
    for r in rows:
        ro, p, b, lr = r.get("ro"), r["problem"], r["brain"], r["learner"]
        if r["cell"] != "R1" or r["arm"] != "intact":
            continue
        if p == "i.S0C0":
            ro["NEG"]["changed"] = 0  # nothing flips: NO ANSWER REACH
        elif p == "i.S0C1" and lr % 2:
            ro["NEG"]["changed"] = 0  # half the cells flip: MIXED
        elif p == "U" and b == d.SEEDS[0]:
            ro["NEG"]["changed"] = 0  # 28/32 flip, but one 4-cell seed none: MIXED
        elif p == "i.S1C1" and b == d.SEEDS[0] and lr == 0:
            ro["JOIN8"]["changed"] = 1  # a join flips: no suffix
        elif p == "U_S" and b == d.SEEDS[0] and lr == 0:
            ro["JOIN1.7"] = {"refused": "planted"}  # one join arm refused on a counted cell
        elif p == "ii.twin" and b == d.SEEDS[0] and lr == 0:
            ro["NEG"] = {"refused": "planted"}
    a = report(rows)["answers"]
    assert a["i.S0C0"]["label"] == "NO ANSWER REACH", a["i.S0C0"]
    assert a["i.S0C1"]["label"] == "MIXED", a["i.S0C1"]
    assert a["U"]["label"] == "MIXED" and a["U"]["neg_rate"] == 28 / 32, a["U"]
    assert a["i.S1C1"]["label"] == "REACHES ANSWERS", a["i.S1C1"]
    assert a["U_S"]["label"] == "REACHES ANSWERS (join flips NOT READ on 1 cells)", a["U_S"]
    assert a["one-turn HELD BY STRUCTURE"]["ii.twin"] == "NOT MEASURED"
    assert a["ii.twin"]["refused"] == 1
    # voids and NOT BOUND
    rows = _planted()
    for r in rows:
        if r["brain"] == d.SEEDS[0] and r["cell"] == "R1" and r["arm"] == "intact":
            r["ro"]["SAME"] = {"changed": 1, "lines_moved": 0}
            break
    rep = report(rows)
    assert rep["void_seeds"] == [d.SEEDS[0]]
    assert rep["answers"]["i.S1C0"]["counted"] == 28  # 7 seeds x 4 learners: one seed void for all
    rows = _planted()
    for r in rows:
        if r["problem"] == "ii.xor" and r["cell"] == "R2" and r["learner"] == 0:
            r.pop("solved"), r.pop("acc"), r.pop("ro")
            r["error"] = "PosedRefused: planted"
        if r["problem"] == "i.S0C0" and r["cell"] == "R1" and r["arm"] == "intact":
            r["fault"] = "planted"
        if (
            r["problem"] == "aii"
            and r["cell"] == "R1"
            and r["arm"] == "intact"
            and r["learner"] == 1
        ):
            r["ro"]["ZERO"]["lines_moved"] = 1
    rep = report(rows)
    assert len(rep["read_length"]["one-turn R2"]["not_bound"]) == 8
    assert rep["answers"]["i.S0C0"]["label"] == "answers NOT READ"  # every unit's latch closed
    assert rep["answers"]["one-turn HELD BY STRUCTURE"]["aii"] == "VOID"
    assert (
        rep["answers"]["i.S0C0"]["void_units"] == 32 and rep["answers"]["ii.xor"]["not_bound"] == 0
    )
    # refusals
    for mutate, why in (
        (lambda rs: rs[0].update(dirty=True), "dirty"),
        (lambda rs: rs[0].update(driver="z"), "mixed driver"),
        (lambda rs: rs[0].update(e_max=50), "epoch cap"),
        (lambda rs: rs.append(copy.deepcopy(rs[0])), "duplicate"),
        (lambda rs: rs.pop(), "missing"),
        (lambda rs: rs[0].update(brain=1), "outside"),
        (lambda rs: [r.update(src="y") for r in rs], "not the pin"),
        (lambda rs: rs[0].update(env={"native": {}}), "mixed native"),
    ):
        rows = _planted()
        mutate(rows)
        try:
            report(rows)
        except Refused as exc:
            assert why in str(exc), (why, exc)
        else:
            raise AssertionError(f"not refused: {why}")
    print("reader selfcheck ok")


def main(argv):
    rows = [json.loads(f.read_text()) for f in sorted(Path(argv[0]).glob("*.json"))]
    stage2 = [r for r in rows if r.get("stage") == 2]
    rep = report([r for r in rows if r.get("stage") != 2])
    rep["stage2_units"] = len(stage2)
    print(json.dumps(rep, indent=1, sort_keys=True, default=str))


if __name__ == "__main__":
    selfcheck() if sys.argv[1] == "selfcheck" else main(sys.argv[1:])
