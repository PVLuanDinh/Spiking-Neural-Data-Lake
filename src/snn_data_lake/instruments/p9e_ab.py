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

Choices this driver makes that the freeze must confirm (reviewer lenses A and B, 2026-12-14):
  * the tail and mean bars use FINISHED seeds as n (a crashed seed is neither a tail nor in n);
  * the Holm count is one count for the whole stage, every problem; a between-form pair, whose
    direction is not fixed in advance, is one entry tested two-sided (2 x the smaller one-sided p);
  * a zero-variance contrast is DEGENERATE and decided as paired_contrast.contrast decides it;
  * PRESIZED_TIES needs D_pre's mde (on F's record) at or below the floor, else INCONCLUSIVE;
  * G3's "6 of 8 seeds" wording limit is read as a share (0.75) of the seeds run.
Not built here (listed so nothing reads as covered):
  * part B's amended cell list (lopsided-B, three-task, T4 re-cut; balanced B accuracy): rows carry no
    cell key, so a rung is one cell;
  * R2 (b), the posed `reader_teach` scan, and R2's post-stage-1 refusal of the losing line in code;
  * R10 "delaying the E.S1 read" and R11's "dated before freeze" (both come in as flags/dates);
  * stage 2's sequential looks and Lan-DeMets spending (fixed-sample read only) and the pilot SD;
  * one adopted form across problems (each problem is read on its own);
  * report-beside fields: items lost, seeds with lost > 0, i.S0C1/c1d posed solves per reader; ticks in
    the NULL-RECORD; the s1.4 claim wording.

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
    d = datetime.fromisoformat(s)
    if d.tzinfo is None:
        raise P9eRefused("P9-R10", f"naive timestamp {s}: every date line carries its zone")
    return d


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
    """R6 (either arm: VOIDs the stage) and R10, R11 (S1-M only: VOID S1-M's read, never E.S1's, s1.2)."""
    reds = []
    rows = [r for rs in arm["rungs"].values() for r in rs]
    if {r["seed"] for r in rows} & set(dev_seeds):
        reds.append("P9-R6")
    if name == "S1-M":
        frozen = _t(arm["frozen_at"])  # pin, adaptor and teach_cap line, the latest of the three
        late = frozen >= _t(part_b["candidate_line_at"]) or frozen >= _t(part_b["first_seed_at"])
        opened_early = _t(part_b["opened_at"]) < max(_t(v) for v in part_b["completed_at"].values())
        if late or opened_early or arm.get("changes_part_b"):
            reds.append("P9-R10")
        if any(r.get("teach_cap_cut") for r in rows) and not arm.get("teach_cap_dated"):
            reds.append("P9-R11")
    return reds


def read_stage1(arms, part_b, dev_seeds=()):
    """arms: {"S1-E": arm, "S1-M": arm}; arm = {"pin", "frozen_at" (S1-M), "rungs": {rung: [rows]},
    "ladder_mean_pass": optional {rung: bool} (E.S1 as built: s1.3 credits its mean bar from the ladder)}.
    part_b: {"candidate_line_at", "first_seed_at", "opened_at", "completed_at": {arm: iso}} (R10's dates).
    VOID for the whole stage: R6 on either arm, or a crash-VOID rung. R10/R11 VOID S1-M alone: it binds
    nothing and E.S1 is read on its own."""
    reading = {"arms": {}, "reds": {}}
    stage_void = False
    for name, arm in arms.items():
        rungs = {int(r): read_rung(rows) for r, rows in arm["rungs"].items()}
        ladder = arm.get("ladder_mean_pass") if name == "S1-E" else None  # E.S1 as built only
        for r, ok in (ladder or {}).items():
            rr = rungs.get(int(r), {})
            if rr.get("status") in ("PASS", "FAIL"):  # the ladder's mean bar replaces the block's
                rr["mean_bar_source"] = "ladder"
                rr["status"] = "PASS" if ok and rr["tail_ub"] <= TAIL_SHARE else "FAIL"
        reds = _arm_reds(name, arm, part_b, dev_seeds)
        crash_void = any(rungs.get(r, {}).get("status") == "VOID" for r in JUDGED_RUNGS)
        stage_void |= crash_void or "P9-R6" in reds
        void = bool(reds) or crash_void
        reading["arms"][name] = {
            "pin": arm["pin"],
            "rungs": rungs,
            "binding": None if void else binding(rungs),
            "void": void,
        }
        if reds:
            reading["reds"][name] = reds
    a = reading["arms"]
    if stage_void:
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
    if a.get("S1-M", {}).get("void") and not stage_void:
        reading["note"] = "S1-M VOID (" + "/".join(reading["reds"]["S1-M"]) + "); E.S1 read alone"
    return reading


