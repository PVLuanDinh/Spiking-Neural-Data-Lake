"""Derive the policy manifest from docs/POLICIES.md, and audit the tree against it.

# distinct-from: gradient_claim_gate.py -- that gate censuses GRADIENT CLAIMS in src
# code (AST walk over modules); this derives the POLICY MANIFEST from the governing
# document's own tables and audits gate commands. Same wiring pattern (substrate
# module, --assert in CI, bare == assert), different job on a different corpus.
# distinct-from: serial_arm.py, nef_compute.py, pc_active_inference.py,
# godel_machine.py -- lexical matches on "command"/"policy"/"derive" only.

What this module DERIVES (never hand-maintains): one row per policy declared in
docs/POLICIES.md -- id, title, enforcement kind (absolute / ratchet / review-only),
and runnable gate commands or NONE -- from three sources inside that one document:
the policy headings, the enforcement table, and the gate-output table. What it
NEVER does: edit any policy, restate any policy, or decide a review-only policy.
A policy no machine decides is reported REVIEW_ONLY -- honestly, never green.

Derivation failures (empty walk, reconciliation mismatch) exit nonzero BEFORE any
row prints: a dead walk and a clean tree must never look alike.

Bare invocation (what run_selfchecks.py executes, passing no argv) is `--assert`,
the sibling-gate convention: a registered module whose bare path cannot fail is a
PASS that can never fail.

The execution record's verdict: `--certify` runs at the START of a battery, so it writes the verdict
PENDING and `certified: false`. The battery's last step is `--record-verdict GREEN|RED|HALTED
--verdict-head <the head it ran on>`; only GREEN makes the record certified. A red battery, a battery
that was cut before that step, and a verdict for another head are all refused by `--assert`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from snn_data_lake import package_of
from snn_data_lake.brain_atlas import region_of

REPO = Path(__file__).resolve().parents[3]
POLICIES = REPO / "docs" / "POLICIES.md"

# e-prop is TABLE-ONLY: it has an enforcement-table row and NO heading anywhere in
# POLICIES.md (the invariant lives under "## Cross-cutting invariants"). It is a
# first-class row kind, not an error; a future table-only invariant EXTENDS this
# set. The reconciliation identity is:
#   parent_headings + len(TABLE_ONLY_IDS) == table_policy_rows
TABLE_ONLY_IDS = frozenset({"e-prop"})

# Parent policy headings: "## P0 - ...". Sub-clauses are DISCOVERED, never
# enumerated (an enumerated list is itself the hand-maintained list FR-002
# forbids): P4b, P4c, "P4c amendment", P5a, "P3 amendment", any future P4d.
PARENT_RE = re.compile(r"^## (P\d)\s*[-—]\s*(.+)$", re.M)
SUBCLAUSE_RE = re.compile(r"^### (P\d(?:[a-z]+)?(?: amendment)?)\s*[-—]\s*(.+)$", re.M)

# A backticked token is a command IFF it matches this AND is a `tools/` script or names a governed
# module where the live registry places it (`governed_module`; G8 F1: the registry decides a gate's
# package, never a spelled prefix, so a gate that moves keeps its command). Everything else in a
# table cell -- `main()`, `.backward()`, `mlp_q`, line-cites like `dormancy_gate.py:71` -- is a
# citation, not a command.
CMD_RE = re.compile(r"^([a-z_]+)/([a-z0-9_]+)\.py( --[a-z-]+)*$")
BACKTICK_RE = re.compile(r"`([^`]+)`")


@dataclass
class GateCommand:
    argv: list[str]
    source_token: str
    in_ci: bool = False
    in_selfchecks: bool = False


@dataclass
class Policy:
    id: str
    title: str
    kind: str  # absolute | ratchet | review-only | partial (e-prop's honest split)
    commands: list[GateCommand] = field(default_factory=list)
    subclause_of: str | None = None  # set on sub-clause OUTPUT rows
    table_only: bool = False


@dataclass
class AuditResult:
    policy_id: str
    verdict: str  # PASS | FAIL | CANNOT_RUN | NO_GATE | REVIEW_ONLY
    detail: str = ""


class DerivationError(RuntimeError):
    pass


# distinct-from: eprop_transport_gate.py -- its EXEMPT lookup string keys a finding by module path
#   plus function; governed_module asks the live registry (package_of, REUSED -- the one mapping)
#   whether a POLICIES.md token names a governed module. Also read: __init__.py (the GIL guard),
#   gates/move_gate.py (_assign), dormancy_gate.py (the phantom red), brain_geometry.py (the
#   placement map) -- term overlaps only.
def governed_module(path: str) -> str | None:
    """`snn_data_lake.<pkg>.<mod>` for a `<pkg>/<mod>.py` path naming a governed module where the
    live registry places it (G8 F1); None for a `tools/` script or any other path."""
    m = CMD_RE.match(path)
    if m is None or m.group(1) == "tools" or package_of(m.group(2)) != m.group(1):
        return None
    return f"snn_data_lake.{m.group(1)}.{m.group(2)}"


def token_to_argv(token: str) -> list[str]:
    parts = token.split()
    path, flags = parts[0], parts[1:]
    mod = governed_module(path)
    if mod is not None:
        return [sys.executable, "-m", mod, *flags]
    return [sys.executable, path, *flags]


def extract_commands(text: str) -> list[GateCommand]:
    out = []
    for tok in BACKTICK_RE.findall(text):
        path = tok.split()[0]
        if CMD_RE.match(tok) and (path.startswith("tools/") or governed_module(path)):
            out.append(GateCommand(argv=token_to_argv(tok), source_token=tok))
    return out


def _split_rows(table_lines: list[str]) -> list[list[str]]:
    rows = []
    for line in table_lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and not set(cells[0]) <= {"-", " ", ":"}:
            rows.append(cells)
    return rows


def parse(text: str) -> list[Policy]:
    """Derive the full policy set. Raises DerivationError before any output."""
    parents = PARENT_RE.findall(text)
    subclauses = SUBCLAUSE_RE.findall(text)
    if not parents:
        raise DerivationError(
            "0 policies parsed -- refusing: a dead walk and a clean tree look identical"
        )

    # --- the two head-matter tables, located by STRUCTURAL anchor, never line numbers ---
    tables: list[list[str]] = []
    cur: list[str] = []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            cur.append(line)
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    enforcement = next((t for t in tables if "mechanized in CI" in t[0]), None)
    gate_output = next(
        (t for t in tables if t[0].replace(" ", "").startswith("|gate|output|")), None
    )
    if enforcement is None:
        raise DerivationError("enforcement table not found (header 'mechanized in CI')")

    # --- enforcement rows -> {id: mech_cell} ---
    table_rows: dict[str, str] = {}
    for cells in _split_rows(enforcement[2:]):
        head = cells[0].replace("*", "").strip()
        if "not a policy" in head:
            continue  # hygiene rows exclude themselves by their own label
        m = re.match(r"(P\d)\b", head)
        pid = m.group(1) if m else ("e-prop" if head.startswith("e-prop") else None)
        if pid is None:
            continue
        table_rows[pid] = cells[1] if len(cells) > 1 else ""

    # --- reconciliation identity (C1): parents + table_only == table rows ---
    n_par, n_tab = len(parents), len(table_rows)
    if n_par + len(TABLE_ONLY_IDS) != n_tab:
        raise DerivationError(
            f"reconciliation failed: parents={n_par} table_only={len(TABLE_ONLY_IDS)} "
            f"table_rows={n_tab} -- {n_par} + {len(TABLE_ONLY_IDS)} != {n_tab}"
        )
    for tid in TABLE_ONLY_IDS:
        if tid in {pid for pid, _ in parents}:
            raise DerivationError(
                f"reconciliation failed: table-only id {tid!r} now HAS a heading (double count)"
            )
        if tid not in table_rows:
            raise DerivationError(f"reconciliation failed: table-only id {tid!r} has no table row")

    # --- section bodies; a parent's OWN text stops at its first ### sub-clause ---
    def section(pid: str) -> str:
        m = re.search(rf"^## {pid}\b.*?$", text, re.M)
        if not m:
            return ""
        start = m.end()
        nxt = re.search(r"^## ", text[start:], re.M)
        body = text[start : start + nxt.start()] if nxt else text[start:]
        sub = re.search(r"^### ", body, re.M)
        return body[: sub.start()] if sub else body

    def kind_of(mech: str, body: str) -> str:
        if mech.strip() in {"", "-", "—"}:
            return "review-only"
        if re.search(r"\bratchet", mech + " " + body, re.I):
            return "ratchet"
        return "absolute"

    policies: list[Policy] = []
    for pid, title in parents:
        mech = table_rows[pid]
        policies.append(
            Policy(
                id=pid,
                title=title.strip(),
                kind=kind_of(mech, section(pid)),
                commands=extract_commands(mech),
            )
        )
    for tid in sorted(TABLE_ONLY_IDS):
        mech = table_rows[tid]
        # e-prop's "PARTIALLY" is an honest split: its gate commands are mechanized,
        # the remainder review-only. Kind "partial" says exactly that; it is never
        # averaged into absolute or ratchet.
        kind = "partial" if re.search(r"\bPARTIAL", mech) else kind_of(mech, "")
        policies.append(
            Policy(
                id=tid,
                title="e-prop not backprop",
                kind=kind,
                commands=extract_commands(mech),
                table_only=True,
            )
        )

    # --- sub-clauses: first-class OUTPUT rows with their OWN kind, default
    # review-only, NEVER inheriting the parent's command (P4b must render
    # NOT MACHINE-DECIDED). Excluded from the reconciliation identity above.
    # Commands come from the GATE-OUTPUT TABLE ONLY, never from section bodies:
    # measured on the first live run, body prose file-mentions satisfy CMD_RE
    # (`infra/cockpit.py`, `engine/learn_daemon.py` false-attached to P4c)
    # -- prose is citation, not a command source. An argv row attaches to the
    # sub-clause whose lowered id prefixes the gate basename (p4c_ratchet -> P4c);
    # "amendment" rows never attach (p4c_ratchet asserts P4c's count, not the
    # amendment's reach-main rule). ---
    for sid, title in subclauses:
        cmds: list[GateCommand] = []
        ratchet_hint = False
        if gate_output is not None and "amendment" not in sid:
            prefix = sid.lower() + "_"
            for cells in _split_rows(gate_output[2:]):
                for cmd in extract_commands(cells[0]):
                    base = Path(cmd.source_token.split()[0]).name
                    if base.startswith(prefix):
                        # A bare path token runs the gate's REPORT mode -- a PASS
                        # that cannot fail. When the row itself names --assert,
                        # the audit must run the asserting form.
                        if len(cmd.argv) == 2 and "--assert" in " ".join(cells):
                            cmd.argv.append("--assert")
                            cmd.source_token += " --assert"
                        if cmd.source_token not in {c.source_token for c in cmds}:
                            cmds.append(cmd)
                        if "ratchet" in base or re.search(r"\bratchet", " ".join(cells), re.I):
                            ratchet_hint = True
        kind = ("ratchet" if ratchet_hint else "absolute") if cmds else "review-only"
        policies.append(
            Policy(
                id=sid,
                title=title.strip(),
                kind=kind,
                commands=cmds,
                subclause_of=sid.split()[0][:2],
            )
        )
    return policies


def derive() -> list[Policy]:
    if not POLICIES.exists():
        raise DerivationError(f"{POLICIES} missing")
    return parse(open(POLICIES, encoding="utf-8").read())


# --------------------------------------------------------------------------- #
# Liveness cross-check + unclaimed-gate census (R2)                           #
# distinct-from: nef_compute.py -- that derives its OWN selfcheck command      #
# string; this READS run_selfchecks.py's registration list as a census        #
# surface. distinct-from: self_mod_harness.py, neuron_zoo.py -- they RUN the  #
# suite / manage its executor; nothing here executes run_selfchecks.          #
# --------------------------------------------------------------------------- #

CI_YML = REPO / ".github" / "workflows" / "ci.yml"
RUN_SELFCHECKS = REPO / "run_selfchecks.py"

# The gate predicate, stated once and tested: run_selfchecks registers ~50
# substrate modules, most of them NOT gates. A registered module counts as a
# runnable GATE iff its name carries a gate-shaped word. tools/*.py appearing in
# a ci.yml `--assert` step are gates by construction.
GATE_NAME_RE = re.compile(r"(gate|guard|envelope|manifest)")

SELF_NAME = "policy_manifest"
SELF_DISPOSITION = (
    "self-disposition: policy_manifest (this instrument) is EXCLUDED from its own "
    "unclaimed-gate census -- it is the census taker, not a policy gate; its "
    "liveness is asserted by the CI step and run_selfchecks entry that run it. "
    "Printed on every report so the exclusion is never silent."
)
MOVE_GATE_DISPOSITION = (
    "scope-disposition: move_gate is EXCLUDED from the unclaimed-gate census BY NAME -- G8's "
    "move-comparison instrument, which no policy claims; its own self-check and CI registration "
    "are checked separately. The census counts gate-NAMED modules (gate|guard|envelope|manifest) "
    "that live in `gates`, carry the frozen pre-G8 `substrate` label, or have no frozen label (born "
    "after G8, anywhere); a registered module without such a name is outside it (disclosed). "
    "Fail-closed by design: a NEW gate-named brain module reds --assert until it is claimed in "
    "POLICIES.md or exempted by name here."
)
CENSUS_EXEMPT = frozenset({SELF_NAME, "move_gate"})


# distinct-from: self_mod_harness.py -- it RUNS the suite in a sandbox; this reads the runner's
#   quoted names through the live registry (package_of, reused). Also read: selfcheck_cache.py
#   (one MODULES entry's carry key), neuron_zoo.py (the suite's executor), and this module's
#   cross_check (the consumer) -- none reads runner names through the registry.
def _selfcheck_modules() -> set[str]:
    """Basenames of the governed modules run_selfchecks registers: a quoted `<pkg>.<mod>` runner
    name counts where the live registry places <mod> in <pkg> (G8 F1; no package prefix spelled,
    so a gate that moves stays registered)."""
    if not RUN_SELFCHECKS.exists():
        return set()
    names = re.findall(r'"([a-z_]+)\.([a-z0-9_]+)"', RUN_SELFCHECKS.read_text(encoding="utf-8"))
    return {m for p, m in names if package_of(m) == p}


def _selfcheck_tools() -> set[str]:
    """The tools/ gates run_selfchecks runs in its tools stage (H1): the `"tools/x.py"` literals of
    its TOOLS_GATES list. Without this the census could not see the local execution path."""
    if not RUN_SELFCHECKS.exists():
        return set()
    return set(re.findall(r'"(tools/[a-z0-9_]+\.py)"', RUN_SELFCHECKS.read_text(encoding="utf-8")))


def _enabled_ci_text(ci: str) -> str:
    """ci.yml with its comment lines removed (H1, 2026-09-02): a `run:` step that is
    commented out is not a step, and the old whole-file substring test counted it
    (audit section 8 rank 10). A job disabled by `if: false` is not caught by a line
    filter -- disclosed, not handled: ci.yml carries none today."""
    return "\n".join(ln for ln in ci.splitlines() if not ln.lstrip().startswith("#"))


def _git_heads() -> tuple[list[str], str]:
    """The accepted heads: the stacked head and its parent plus the pushed head (origin/main) and
    its parent. Returns (heads, reason): heads is [] and reason says why when the check cannot run --
    git unavailable (a frozen bundle), a SHALLOW checkout (the parent refs cannot resolve, so a
    record that names the parent would red for the wrong reason), or no ref resolving at all."""

    def _rev(*args):
        try:
            out = subprocess.run(
                ["git", *args], cwd=REPO, capture_output=True, text=True, timeout=60
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    shallow = _rev("rev-parse", "--is-shallow-repository")
    if shallow is None:
        return [], "git unavailable"
    if shallow == "true":
        return [], "shallow checkout (parent refs cannot resolve; fetch depth >= 2 to check)"
    heads = []
    for ref in ("HEAD", "HEAD~1", "origin/main", "origin/main~1"):
        h = _rev("rev-parse", ref)
        if h:
            heads.append(h)
    return heads, ("" if heads else "no ref resolved")


def _verdict_state(commit: str) -> tuple[bool, bool]:
    """(running, verdict_due) for the record on disk, whose certified commit is `commit`.
    running: the record is not committed yet and was written on HEAD -- the battery writing it is
    still going (its own later stages run `--assert`). verdict_due: the code at `commit` already
    writes verdicts, so a record from it without one is not an older record."""

    def _rc(*args: str) -> int:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, timeout=60).returncode

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, timeout=60
    ).stdout.strip()
    running = commit == head and _rc("diff", "--quiet", "HEAD", "--", str(CERTIFICATION_JSON)) == 1
    here = Path(__file__).resolve().relative_to(REPO).as_posix()
    return running, _rc("grep", "-q", "-e", "--record-verdict", commit, "--", here) == 0


def certification_fresh(
    record: dict, heads: list[str], running: bool = False, verdict_due: bool = False
) -> tuple[bool, str]:
    """The execution record (H1): `--certify` runs the gates and writes the tree state it
    ran on. A record is FRESH when it is certified and its commit is the stacked head or its
    parent, or the pushed head (origin/main) or ITS parent -- the batched-battery amendment:
    the record is committed as the arc's last commit, so the pushed head's parent is the
    certified head. A push that skipped its battery reds the next battery's first step
    (`--assert` runs before `--certify`).
    The verdict (2026-12-22): it must be GREEN and name the record's own commit. PENDING passes
    only while that battery is `running`; a record without a verdict passes only when it is older
    than verdicts (not `verdict_due`)."""
    tree = record.get("tree") or {}
    commit = str(tree.get("commit") or "")
    verdict = record.get("verdict")
    pending = False
    if verdict is None:
        if verdict_due:
            return False, f"certification at {commit[:8] or '?'} carries no battery verdict"
    else:
        result, of = verdict.get("result"), str(verdict.get("head") or "")
        if of != commit:
            return False, f"the battery verdict is for {of[:8] or '?'}, the record for {commit[:8]}"
        pending = result == PENDING and running and not record.get("refusal_reasons")
        if result == PENDING and not running:
            return False, (
                f"the battery at {commit[:8]} never recorded its verdict (cut, or its last step "
                "`--record-verdict` did not run)"
            )
        if result not in {PENDING, "GREEN"}:
            return False, f"the battery at {commit[:8]} ended {result}"
    if not record.get("certified") and not pending:
        return False, "certification record is not certified"
    if tree.get("dirty"):
        return False, (
            f"certification at {commit[:8] or '?'} was written on a DIRTY tree (uncommitted changes) -- "
            "certify a clean head"
        )
    if commit in heads:
        if pending:
            return (
                True,
                f"at {commit[:8]} waits for its running battery's verdict (not certified yet)",
            )
        return True, f"certified at {commit[:8]}"
    return False, (
        f"certification at {commit[:8] or '?'} names neither the stacked head nor the pushed head "
        "(or their parents) -- run `policy_manifest --certify` at the start of the battery"
    )


def record_verdict(result: str, head: str) -> int:
    """The battery's last step: write how it ended into the record `--certify` wrote at its start.
    Only a GREEN verdict on passing gates and a clean tree certifies, and only over PENDING. RED and
    HALTED always replace what is there: a re-run that failed before its own `--certify` must not
    leave the last run's GREEN standing. Returns 1, record untouched, when it refuses."""
    record = json.loads(CERTIFICATION_JSON.read_text(encoding="utf-8"))
    tree, now = record["tree"], (record.get("verdict") or {}).get("result")
    reasons = [r for r in record.get("refusal_reasons") or [] if not r.startswith("battery: ")]
    why = None
    if head != tree["commit"]:
        why = f"the record is for {tree['commit'][:8]}, the verdict for {head[:8]}"
    elif result == "GREEN" and now != PENDING:
        why = f"GREEN needs a record this battery's --certify wrote; its verdict is already {now}"
    elif result == "GREEN" and tree.get("dirty"):
        why = "GREEN over a record written on a DIRTY tree"
    elif result == "GREEN" and reasons:
        why = f"GREEN over a refused certification: {'; '.join(reasons)}"
    if why:
        print(f"VERDICT NOT RECORDED: {why}")
        return 1
    record["verdict"] = {"result": result, "head": head}
    record["certified"] = result == "GREEN"
    if result != "GREEN":
        record["refusal_reasons"] = [*reasons, f"battery: {result}"]
    _write_record(record)
    print(f"verdict {result} recorded for {head[:8]} -- certified: {record['certified']}")
    return 0


