# distinct-from: instruments/paired_contrast.py -- the plan's paired t and sign-flip FPR; this imports paired_t and adds P9e's two-stage reading rules, Holm and reds around it
# distinct-from: instruments/aii_o6_design.py -- an exact binomial sequential design; this imports cp_upper for part B's tail bar only
"""P9e: one reader and one growth form, the two-stage A/B reading (PREREG-P9E-DRAFT.md d1, UNCERTIFIED, not frozen).

An instrument, not a mechanism. It READS per-seed rows that the arm runners write; it runs no arm. The runners
are the draft's section 6 (S1-M adaptor, GF-W/GF-C, the decision-2 guard: not buildable today). Every rule
below is the draft's, cited by section; nothing here sets a number the draft marks OWED -- those come in as
arguments and a missing one refuses.

Stage 1 (s1): per reader arm, per judged rung (256, 2048, 16384; 65536 report-only), from rows
  {seed, plain_drop, twin_drop, b_acc, crashed, teach_cap_cut}:
    TAIL bar   one-sided 95% Clopper-Pearson upper bound of share(plain_drop > 0.10) <= 0.05
    MEAN bar   one-sided 95% t upper bound of the mean plain drop <= 0.05
    B learned  mean b_acc >= 0.90           } either missing -> the rung is NOT READ, never a pass
    TEETH      mean twin >= 0.30, lower bound > 0.05 }
    VOID       more than 5% of a rung's seeds crashed (s1.3)
  binding = largest judged rung with every rung below it PASS; outcome per s1.4.
Stage 2 (s2): refused (P9eRefused, red code) unless its preconditions hold (s2.1); per problem and form, D_pre and
  D_rand as G3's PASS rule (paired one-sided t, mean >= the L4 floor), Holm over the frozen contrast count (J4),
  outcome per s2.5.

Bare invocation is the self-check: each red's planted case must fire and the clean twin must not.
"""

import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

from snn_data_lake.instruments.aii_o6_design import cp_upper
from snn_data_lake.instruments.paired_contrast import paired_t
from snn_data_lake.instruments.pool_selection import _t_cdf, t_quantile

JUDGED_RUNGS = (256, 2048, 16384)
REPORT_RUNGS = (65536,)
TAIL_DROP, TAIL_SHARE = 0.10, 0.05  # part B s1.3
MEAN_BAR = 0.05  # ladder
B_LEARNED = 0.90
TEETH_MEAN, TEETH_LB = 0.30, 0.05
CRASH_SHARE = 0.05
ALPHA = 0.05
READERS = {"S1-E": "E.S1", "S1-M": "label_margin_v1"}
INCUMBENT_READER = "S1-M"  # J1
INCUMBENT_FORM = "GF-R"  # J3
FORMS = ("GF-W", "GF-R", "GF-C")
WORDING_SHARE = 6 / 8  # G3: "fewer neurons" only when both arms solve on at least 6 of 8 seeds
HOLD_FINDINGS = {"SUPERLINEAR", "DENSE"}  # J6


class P9eRefused(Exception):
    """A red fired: the stage does not start, or its read is VOID. args[0] is the red code."""


def _t(s):
    return datetime.fromisoformat(s)