# ---------------------------------------------------------------- stage 2


def holm(pvalues, m):
    """Holm step-down at ALPHA over a FROZEN count m for the whole stage, every problem (J4): contrasts
    not read keep their place as p = 1. Returns the set of keys rejected (passed)."""
    if len(pvalues) > m:
        raise P9eRefused("P9-J4", f"{len(pvalues)} contrasts read, frozen count {m}")
    passed = set()
    for i, (k, p) in enumerate(sorted(pvalues.items(), key=lambda kv: kv[1])):
        if p > ALPHA / (m - i):
            break
        passed.add(k)
    return passed


def holm_entries(pvals):
    """{(pid, form, "D_pre"|"D_rand"): p, (pid, f, g): p one-sided f beats g} -> Holm entries. A between-form
    pair's direction is not fixed in advance: one entry per unordered pair, two-sided (2 x smaller p)."""
    out = {}
    for k, p in pvals.items():
        if k[2] in ("D_pre", "D_rand"):
            out[k] = p
        else:
            out[(k[0], *sorted(k[1:]))] = min(1.0, 2 * min(p, pvals[(k[0], k[2], k[1])]))
    return out


def _p(diffs):
    """One-sided p of mean(diffs) > 0. Zero variance is DEGENERATE and decided as paired_contrast.contrast
    decides it: p = 0 iff the common value is > 0."""
    if len(set(diffs)) == 1:
        return 0.0 if diffs[0] > 0 else 1.0
    t = paired_t(diffs)
    return 1.0 - _t_cdf(t, len(diffs) - 1) if t > 0 else 1.0


def _diffs(a, b, where):
    """R(a) - R(b) on the seeds both hold (paired); fewer than 2 shared seeds or an unshared seed refuses."""
    if set(a["R"]) != set(b["R"]) or len(a["R"]) < 2:
        raise P9eRefused("P9-R4", f"{where}: the two arms do not hold the same 2+ seeds")
    return [a["R"][s] - b["R"][s] for s in sorted(a["R"])]


def _recs(prob):
    return [prob["INCUMBENT"]] + [r for f in prob["forms"].values() if f for r in f.values()]


def preconditions(stage1, run):
    """s2.1 and reds R1, R3, R5, R7, R8, and the G11 leg on every arm (2.1 item 4). Raises P9eRefused;
    returns the judged problem ids."""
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
        if any(r["reader_pin"] != pin for r in _recs(prob)):
            raise P9eRefused("P9-R3", f"problem {pid}: an arm ran another reader pin")
        if any(r.get("g11") is None for r in _recs(prob)):
            raise P9eRefused("P9-R9", f"problem {pid}: an arm has no G11 cost record (2.1 item 4)")
    return sorted(pid for pid, s in screen["solved_without_growth"].items() if not s)