def cross_check(policies: list[Policy]) -> list[Policy]:
    """Fill in_ci / in_selfchecks on every derived command. The selfcheck runner
    is itself a CI step in every matrix job, so a registered module counts as
    CI-reachable. Only ENABLED ci.yml lines count (H1)."""
    ci = _enabled_ci_text(CI_YML.read_text(encoding="utf-8")) if CI_YML.exists() else ""
    mods = _selfcheck_modules()
    tools = _selfcheck_tools()
    for p in policies:
        for c in p.commands:
            path = c.source_token.split()[0]
            if governed_module(path) is not None:  # G8 F1: the registry, never a prefix
                stem = Path(path).stem
                c.in_selfchecks = stem in mods
                c.in_ci = stem in ci or c.in_selfchecks
            else:
                c.in_selfchecks = path in tools
                c.in_ci = path in ci or c.in_selfchecks
    return policies


def census(policies: list[Policy]) -> dict:
    """Drift findings: UNCLAIMED_GATE (a runnable gate no policy claims -- claimed
    means the gate's name appears anywhere in POLICIES.md, the measured
    semantics) and NOT_IN_CI (a claimed mechanized command nothing in CI runs)."""
    text = POLICIES.read_text(encoding="utf-8")
    ci = _enabled_ci_text(CI_YML.read_text(encoding="utf-8")) if CI_YML.exists() else ""
    # The census's surface: the gate-named modules run_selfchecks registers whose frozen pre-G8
    # label is `substrate` (region_of; the set its `"substrate.*"` runner-name read gave before
    # M1, wherever they now live), that have NO frozen label (born after G8, in any package --
    # fail-closed), or whose live package is `gates`. The frozen label alone made every gate born
    # after G8 invisible (2026-09-29 audit, evidence 3.19); move_gate is exempt by NAME
    # (CENSUS_EXEMPT, MOVE_GATE_DISPOSITION), never by a label rule.
    runnable = {
        m
        for m in _selfcheck_modules()
        if GATE_NAME_RE.search(m)
        and (region_of(m) in (None, "substrate") or package_of(m) == "gates")
    }
    for line in ci.splitlines():
        if "--assert" in line:
            runnable.update(Path(t).stem for t in re.findall(r"tools/[a-z0-9_]+\.py", line))
    unclaimed = sorted(g for g in runnable if g not in CENSUS_EXEMPT and g not in text)
    not_in_ci = sorted(
        c.source_token
        for p in policies
        if p.kind in {"absolute", "ratchet", "partial"}
        for c in p.commands
        if not c.in_ci
    )
    return {
        "unclaimed_gates": unclaimed,
        "not_in_ci": not_in_ci,
        "self_disposition": SELF_DISPOSITION,
    }