def _mean_sd(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, (math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0)


def _bounds(xs):
    """(mean, sd, one-sided 95% lower, one-sided 95% upper) of xs."""
    m, sd = _mean_sd(xs)
    h = t_quantile(1 - ALPHA, len(xs) - 1) * sd / math.sqrt(len(xs)) if len(xs) > 1 else math.inf
    return m, sd, m - h, m + h


# ---------------------------------------------------------------- stage 1


def read_rung(rows):
    """One arm at one rung (s1.3). Report-only cells sit beside the status, never in it."""
    n = len(rows)
    crashed = sum(1 for r in rows if r["crashed"])
    if n == 0 or crashed / n > CRASH_SHARE:
        return {"status": "VOID", "n": n, "crashed": crashed}
    done = [r for r in rows if not r["crashed"]]
    plain = [r["plain_drop"] for r in done]
    tails = sum(1 for d in plain if d > TAIL_DROP)
    tail_ub = cp_upper(tails, len(plain))
    pm, psd, _, pub = _bounds(plain)
    tm, _, tlb, _ = _bounds([r["twin_drop"] for r in done])
    b_acc = sum(r["b_acc"] for r in done) / len(done)
    out = {
        "n": n,
        "crashed": crashed,
        "tails": tails,
        "tail_ub": tail_ub,
        "plain_mean": pm,
        "plain_sd": psd,
        "plain_ub": pub,
        "twin_mean": tm,
        "twin_lb": tlb,
        "b_acc_mean": b_acc,
        "largest_drop": max(plain),
        "over_020": sum(1 for d in plain if d > 0.20),
        "over_025": sum(1 for d in plain if d > 0.25),
    }
    if b_acc < B_LEARNED or tm < TEETH_MEAN or tlb <= TEETH_LB:
        out["status"] = "NOT_READ"
    else:
        out["status"] = "PASS" if tail_ub <= TAIL_SHARE and pub <= MEAN_BAR else "FAIL"
    return out


def binding(rungs):
    """The largest judged rung with every judged rung below it PASS (ladder claim binding); None if 256 fails."""
    bound = None
    for r in JUDGED_RUNGS:
        if rungs.get(r, {}).get("status") != "PASS":
            break
        bound = r
    return bound


def _arm_reds(name, arm, part_b, dev_seeds):
    """R6, R10, R11 for one arm. Returns the red codes that VOID this arm's read."""
    reds = []
    rows = [r for rs in arm["rungs"].values() for r in rs]
    if {r["seed"] for r in rows} & set(dev_seeds):
        reds.append("P9-R6")
    if name == "S1-M":
        frozen = _t(arm["frozen_at"])  # pin, adaptor and teach_cap line, the latest of the three
        late = frozen >= _t(part_b["candidate_line_at"]) or frozen >= _t(part_b["first_seed_at"])
        if late or arm.get("changes_part_b"):
            reds.append("P9-R10")
        if any(r.get("teach_cap_cut") for r in rows) and not arm.get("teach_cap_dated"):
            reds.append("P9-R11")
    return reds


def read_stage1(arms, part_b, dev_seeds=()):
    """arms: {"S1-E": arm, "S1-M": arm}; arm = {"pin", "frozen_at" (S1-M), "rungs": {rung: [rows]}}.
    part_b: {"candidate_line_at", "first_seed_at", "opened_at", "completed_at": {arm: iso}} (R10's dates)."""
    reading = {"arms": {}, "reds": {}}
    if _t(part_b["opened_at"]) < max(_t(v) for v in part_b["completed_at"].values()):
        reading["reds"]["*"] = ["P9-R10"]  # rows opened before both arms were complete
    for name, arm in arms.items():
        rungs = {int(r): read_rung(rows) for r, rows in arm["rungs"].items()}
        reds = _arm_reds(name, arm, part_b, dev_seeds) + reading["reds"].get("*", [])
        void = reds or any(rungs.get(r, {}).get("status") == "VOID" for r in JUDGED_RUNGS)
        reading["arms"][name] = {
            "pin": arm["pin"],
            "rungs": rungs,
            "binding": None if void else binding(rungs),
            "void": bool(void),
        }
        if reds:
            reading["reds"][name] = reds
    a = reading["arms"]
    if any(v["void"] for v in a.values()):
        reading["outcome"] = "VOID"
    elif all(v["binding"] is None for v in a.values()):
        reading["outcome"] = "NO_READER_ADOPTED"
    else:
        e, m = (a[k]["binding"] or 0 for k in ("S1-E", "S1-M"))
        win = INCUMBENT_READER if e == m else ("S1-E" if e > m else "S1-M")
        reading["outcome"] = "TIE" if e == m else "ADOPTED"
        reading["adopted"] = {
            "arm": win,
            "reader": READERS[win],
            "pin": a[win]["pin"],
            "rung": a[win]["binding"],
            # s1.4: picking whichever reader passes; disclosed, not split (J2)
            "familywise_error_at_most": 2 * ALPHA,
        }
    return reading


# ---------------------------------------------------------------- stage 2


def holm(pvalues, m):
    """Holm step-down at ALPHA over a FROZEN count m (J4): contrasts not read keep their place as p = 1.
    Returns the set of keys rejected (passed)."""
    if len(pvalues) > m:
        raise P9eRefused("P9-J4", f"{len(pvalues)} contrasts read, frozen count {m}")
    passed = set()
    for i, (k, p) in enumerate(sorted(pvalues.items(), key=lambda kv: kv[1])):
        if p > ALPHA / (m - i):
            break
        passed.add(k)
    return passed


def _p(diffs):
    t = paired_t(diffs)
    return 1.0 - _t_cdf(t, len(diffs) - 1) if t > 0 else 1.0


def _diffs(a, b):
    """R(a) - R(b) on the seeds both hold (paired)."""
    return [a["R"][s] - b["R"][s] for s in sorted(a["R"]) if s in b["R"]]


def preconditions(stage1, run):
    """s2.1 and reds R1, R3, R5, R7, R8. Raises P9eRefused; returns the judged problem ids."""
    if stage1.get("outcome") not in ("ADOPTED", "TIE") or not stage1.get("signed_at"):
        raise P9eRefused("P9-R8", "stage 1 has no signed adoption")
    if _t(run["first_seed_claimed_at"]) <= _t(stage1["signed_at"]):
        raise P9eRefused("P9-R8", "a stage 2 seed was claimed before stage 1 was signed")
    if not run.get("guard_planted_loss_refused"):
        raise P9eRefused("P9-R5", "the trial-on-copy guard did not refuse its planted loss")
    if not run.get("p13d_label_built"):
        raise P9eRefused(
            "P9-R7", "SOLVED-INSTALLED (P13d) is not built: install-as-growth has no check"
        )
    pin = stage1["adopted"]["pin"]
    screen = run.get("screen")
    if not screen:
        raise P9eRefused("P9-R1", "the eligibility screen was not rerun under the adopted reader")
    if screen["reader_pin"] != pin:
        raise P9eRefused("P9-R3", f"screen pin {screen['reader_pin']} != adopted {pin}")
    for pid, prob in run["problems"].items():
        recs = [prob["INCUMBENT"]] + [r for f in prob["forms"].values() if f for r in f.values()]
        if any(r["reader_pin"] != pin for r in recs):
            raise P9eRefused("P9-R3", f"problem {pid}: an arm ran another reader pin")
    return sorted(pid for pid, s in screen["solved_without_growth"].items() if not s)


def read_stage2(stage1, run, floor, contrast_count):
    """run = {"first_seed_claimed_at", "guard_planted_loss_refused", "p13d_label_built",
    "screen": {"reader_pin", "solved_without_growth": {pid: bool}},
    "problems": {pid: {"INCUMBENT": rec, "forms": {form: None (NOT RUN) or
        {"F": rec, "PRESIZED_SELECTED": rec, "RANDOM": rec, "SHAM": rec, "PRESIZED_FROZEN": rec}}}}}
    rec = {"reader_pin", "R": {seed: units-or-penalty}, "solved": {seed: bool}, "grid", "exposure",
           "escaped_loss": int, "g11": None or [finding names], "mde": optional}.
    floor = G3's L4 size-grid floor (OWED), contrast_count = the frozen Holm count (OWED)."""
    if floor is None or contrast_count is None:
        raise P9eRefused("OWED", "the L4 floor and the frozen contrast count are set at freeze")
    eligible = preconditions(stage1, run)
    pvals, means, notes = {}, {}, {}
    for pid in eligible:
        prob = run["problems"][pid]
        if any(prob["INCUMBENT"]["solved"].values()):
            notes[(pid, "*")] = "P9-R1: the incumbent solves; problem leaves the judged set"
            continue
        run_forms = {f: a for f, a in prob["forms"].items() if a}
        for f, a in run_forms.items():
            for c in ("PRESIZED_SELECTED", "RANDOM"):
                if a[c]["grid"] != a["F"]["grid"] or a[c]["exposure"] != a["F"]["exposure"]:
                    notes[(pid, f)] = f"P9-R4: {c} grid or exposure differs from {f}"
            if a["SHAM"]["R"] != prob["INCUMBENT"]["R"]:
                notes[(pid, f)] = "SHAM differs from INCUMBENT: this form's contrasts are VOID"
            if (pid, f) in notes:
                continue
            for c, key in (("PRESIZED_SELECTED", "D_pre"), ("RANDOM", "D_rand")):
                d = _diffs(a[c], a["F"])
                pvals[(pid, f, key)], means[(pid, f, key)] = _p(d), sum(d) / len(d)
        live = sorted(f for f in run_forms if (pid, f) not in notes)
        for i, f in enumerate(
            live
        ):  # every between-form pair is computed; it is read only if both are credited
            for g in live[i + 1 :]:
                d = _diffs(run_forms[g]["F"], run_forms[f]["F"])  # > 0: f needs fewer units than g
                pvals[(pid, f, g)], means[(pid, f, g)] = _p(d), sum(d) / len(d)
                pvals[(pid, g, f)], means[(pid, g, f)] = _p([-x for x in d]), -sum(d) / len(d)
    # each ordered pair is one one-sided read of the same contrast: Holm counts the pair once (min p)
    unordered = {}
    for k, p in pvals.items():
        key = k if k[2] in ("D_pre", "D_rand") else (k[0], *sorted(k[1:]))
        unordered[key] = min(p, unordered.get(key, 1.0))
    holm_pass = holm(unordered, contrast_count)

    def passed(k):
        key = k if k[2] in ("D_pre", "D_rand") else (k[0], *sorted(k[1:]))
        return key in holm_pass and means[k] >= floor

    out = {
        "eligible": eligible,
        "notes": {"/".join(k): v for k, v in notes.items()},
        "problems": {},
    }
    for pid in eligible:
        prob = run["problems"][pid]
        if (pid, "*") in notes:
            continue
        forms = {f: a for f, a in prob["forms"].items() if a and (pid, f) not in notes}
        per = {}
        for f, a in forms.items():
            pre, rnd = passed((pid, f, "D_pre")), passed((pid, f, "D_rand"))
            share = min(_share(a["F"]), _share(a["PRESIZED_SELECTED"]), _share(a["RANDOM"]))
            r = "CREDITED" if pre and rnd else ("PRESIZED_TIES" if rnd else "NOT_CREDITED")
            if r == "NOT_CREDITED" and (a["F"].get("mde") or 0) > floor:
                r = "INCONCLUSIVE"
            if a["F"]["escaped_loss"]:
                r = "HARM"
            per[f] = {
                "reading": r,
                "wording": "fewer neurons" if share >= WORDING_SHARE else "solve-rate difference",
            }
            if r == "PRESIZED_TIES" and (
                a["F"]["g11"] is None or a["PRESIZED_SELECTED"]["g11"] is None
            ):
                raise P9eRefused(
                    "P9-R9", f"problem {pid}: {f} tie read without a G11 record for each tied arm"
                )
        out["problems"][pid] = _outcome(pid, per, forms, prob, passed)
    if not out["problems"]:
        out["outcome"] = (
            "NOT_READ"  # s2.5: the rerun screen left no eligible problem; no form retired
        )
    not_run = sorted({f for p in run["problems"].values() for f in FORMS if not p["forms"].get(f)})
    if not_run:
        out["p2_debt_open"] = not_run  # "provisional: P2 debt open for <form>"
    return out


def _share(rec):
    v = list(rec["solved"].values())
    return sum(v) / len(v) if v else 0.0


def _outcome(pid, per, forms, prob, passed):
    credited = sorted(f for f, v in per.items() if v["reading"] == "CREDITED")
    res = {"forms": per}
    if len(credited) == 1:
        win = credited[0]
    else:
        beats = [f for f in credited if all(passed((pid, f, g)) for g in credited if g != f)]
        win = beats[0] if len(beats) == 1 else None
        if credited and win is None:
            res["outcome"], res["adopted"] = "TIE", INCUMBENT_FORM
            missing = [f for f in credited if forms[f]["F"]["g11"] is None]
            if missing:
                raise P9eRefused(
                    "P9-R9", f"problem {pid}: TIE read without a G11 record for {missing}"
                )
            return res
    if win is None:
        res["outcome"] = "NO_FORM_ADOPTED"
        return res
    extra = set(forms[win]["F"]["g11"] or ()) - set(prob["INCUMBENT"]["g11"] or ())
    res["outcome"], res["adopted"] = ("HELD" if extra & HOLD_FINDINGS else "ADOPTED"), win
    return res


# ---------------------------------------------------------------- R2 static scan


def scan_reader_lines(root):
    """P9-R2 (a): every construction of EventCodeLearner under src/snn_data_lake/engine/. Text scan, ASCII."""
    hits = []
    for p in sorted(Path(root, "src/snn_data_lake/engine").rglob("*.py")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "EventCodeLearner(" in line and not line.lstrip().startswith("#"):
                hits.append(f"{p.relative_to(root).as_posix()}:{i}")
    return hits


# ---------------------------------------------------------------- self-check


def fixture_rows(
    n=400, tails=0, plain=0.01, twin=0.9, b_acc=0.99, crashed=0, cut=False, seed0=49568
):
    """Constructed rows: `tails` seeds at drop 0.2, the rest at `plain` +- 0.01 (a spread so t has an SD)."""
    rows = []
    for i in range(n):
        d = 0.2 if i < tails else plain + (0.01 if i % 2 else -0.01)
        rows.append(
            {
                "seed": seed0 + i,
                "plain_drop": d,
                "twin_drop": twin + (0.01 if i % 2 else -0.01),
                "b_acc": b_acc,
                "crashed": i >= n - crashed,
                "teach_cap_cut": cut and i == 0,
            }
        )
    return rows


PART_B = {
    "candidate_line_at": "2026-12-20T00:00:00+00:00",
    "first_seed_at": "2026-12-21T00:00:00+00:00",
    "completed_at": {"S1-E": "2026-12-22T00:00:00+00:00", "S1-M": "2026-12-22T01:00:00+00:00"},
    "opened_at": "2026-12-22T02:00:00+00:00",
}


def fixture_arms(e_rows=None, m_rows=None, m_frozen="2026-12-19T00:00:00+00:00", **m_extra):
    def arm(rows, **kw):
        return {"rungs": {r: rows for r in JUDGED_RUNGS}, **kw}

    return {
        "S1-E": arm(e_rows or fixture_rows(), pin="2e123eeb"),
        "S1-M": arm(m_rows or fixture_rows(), pin="m-pin", frozen_at=m_frozen, **m_extra),
    }


def fixture_rec(r, pin="m-pin", solved=True, grid=(1, 2, 4), g11=()):
    return {
        "reader_pin": pin,
        "R": dict(enumerate(r)),
        "solved": dict.fromkeys(range(len(r)), solved),
        "grid": list(grid),
        "exposure": "x",
        "escaped_loss": 0,
        "g11": list(g11),
    }


def fixture_run(form_r=None, pin="m-pin", incumbent_solved=False, guard=True):
    n = 8
    inc = fixture_rec([20.0] * n, pin, solved=incumbent_solved)
    form = {
        "F": fixture_rec(form_r or [5.0 + (i % 2) for i in range(n)], pin),
        "PRESIZED_SELECTED": fixture_rec([10.0 + (i % 3) for i in range(n)], pin),
        "RANDOM": fixture_rec([12.0 + (i % 3) for i in range(n)], pin),
        "SHAM": fixture_rec([20.0] * n, pin, solved=incumbent_solved),
        "PRESIZED_FROZEN": fixture_rec([11.0] * n, pin),
    }
    return {
        "first_seed_claimed_at": "2026-12-25T00:00:00+00:00",
        "guard_planted_loss_refused": guard,
        "p13d_label_built": True,
        "screen": {"reader_pin": pin, "solved_without_growth": {"c1d": incumbent_solved}},
        "problems": {
            "c1d": {"INCUMBENT": inc, "forms": {"GF-R": form, "GF-W": None, "GF-C": None}}
        },
    }


STAGE1_SIGNED = {
    "outcome": "TIE",
    "signed_at": "2026-12-24T00:00:00+00:00",
    "adopted": {"arm": "S1-M", "reader": "label_margin_v1", "pin": "m-pin"},
}


def _refused(fn):
    try:
        fn()
    except P9eRefused as e:
        return e.args[0]
    return None


def planted_checks():
    """(name, expected, got) per red: the planted case fires, the clean twin does not."""
    s1 = lambda arms, dev=(): read_stage1(arms, PART_B, dev)  # noqa: E731
    s2 = lambda st, run: read_stage2(st, run, floor=1.0, contrast_count=2)  # noqa: E731
    clean = s1(fixture_arms())
    late = dict(PART_B, opened_at="2026-12-21T12:00:00+00:00")
    return [
        ("tail bar: 12 of 400 passes", "PASS", read_rung(fixture_rows(tails=12))["status"]),
        ("tail bar: 13 of 400 fails", "FAIL", read_rung(fixture_rows(tails=13))["status"]),
        ("teeth missing: NOT READ", "NOT_READ", read_rung(fixture_rows(twin=0.1))["status"]),
        ("B not learned: NOT READ", "NOT_READ", read_rung(fixture_rows(b_acc=0.8))["status"]),
        ("crash over 5%: VOID", "VOID", read_rung(fixture_rows(crashed=21))["status"]),
        (
            "clean pair: TIE, incumbent kept",
            ("TIE", "label_margin_v1"),
            (clean["outcome"], clean["adopted"]["reader"]),
        ),
        (
            "higher binding rung adopted",
            ("ADOPTED", "E.S1"),
            (lambda r: (r["outcome"], r["adopted"]["reader"]))(
                read_stage1(
                    {
                        **fixture_arms(),
                        "S1-M": {
                            **fixture_arms()["S1-M"],
                            "rungs": {
                                256: fixture_rows(),
                                2048: fixture_rows(tails=40),
                                16384: fixture_rows(),
                            },
                        },
                    },
                    PART_B,
                )
            ),
        ),
        ("P9-R6 dev-read seed", "VOID", s1(fixture_arms(), dev=(49600,))["outcome"]),
        (
            "P9-R10 late S1-M pin",
            "VOID",
            s1(fixture_arms(m_frozen="2026-12-20T00:00:00+00:00"))["outcome"],
        ),
        ("P9-R10 rows opened early", "VOID", read_stage1(fixture_arms(), late)["outcome"]),
        (
            "P9-R11 undated cap cut",
            "VOID",
            s1(fixture_arms(m_rows=fixture_rows(cut=True)))["outcome"],
        ),
        (
            "P9-R11 dated cap cut is clean",
            "TIE",
            s1(fixture_arms(m_rows=fixture_rows(cut=True), teach_cap_dated=True))["outcome"],
        ),
        (
            "stage 2 clean: GF-R adopted",
            "ADOPTED",
            s2(STAGE1_SIGNED, fixture_run())["problems"]["c1d"]["outcome"],
        ),
        (
            "P9-R1 incumbent solves: not judged",
            [],
            s2(STAGE1_SIGNED, fixture_run(incumbent_solved=True))["eligible"],
        ),
        ("P9-R3 pin drift", "P9-R3", _refused(lambda: s2(STAGE1_SIGNED, fixture_run(pin="other")))),
        (
            "P9-R5 guard dormant",
            "P9-R5",
            _refused(lambda: s2(STAGE1_SIGNED, fixture_run(guard=False))),
        ),
        (
            "P9-R8 stage order",
            "P9-R8",
            _refused(
                lambda: s2(
                    {**STAGE1_SIGNED, "signed_at": "2026-12-26T00:00:00+00:00"}, fixture_run()
                )
            ),
        ),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stage1", help="JSON {arms, part_b, dev_seeds}: print the stage 1 reading")
    ap.add_argument(
        "--scan", help="repo root: print P9-R2 (a) EventCodeLearner constructions under engine/"
    )
    a = ap.parse_args(argv)
    if a.stage1:
        with open(a.stage1, encoding="utf-8") as fh:
            d = json.load(fh)
        print(
            json.dumps(
                read_stage1(d["arms"], d["part_b"], d.get("dev_seeds", ())),
                indent=1,
                sort_keys=True,
            )
        )
        return 0
    if a.scan:
        hits = scan_reader_lines(a.scan)
        print("\n".join(hits) or "P9-R2 (a): no EventCodeLearner construction under engine/")
        return 0
    bad, checks = 0, planted_checks()
    for name, want, got in checks:
        ok = want == got
        bad += not ok
        print(f"{'OK' if ok else 'FAIL'} {name}: got={got} expected={want}")
    print(f"p9e_ab self-check: {len(checks) - bad}/{len(checks)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