def read_stage2(stage1, run, floor, contrast_count):
    """run = {"first_seed_claimed_at", "guard_planted_loss_refused", "p13d_label_built",
    "screen": {"reader_pin", "solved_without_growth": {pid: bool}},
    "problems": {pid: {"INCUMBENT": rec, "forms": {form: None (NOT RUN) or
        {"F": rec, "PRESIZED_SELECTED": rec, "RANDOM": rec, "SHAM": rec, "PRESIZED_FROZEN": rec}}}}}
    rec = {"reader_pin", "R": {seed: units-or-penalty}, "solved": {seed: bool}, "grid", "exposure",
           "escaped_loss": int, "g11": [finding names], "mde": optional {"D_pre": x, "D_rand": x} (on F)}.
    floor = G3's L4 size-grid floor (OWED), contrast_count = the frozen Holm count for the whole stage (OWED)."""
    if floor is None or contrast_count is None:
        raise P9eRefused("OWED", "the L4 floor and the frozen contrast count are set at freeze")
    eligible = preconditions(stage1, run)
    pvals, means, notes = {}, {}, {}

    def note(key, text):
        notes[key] = (notes[key] + "; " + text) if key in notes else text

    for pid in eligible:
        prob = run["problems"][pid]
        if any(prob["INCUMBENT"]["solved"].values()):
            note((pid, "*"), "P9-R1: the incumbent solves; problem leaves the judged set")
            continue
        run_forms = {f: a for f, a in prob["forms"].items() if a}
        for f, a in run_forms.items():
            for c in ("PRESIZED_SELECTED", "RANDOM"):
                if a[c]["grid"] != a["F"]["grid"] or a[c]["exposure"] != a["F"]["exposure"]:
                    note((pid, f), f"P9-R4: {c} grid or exposure differs from {f}")
            if a["SHAM"]["R"] != prob["INCUMBENT"]["R"]:
                note((pid, f), "SHAM differs from INCUMBENT: this form's contrasts are VOID")
            if (pid, f) in notes:
                continue
            for c, key in (("PRESIZED_SELECTED", "D_pre"), ("RANDOM", "D_rand")):
                d = _diffs(a[c], a["F"], f"{pid}/{f}/{key}")
                pvals[(pid, f, key)], means[(pid, f, key)] = _p(d), sum(d) / len(d)
        live = sorted(f for f in run_forms if (pid, f) not in notes)
        for i, f in enumerate(
            live
        ):  # every between-form pair is computed; read only if both credited
            for g in live[i + 1 :]:
                d = _diffs(run_forms[g]["F"], run_forms[f]["F"], f"{pid}/{f}/{g}")  # > 0: f smaller
                pvals[(pid, f, g)], means[(pid, f, g)] = _p(d), sum(d) / len(d)
                pvals[(pid, g, f)], means[(pid, g, f)] = _p([-x for x in d]), -sum(d) / len(d)
    unordered = holm_entries(pvals)
    holm_pass = holm(unordered, contrast_count)

    def passed(k):
        key = k if k[2] in ("D_pre", "D_rand") else (k[0], *sorted(k[1:]))
        return key in holm_pass and means[k] >= floor

    out = {"eligible": eligible, "notes": {}, "problems": {}}
    for pid in eligible:
        prob = run["problems"][pid]
        if (pid, "*") in notes:
            continue
        per = {}
        for f, a in prob["forms"].items():
            if not a:
                continue
            if (pid, f) in notes:
                per[f] = {"reading": "VOID"}
                continue
            pre, rnd = passed((pid, f, "D_pre")), passed((pid, f, "D_rand"))
            mde = a["F"].get("mde") or {}
            if pre and rnd:
                r = "CREDITED"
            elif rnd and not pre:  # presized ties only when D_pre could have shown the effect
                r = "PRESIZED_TIES" if mde.get("D_pre", math.inf) <= floor else "INCONCLUSIVE"
            else:
                unpowered = not mde or max(mde.values()) > floor  # an unknown mde is never a null
                r = "INCONCLUSIVE" if unpowered else "NOT_CREDITED"
            if a["F"]["escaped_loss"]:
                r = "HARM"
            harmed = [c for c, rec in a.items() if c != "F" and rec["escaped_loss"]]
            if harmed:
                note((pid, f), f"escaped saved-answer loss in control arm(s) {harmed}")
            # G3's wording limit, per contrast from its two arms: both solve on >= 6 of 8 seeds (scaled)
            per[f] = {
                "reading": r,
                "wording": {
                    k: "fewer neurons"
                    if min(_share(a["F"]), _share(a[c])) >= WORDING_SHARE
                    else "solve-rate difference"
                    for c, k in (("PRESIZED_SELECTED", "D_pre"), ("RANDOM", "D_rand"))
                },
                "null_record": {
                    "units": max(a["F"]["grid"]),
                    "seeds": len(a["F"]["R"]),
                    "mde": mde or "OWED",
                },
            }
        out["problems"][pid] = _outcome(pid, per, prob, passed)
    out["notes"] = {"/".join(k): v for k, v in notes.items()}
    if not out["problems"]:
        out["outcome"] = "NOT_READ"  # s2.5: the rerun screen left no eligible problem; none retired
    not_run = sorted({f for p in run["problems"].values() for f in FORMS if not p["forms"].get(f)})
    if not_run:
        out["p2_debt_open"] = not_run  # "provisional: P2 debt open for <form>"
    return out


def _share(rec):
    v = list(rec["solved"].values())
    return sum(v) / len(v) if v else 0.0