def render(policies: list[Policy]) -> str:
    lines = [
        "POLICY MANIFEST -- derived from docs/POLICIES.md (regeneration is the only edit path)",
        "",
    ]
    lines.append(f"{'id':<16} {'kind':<22} {'binds':<42} command(s)")
    for p in policies:
        if p.subclause_of:
            continue
        kind = "NOT MACHINE-DECIDED" if p.kind == "review-only" else p.kind
        cmds = "; ".join(c.source_token for c in p.commands) or "NONE"
        binds = (p.title[:38] + "..") if len(p.title) > 40 else p.title
        lines.append(f"{p.id:<16} {kind:<22} {binds:<42} {cmds}")
        for s in policies:
            if s.subclause_of == p.id:
                skind = "NOT MACHINE-DECIDED" if s.kind == "review-only" else s.kind
                scmds = "; ".join(c.source_token for c in s.commands) or "NONE"
                sbinds = (s.title[:38] + "..") if len(s.title) > 40 else s.title
                lines.append(f"  {s.id:<14} {skind:<22} {sbinds:<42} {scmds}")
    n_top = sum(1 for p in policies if not p.subclause_of)
    n_sub = sum(1 for p in policies if p.subclause_of)
    lines.append("")
    lines.append(
        f"rows: {n_top} policies ({n_sub} sub-clauses nested) -- reconciled: parents + table_only == table rows"
    )
    return "\n".join(lines)


# The committed review copy (spec assumption: an uncommitted artifact cannot be
# reviewed). Derivation stays the source of truth: --assert byte-compares this
# file against a fresh rendering, and --manifest --write is the ONLY edit path.
MANIFEST_JSON = REPO / "tools" / "policy_manifest.json"


def committed_payload(policies: list[Policy], drift: dict) -> str:
    return (
        json.dumps(
            {
                "_derived_from": "docs/POLICIES.md -- regenerate with: python -m snn_data_lake.gates.policy_manifest --manifest --write",
                "policies": json.loads(to_json(policies)),
                "drift": drift,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


def to_json(policies: list[Policy]) -> str:
    return (
        json.dumps(
            [
                {
                    "id": p.id,
                    "title": p.title,
                    "kind": p.kind,
                    "commands": [
                        {"argv": c.argv[1:], "source": c.source_token} for c in p.commands
                    ],
                    "subclause_of": p.subclause_of,
                    "table_only": p.table_only,
                }
                for p in policies
            ],
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


# --------------------------------------------------------------------------- #
# Audit + certification (US2)                                                 #
# distinct-from: gradient_claim_gate.py -- lexical docstring overlap only; that gate censuses gradient claims, this executes policy-gate commands and certifies
# distinct-from: self_improve.py -- returns-(bool,reason) shape only, no relation
# distinct-from: metacognitive_monitor.py -- comparison-runner shape only, no relation
# --------------------------------------------------------------------------- #

CERTIFICATION_JSON = REPO / "tools" / "policy_certification.json"

# Drift-ratchet baseline for --assert: the MEASURED set from the first counted
# run (T012, recorded verbatim in specs/021-policy-manifest-audit/
# manifest-baseline.md, 2026-08-18) -- never a number from spec prose. US4
# (T028) claims all three in POLICIES.md's enforcement table and ratchets this
# to frozenset(). The set may SHRINK, never grow.
# Ratcheted to EMPTY 2026-08-18 (T028): all three counted members claimed in the
# enforcement table's hygiene rows. The set may only stay empty or shrink further.
BASELINE_UNCLAIMED = frozenset()


def execute(argv: list[str]) -> tuple[str, str, float]:
    """Run one gate command. Returns (verdict, detail, seconds). CANNOT_RUN
    (missing/unlaunchable) is DISTINCT from FAIL (ran and exited nonzero) --
    collapsing those is a failure this project has already had."""
    t0 = time.monotonic()
    try:
        proc = subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=600)
    except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as e:
        return "CANNOT_RUN", f"{' '.join(argv)} -- {type(e).__name__}: {e}", time.monotonic() - t0
    except subprocess.TimeoutExpired:
        return "CANNOT_RUN", f"{' '.join(argv)} -- timeout after 600s", time.monotonic() - t0
    dt = time.monotonic() - t0
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()
        last = tail[-1] if tail else "<no output>"
        return "FAIL", f"{' '.join(argv)} -- exit {proc.returncode}: {last}", dt
    return "PASS", "", dt


def run_audit(policies: list[Policy]) -> tuple[list[AuditResult], list[dict]]:
    """Every row's verdict, per data-model.md. REVIEW_ONLY is neutral-listed
    (no machine decides it); NO_GATE is an absolute/ratchet/partial row with no
    command (FR-004's predicate). Subprocess execution only -- never import."""
    results: list[AuditResult] = []
    commands_run: list[dict] = []
    for p in policies:
        if p.kind == "review-only":
            results.append(AuditResult(p.id, "REVIEW_ONLY", "no machine decides this policy"))
            continue
        if not p.commands:
            results.append(AuditResult(p.id, "NO_GATE", f"kind {p.kind} but no runnable command"))
            continue
        worst = "PASS"
        detail = ""
        for c in p.commands:
            verdict, vdetail, secs = execute(c.argv)
            commands_run.append({"argv": c.argv[1:], "verdict": verdict, "seconds": round(secs, 2)})
            if verdict != "PASS" and worst == "PASS":
                worst, detail = verdict, vdetail
            elif verdict == "CANNOT_RUN" and worst == "FAIL":
                worst, detail = verdict, vdetail
        results.append(AuditResult(p.id, worst, detail))
    return results, commands_run


def render_audit(results: list[AuditResult], drift: dict) -> str:
    lines = ["POLICY AUDIT -- every manifest row's command executed (subprocess, never import)", ""]
    for r in results:
        lines.append(f"{r.policy_id:<16} {r.verdict:<12} {r.detail}".rstrip())
    lines.append("")
    lines.append(f"UNCLAIMED_GATE: {', '.join(drift['unclaimed_gates']) or 'none'}")
    lines.append(f"NOT_IN_CI:      {', '.join(drift['not_in_ci']) or 'none'}")
    lines.append(drift["self_disposition"])
    lines.append(MOVE_GATE_DISPOSITION)
    return "\n".join(lines)


PENDING = "PENDING"  # the verdict of a record whose battery has not ended


def _write_record(record: dict) -> None:
    CERTIFICATION_JSON.write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )


def decide_certified(results: list[AuditResult], drift: dict) -> tuple[bool, list[str]]:
    """Contract: certified iff zero FAIL / CANNOT_RUN / NO_GATE, zero
    unclaimed-gate drift, derivation reconciled (already true if we got here).
    REVIEW_ONLY never blocks -- it is disclosed. Returns (certified, reasons)."""
    reasons = [
        f"{r.policy_id}: {r.verdict} -- {r.detail}"
        for r in results
        if r.verdict in {"FAIL", "CANNOT_RUN", "NO_GATE"}
    ]
    reasons += [f"UNCLAIMED_GATE: {g}" for g in drift["unclaimed_gates"]]
    return (not reasons), reasons


def _tree_state() -> dict:
    def _git(*args: str) -> str:
        try:
            out = subprocess.run(
                ["git", *args], cwd=REPO, capture_output=True, text=True, timeout=60
            )
            return out.stdout.strip()
        except OSError:
            return "<git unavailable>"

    return {"commit": _git("rev-parse", "HEAD"), "dirty": bool(_git("status", "--porcelain"))}


def _rel(p: Path) -> str:
    try:
        return str(p.relative_to(REPO))
    except ValueError:
        return str(p)


MAX_DELTAS = (
    3  # delta batteries on one selected battery (reviewers A+B, 2026-12-17); a 4th is refused
)


def delta_verified(path: str | Path) -> dict:
    """A delta battery certifies only after `delta_battery --verify` passed (reviewer B, 2026-12-17):
    verified.json must say passed, name the chain's result-file shas, and every junit report must
    still hash as verified. The shas are matched to --delta-from in battery_line."""
    path = Path(path)
    try:
        v = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"no readable delta verification at {path} ({e})") from None

    def sha(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""

    if v.get("passed") is not True:
        raise ValueError(
            "delta_battery --verify did not pass: a chain RED was not re-measured green"
        )
    if not v.get("chain_shas") or not v.get("junit"):
        raise ValueError("delta verification names no chain result or no junit report")
    if any(sha(Path(j)) != h for j, h in v["junit"].items()):
        raise ValueError("a junit report changed since delta_battery --verify")
    return {"chain_shas": v["chain_shas"], "junit": sorted(v["junit"].values())}


def battery_line(
    mode: str | None,
    key: str | None,
    prev: dict | None,
    delta_from: list[str] | None = None,
    verified: dict | None = None,
    carried: int | None = None,
) -> dict | None:
    """What closed the landing (reviewers A+B, 2026-12-13, owner rule "a selected battery closes a
    landing; only the owner orders a full one"): the battery mode, the selection-data key, and how many
    selected landings ran since the last full battery, counted on from the previous record. None when
    no mode is given (records before this line); a count the previous record cannot carry is None.
    A delta battery (owner 2026-12-17) also names its chain: the selected battery it re-runs, then each
    earlier delta on it, as `label,head,sha` from `delta_battery --check` (sha: the result file's
    sha256, recorded here and never re-checked). `selected_since_full` counts selected and delta.
    `carried` (owner 2026-12-17, reviewer B): self-check PASSes the battery carried instead of running;
    recorded when given, and a FULL battery that carried any is refused."""
    if mode is None:
        return None
    if mode not in {"full", "selected", "delta"}:
        raise ValueError(f"battery mode must be full, selected or delta, got {mode!r}")
    if mode != "full" and not key:
        raise ValueError(f"a {mode} battery must name its selection-data key")
    if (mode == "delta") != bool(delta_from):
        raise ValueError("--delta-from goes with a delta battery, and a delta battery needs it")
    n = 0
    if mode != "full":
        before = (prev or {}).get("battery") or {}
        last = before.get("selected_since_full")
        n = None if last is None else int(last) + 1
    line = {"mode": mode, "selection_key": key, "selected_since_full": n}
    if carried is not None:
        if mode == "full" and int(carried) > 0:
            raise ValueError(f"a full battery runs every self-check; it carried {carried}")
        line["selfchecks_carried"] = int(carried)
    if mode == "delta":
        chain = []
        for link in delta_from:
            parts = link.split(",")
            if len(parts) != 3 or not all(parts):
                raise ValueError(f"--delta-from must be label,head,sha, got {link!r}")
            chain.append(dict(zip(("label", "head", "sha"), parts, strict=True)))
        if len(chain) > MAX_DELTAS:
            raise ValueError(
                f"this would be delta {len(chain)} on one selected battery (max {MAX_DELTAS})"
            )
        if verified is None:
            raise ValueError(
                "a delta battery certifies only after a passing delta_battery --verify"
            )
        if verified.get("chain_shas") != [c["sha"] for c in chain]:
            raise ValueError("the verified chain's result shas differ from --delta-from")
        line["chain"] = chain
        line["verified"] = verified
    return line


def certify(
    policies: list[Policy],
    full: bool,
    battery: str | None = None,
    selection_key: str | None = None,
    selfchecks_carried: int | None = None,
    delta_from: list[str] | None = None,
    delta_verified_path: str | None = None,
) -> int:
    try:
        prev = json.loads(CERTIFICATION_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = None
    verified = delta_verified(delta_verified_path) if delta_verified_path else None
    line = battery_line(
        battery, selection_key, prev, delta_from, verified, carried=selfchecks_carried
    )
    drift = census(policies)
    results, commands_run = run_audit(policies)
    if full:
        for argv in (
            [sys.executable, "run_selfchecks.py"],
            [sys.executable, "-m", "pytest", "-q"],
            [sys.executable, "-m", "ruff", "check", "."],
        ):
            verdict, detail, secs = execute(argv)
            commands_run.append({"argv": argv[1:], "verdict": verdict, "seconds": round(secs, 2)})
            if verdict != "PASS":
                results.append(AuditResult("suite:" + argv[-1], verdict, detail))
    certified, reasons = decide_certified(results, drift)
    tree = _tree_state()
    # --full ran the whole suite above, so its verdict is known; any other battery still has to run.
    verdict = PENDING if not full else ("GREEN" if certified else "RED")
    record = {
        "tree": tree,
        "certified": certified and full,
        "verdict": {"result": verdict, "head": tree["commit"]},
        "full": full,
        "battery": line,
        "results": [
            {"policy": r.policy_id, "verdict": r.verdict, "detail": r.detail} for r in results
        ],
        "review_only": [r.policy_id for r in results if r.verdict == "REVIEW_ONLY"],
        "commands_run": commands_run,
        "refusal_reasons": reasons,
    }
    _write_record(record)
    print(render_audit(results, drift))
    print()
    if certified:
        state = "CERTIFIED (full=True)" if full else "GATES PASS, battery verdict PENDING"
        print(f"{state} -- record: {_rel(CERTIFICATION_JSON)}")
        print(f"not machine-decided (disclosed, never green): {', '.join(record['review_only'])}")
        return 0
    print("REFUSED TO CERTIFY:")
    for r in reasons:
        print(f"  {r}")
    print(f"record written with certified: false -- {_rel(CERTIFICATION_JSON)}")
    return 1


def run_assert() -> int:
    """CI mode. Asserts the MAP is honest, not the territory green: derivation
    reconciles, the committed copy matches a fresh derivation byte-for-byte,
    and drift never worsens vs the counted baseline. Executes no gate command
    (CI already runs them; running them twice buys no information)."""
    try:
        policies = cross_check(derive())
    except DerivationError as e:
        print(f"POLICY_MANIFEST ASSERT FAILED (derivation): {e}")
        return 1
    drift = census(policies)
    fresh = committed_payload(policies, drift)
    if not MANIFEST_JSON.exists():
        print(
            f"POLICY_MANIFEST ASSERT FAILED: {MANIFEST_JSON.relative_to(REPO)} missing -- run --manifest --write"
        )
        return 1
    if MANIFEST_JSON.read_text(encoding="utf-8") != fresh:
        print(
            "POLICY_MANIFEST ASSERT FAILED: committed manifest != fresh derivation -- "
            "run --manifest --write and commit"
        )
        return 1
    grown = set(drift["unclaimed_gates"]) - BASELINE_UNCLAIMED
    if grown:
        print(
            f"POLICY_MANIFEST ASSERT FAILED: NEW unclaimed gate(s) {sorted(grown)} -- "
            "claim in POLICIES.md or baseline with a stated reason"
        )
        return 1
    if drift["not_in_ci"]:
        print(
            f"POLICY_MANIFEST ASSERT FAILED: claimed command(s) not CI-reachable: {drift['not_in_ci']}"
        )
        return 1
    # H1 (2026-09-02, owner decision O3): the local battery is the gate, and 'the gate ran' must
    # be a RECORDED fact -- the certification --certify writes at the start of every battery,
    # refused here when it names neither the stacked head nor the pushed head (or their parents).
    heads, reason = _git_heads()
    if not heads:
        print(f"policy_manifest: certification freshness NOT checked -- {reason} (disclosed)")
    if heads or reason.startswith("shallow"):  # the verdict needs no parent commit to be read
        try:
            record = json.loads(CERTIFICATION_JSON.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"POLICY_MANIFEST ASSERT FAILED: no readable certification record ({e})")
            return 1
        commit = str((record.get("tree") or {}).get("commit") or "")
        fresh, why = certification_fresh(record, heads or [commit], *_verdict_state(commit))
        if not fresh:
            print(f"POLICY_MANIFEST ASSERT FAILED: {why}")
            return 1
        print(f"policy_manifest: execution record {why}")
    print(
        f"policy_manifest assert OK -- rows reconciled, committed copy in sync, "
        f"unclaimed {len(drift['unclaimed_gates'])} (baseline {len(BASELINE_UNCLAIMED)}, may shrink never grow)"
    )
    print(drift["self_disposition"])
    print(MOVE_GATE_DISPOSITION)
    return 0


def self_check() -> int:
    """Verify-the-verifier (SI 5): every verdict's red is CONSTRUCTED and must
    fire. Exit 0 only when every red is reachable."""
    failures = []

    verdict, _, _ = execute([sys.executable, "-c", "raise SystemExit(1)"])
    if verdict != "FAIL":
        failures.append(f"constructed failing command -> {verdict}, wanted FAIL")

    verdict, _, _ = execute(["definitely_missing_executable_xyz_021"])
    if verdict != "CANNOT_RUN":
        failures.append(f"constructed missing executable -> {verdict}, wanted CANNOT_RUN")

    ghost = Policy(id="PX", title="fixture", kind="absolute")
    results, _ = run_audit([ghost])
    if results[0].verdict != "NO_GATE":
        failures.append(
            f"constructed command-less absolute policy -> {results[0].verdict}, wanted NO_GATE"
        )

    try:
        parse("# empty\n")
        failures.append("empty walk did NOT raise")
    except DerivationError:
        pass

    real = POLICIES.read_text(encoding="utf-8")
    broken = "\n".join(line for line in real.splitlines() if not line.startswith("| **P6"))
    try:
        parse(broken)
        failures.append("reconciliation mismatch did NOT raise")
    except DerivationError:
        pass

    # Certify-level red: a FAIL row must refuse certification and name itself.
    bad = AuditResult("PX", "FAIL", "constructed")
    certified, reasons = decide_certified([bad], {"unclaimed_gates": [], "not_in_ci": []})
    if certified or not any("PX" in r for r in reasons):
        failures.append("certify decision did not refuse/name a constructed FAIL row")

    # H1 reds: a commented-out CI step must NOT count as CI-reachable; a stale or
    # uncertified execution record must be refused; a record at HEAD's parent passes.
    ci_text = (
        "      # run: python tools/ghost_gate.py --assert\n"
        "      run: python tools/live_gate.py --assert\n"
    )
    enabled = _enabled_ci_text(ci_text)
    if "ghost_gate" in enabled or "live_gate" not in enabled:
        failures.append("commented-out CI step still counted as enabled")
    heads = ["a" * 40, "b" * 40]
    stale = certification_fresh({"certified": True, "tree": {"commit": "c" * 40}}, heads)[0]
    uncert = certification_fresh({"certified": False, "tree": {"commit": "b" * 40}}, heads)[0]
    parent = certification_fresh({"certified": True, "tree": {"commit": "b" * 40}}, heads)[0]
    dirty = certification_fresh(
        {"certified": True, "tree": {"commit": "b" * 40, "dirty": True}}, heads
    )[0]
    if stale or uncert or dirty or not parent:
        failures.append(
            "certification freshness reds unreachable "
            f"(stale={stale}, uncertified={uncert}, dirty={dirty}, parent={parent})"
        )
    # a red battery, a cut one and a verdict for another head are refused; the green one passes.
    rec = {"certified": True, "tree": {"commit": "b" * 40}}
    ended = {
        name: certification_fresh({**rec, "verdict": {"result": r, "head": h * 40}}, heads)[0]
        for name, r, h in (
            ("green", "GREEN", "b"),
            ("red", "RED", "b"),
            ("cut", PENDING, "b"),
            ("other head", "GREEN", "a"),
        )
    }
    ended["missing"] = certification_fresh(rec, heads, verdict_due=True)[0]
    if [n for n, ok in ended.items() if ok] != ["green"]:
        failures.append(f"battery verdict reds unreachable ({ended})")
    # the CALL SITE, not just the helper: cross_check must read the filtered ci.yml
    global CI_YML
    saved = CI_YML
    try:
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".yml", delete=False, encoding="utf-8") as fh:
            fh.write(ci_text)
            CI_YML = Path(fh.name)
        ghost = Policy(id="PG", title="fixture", kind="absolute")
        ghost.commands = [
            GateCommand(["x"], "tools/ghost_gate.py --assert"),
            GateCommand(["x"], "tools/live_gate.py --assert"),
        ]
        cross_check([ghost])
        if ghost.commands[0].in_ci or not ghost.commands[1].in_ci:
            failures.append(
                "cross_check does not read the enabled-line filter (ghost in_ci or live not in_ci)"
            )
    finally:
        CI_YML = saved

    # 2026-09-29 audit red (evidence 3.19): a gate born in `gates` after G8 has no frozen label,
    # and the census must still count it. Planted in the registry reads only; nothing on disk.
    g = globals()
    registry = {k: g[k] for k in ("_selfcheck_modules", "package_of", "region_of")}
    plant = "zz_planted_gate"
    try:
        g["_selfcheck_modules"] = lambda: registry["_selfcheck_modules"]() | {plant}
        g["package_of"] = lambda m: "gates" if m == plant else registry["package_of"](m)
        g["region_of"] = lambda m: None if m == plant else registry["region_of"](m)
        if plant not in census([])["unclaimed_gates"]:
            failures.append("a planted post-G8 gate in `gates` is invisible to the census")
    finally:
        g.update(registry)

    if failures:
        print("SELF-CHECK FAILED -- unreachable red(s):")
        for f in failures:
            print(f"  {f}")
        return 1
    print(
        "policy_manifest self-check OK -- FAIL, CANNOT_RUN, NO_GATE, empty-walk, "
        "reconciliation, certify and post-G8 census reds all reachable"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="derive the policy manifest; audit the tree against it"
    )
    ap.add_argument("--manifest", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--certify", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--battery", choices=("full", "selected", "delta"))
    ap.add_argument("--selection-key", dest="selection_key")
    ap.add_argument("--selfchecks-carried", dest="selfchecks_carried", type=int)
    ap.add_argument("--delta-from", dest="delta_from", action="append")
    ap.add_argument("--delta-verified", dest="delta_verified")
    ap.add_argument("--record-verdict", dest="record_verdict", choices=("GREEN", "RED", "HALTED"))
    ap.add_argument("--verdict-head", dest="verdict_head")
    ap.add_argument("--assert", dest="assert_", action="store_true")
    ap.add_argument("--self-check", dest="self_check", action="store_true")
    args = ap.parse_args(argv)
    if bool(args.record_verdict) != bool(args.verdict_head):
        ap.error("--record-verdict and --verdict-head go together")

    if args.record_verdict:
        return record_verdict(args.record_verdict, args.verdict_head)

    if args.manifest:
        try:
            policies = cross_check(derive())
        except DerivationError as e:
            print(f"DERIVATION FAILED: {e}")
            return 1
        drift = census(policies)
        if args.write:
            MANIFEST_JSON.write_text(
                committed_payload(policies, drift), encoding="utf-8", newline="\n"
            )
            print(f"wrote {MANIFEST_JSON.relative_to(REPO)} (regeneration is the only edit path)")
            return 0
        if args.json:
            print(committed_payload(policies, drift), end="")
        else:
            print(render(policies))
            print()
            print(f"UNCLAIMED_GATE: {', '.join(drift['unclaimed_gates']) or 'none'}")
            print(f"NOT_IN_CI:      {', '.join(drift['not_in_ci']) or 'none'}")
            print(drift["self_disposition"])
            print(MOVE_GATE_DISPOSITION)
        return 0

    if args.audit or args.certify:
        try:
            policies = cross_check(derive())
        except DerivationError as e:
            print(f"DERIVATION FAILED: {e}")
            return 1
        if args.certify:
            return certify(
                policies,
                full=args.full,
                battery=args.battery,
                selection_key=args.selection_key,
                selfchecks_carried=args.selfchecks_carried,
                delta_from=args.delta_from,
                delta_verified_path=args.delta_verified,
            )
        drift = census(policies)
        results, _ = run_audit(policies)
        if args.json:
            print(
                json.dumps(
                    {
                        "results": [
                            {"policy": r.policy_id, "verdict": r.verdict, "detail": r.detail}
                            for r in results
                        ],
                        "drift": drift,
                    },
                    indent=2,
                    sort_keys=True,
                )
            )
        else:
            print(render_audit(results, drift))
        # --audit reds on FAIL/CANNOT_RUN only; NO_GATE and REVIEW_ONLY print
        # honest and redden --certify instead (contract).
        return 1 if any(r.verdict in {"FAIL", "CANNOT_RUN"} for r in results) else 0

    if args.self_check:
        return self_check()

    # --assert, and the BARE invocation (what the selfcheck runner executes):
    # bare == --assert, the sibling-gate convention.
    return run_assert()


if __name__ == "__main__":
    raise SystemExit(main())