def _outcome(pid, per, prob, passed):
    res = {"forms": per}
    if not per:
        res["outcome"] = "NOT_READ"  # no form ran on this problem: P2 debt, not a null
        return res
    if all(v["reading"] == "VOID" for v in per.values()):
        res["outcome"] = "VOID"  # not a null: nothing was read
        return res
    credited = sorted(f for f, v in per.items() if v["reading"] == "CREDITED")
    beats = [f for f in credited if all(passed((pid, f, g)) for g in credited if g != f)]
    win = beats[0] if len(beats) == 1 else None
    if credited and win is None:
        res["outcome"], res["adopted"] = "TIE", INCUMBENT_FORM
    elif win is not None:
        extra = set(prob["forms"][win]["F"]["g11"]) - set(prob["INCUMBENT"]["g11"])
        res["outcome"], res["adopted"] = ("HELD" if extra & HOLD_FINDINGS else "ADOPTED"), win
    elif any(v["reading"] == "PRESIZED_TIES" for v in per.values()):
        # owner decision: growth not credited at this size; the presized twin is the incumbent there
        res["outcome"], res["retest_10x_owed"] = "PRESIZED_INCUMBENT", True
    else:
        res["outcome"], res["retest_10x_owed"] = "NO_FORM_ADOPTED", True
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
    adopted = lambda r: (r["outcome"], r.get("adopted", {}).get("reader"))  # noqa: E731
    e_alone = ("ADOPTED", "E.S1")  # S1-M VOID (R10/R11): E.S1 is read alone and binds 16384
    wide_twin = [dict(r, twin_drop=t) for r, t in zip(fixture_rows(n=3), (0.0, 0.0, 0.95))]
    one_arm_drift = fixture_run()
    one_arm_drift["problems"]["c1d"]["forms"]["GF-R"]["RANDOM"]["reader_pin"] = "other"
    inc_solves = fixture_run()
    inc_solves["problems"]["c1d"]["INCUMBENT"]["solved"][0] = True
    constant = fixture_run(form_r=[5.0] * 8)
    for c, v in (("PRESIZED_SELECTED", 10.0), ("RANDOM", 12.0)):
        constant["problems"]["c1d"]["forms"]["GF-R"][c]["R"] = dict.fromkeys(range(8), v)
    no_screen = dict(fixture_run(), screen=None)
    m_bad = fixture_arms()["S1-M"]
    m_bad["rungs"] = {256: fixture_rows(), 2048: fixture_rows(tails=40), 16384: fixture_rows()}
    return [
        ("tail bar: 12 of 400 passes", "PASS", read_rung(fixture_rows(tails=12))["status"]),
        ("tail bar: 13 of 400 fails", "FAIL", read_rung(fixture_rows(tails=13))["status"]),
        (
            "mean bar: plain 0.06, no tails, fails",
            "FAIL",
            read_rung(fixture_rows(plain=0.06))["status"],
        ),
        ("teeth mean missing: NOT READ", "NOT_READ", read_rung(fixture_rows(twin=0.1))["status"]),
        ("teeth lower bound <= 0.05: NOT READ", "NOT_READ", read_rung(wide_twin)["status"]),
        ("B not learned: NOT READ", "NOT_READ", read_rung(fixture_rows(b_acc=0.8))["status"]),
        ("crash over 5%: VOID", "VOID", read_rung(fixture_rows(crashed=21))["status"]),
        ("clean pair: TIE, incumbent kept", ("TIE", "label_margin_v1"), adopted(clean)),
        (
            "higher binding rung adopted",
            e_alone,
            adopted(read_stage1({**fixture_arms(), "S1-M": m_bad}, PART_B)),
        ),
        ("P9-R6 dev-read seed", "VOID", s1(fixture_arms(), dev=(49600,))["outcome"]),
        (
            "P9-R10 late S1-M pin",
            e_alone,
            adopted(s1(fixture_arms(m_frozen="2026-12-20T00:00:00+00:00"))),
        ),
        ("P9-R10 rows opened early", e_alone, adopted(read_stage1(fixture_arms(), late))),
        ("P9-R10 S1-M changes part B", e_alone, adopted(s1(fixture_arms(changes_part_b=True)))),
        (
            "P9-R11 undated cap cut",
            e_alone,
            adopted(s1(fixture_arms(m_rows=fixture_rows(cut=True)))),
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
            "constant win is credited (degenerate)",
            "ADOPTED",
            s2(STAGE1_SIGNED, constant)["problems"]["c1d"]["outcome"],
        ),
        (
            "P9-R1 screen says solved: not judged",
            [],
            s2(STAGE1_SIGNED, fixture_run(incumbent_solved=True))["eligible"],
        ),
        (
            "P9-R1 incumbent solves a seed: not judged",
            {},
            s2(STAGE1_SIGNED, inc_solves)["problems"],
        ),
        ("P9-R1 screen not rerun", "P9-R1", _refused(lambda: s2(STAGE1_SIGNED, no_screen))),
        (
            "P9-R3 screen pin drift",
            "P9-R3",
            _refused(lambda: s2(STAGE1_SIGNED, fixture_run(pin="other"))),
        ),
        ("P9-R3 one arm drifts", "P9-R3", _refused(lambda: s2(STAGE1_SIGNED, one_arm_drift))),
        (
            "P9-R5 guard dormant",
            "P9-R5",
            _refused(lambda: s2(STAGE1_SIGNED, fixture_run(guard=False))),
        ),
        (
            "P9-R8 unsigned stage 1",
            "P9-R8",
            _refused(lambda: s2(dict(STAGE1_SIGNED, signed_at=None), fixture_run())),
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
