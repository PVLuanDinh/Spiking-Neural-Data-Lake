"""delta_battery -- re-run a selected battery's head after test-only fixes (owner, 2026-12-17: "Use
test-selection to speed up"; card "Should repeat battery runs after test-only fixes rerun just the
affected tests?" answered "Yes, build the quick re-run"). Spec: reviewers A+B, relayed 2026-12-17.

WHY: a selected battery on the owner's machine is ~3 h (pytest ~60 min; the rest is self-checks,
gates, record, pool and timing stages). When it reds and the fix touches only tests or docs, the
production code it measured is byte-identical, so a second ~3 h battery re-measures nothing new in
src/. A delta battery re-runs only what the fix can reach, and runs every non-pytest stage in full.

THE BASIS IS A STATIC MAP (disclosed): the owner passed over a static map for the docs-only battery
on 2026-10-02 in favour of a runtime reader map. This tool is static -- AST imports, string names,
directory listers -- because the base battery's runtime records are not kept per test. Its blind
spots are named in specs/022-unified-brain-arc/evidence/delta-battery.md.

  --env-key        print this runtime's key (interpreter, installed packages, native build). The
                   selected-battery recipe writes it as an `envkey` line in every result file.
  --check CHAIN    refuse unless: the tree is clean; the first result is a `mode selected` battery R
                   and each later one a `mode delta` battery on a descendant head; this would be at
                   most delta number MAX_DELTAS; every path in R..HEAD is on the allowlist; and the
                   runtime key equals R's. Prints the `--delta-from` arguments for policy_manifest.
  --select CHAIN   --check, then write OUT/selected.txt (pytest arguments), OUT/carried.txt (test
                   files not re-run, "partial" where only a RED id ran: the miss log records them as
                   deselected) and OUT/red.txt. Refuses a RED id gone from the head and a change whose
                   import walk reaches a conftest.py.
  --verify OUT JUNIT...  every RED id in OUT/red.txt must be collected and PASS in the delta's junit
                   reports (fail, error, skip or xfail refuses the delta); writes OUT/verified.json,
                   which `policy_manifest --certify --battery delta --delta-verified` requires.

Selected: the chain's RED pytest ids; changed and added test files; every test file that imports a
changed, added or deleted tests/ module, transitively (any import spelling, function-local, `as`,
importlib by a string naming the file); every test file that lists a tree (a listing call with
`__file__`, `ROOT` or a string under tests/, docs/ or specs/); every test file naming a changed data file's basename; the always-run set.
Bare runs the self-check (constructed refusals and the 1216b selection case) with no side effects.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.machinery
import json
import platform
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

from snn_data_lake.gates.policy_manifest import MAX_DELTAS

# distinct-from: gates/docs_only_battery.py -- selects pytest files by a RUNTIME reader map for a
#   Markdown-only diff; this selects by a STATIC map for a tests/docs/evidence diff against a selected
#   battery's head. Also read: gates/selfcheck_cache.py (carries self-check verdicts by import
#   closure over src/; nothing here is carried as a verdict, and self-checks always run in full).
ROOT = Path(__file__).resolve().parents[3]
# the selected battery's pytest stages, as its result file's `stages` line names them (PR 121 owner)
PYTEST_STAGES = ("always_run", "parallel", "timing", "pool")
LISTING_CALLS = frozenset({"glob", "rglob", "iterdir", "listdir", "scandir", "walk"})


class Refused(Exception):
    """A delta battery may not run on this chain, diff or runtime."""


# --- the allowlist ----------------------------------------------------------------------------------


def allowed(path: str) -> bool:
    """tests/**/*.py except conftest.py, fixtures/ and instruments/; any *.md; specs/**/evidence/*.json."""
    parts = path.split("/")
    if parts[0] == "tests" and path.endswith(".py"):
        return parts[-1] != "conftest.py" and not {"fixtures", "instruments"} & set(parts[1:-1])
    if path.lower().endswith(".md"):
        return True
    return (
        parts[0] == "specs"
        and len(parts) >= 3
        and parts[-2] == "evidence"
        and path.endswith(".json")
    )


# --- the runtime key --------------------------------------------------------------------------------


def env_key(root: Path = ROOT) -> str:
    """Interpreter build, every installed distribution and version, and the native extension bytes."""
    from importlib import metadata  # noqa: PLC0415

    dists = sorted(f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions())
    native = []
    for p in sorted((root / "src" / "snn_data_lake").glob("_native*")):
        if any(p.name.endswith(s) for s in importlib.machinery.EXTENSION_SUFFIXES):
            native.append(f"{p.name}:{hashlib.sha256(p.read_bytes()).hexdigest()}")
    gil = sysconfig.get_config_var("Py_GIL_DISABLED")
    parts = [
        sys.version,
        sys.platform,
        platform.machine(),
        f"Py_GIL_DISABLED={gil}",
        *dists,
        *(native or ["native:none"]),
    ]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:16]


# --- the chain --------------------------------------------------------------------------------------


def parse_result(text: str) -> dict:
    """A watcher result file: `key value` lines, then `failing ids:` and one `FAILED <id>` or
    `ERROR <id>` (a setup or collection error) per line."""
    out: dict = {"red": []}
    for line in text.lstrip("\ufeff").splitlines():
        if line.startswith(("FAILED tests/", "ERROR tests/")):
            out["red"].append(line.split(None, 1)[1].split(" - ", 1)[0].strip())
        elif " " in line and not line.startswith(("FAILED", "ERROR", "NEXT")):
            k, v = line.split(" ", 1)
            out.setdefault(k, v.strip())
    return out


def check_chain(results: list[dict], env: str) -> None:
    if not results:
        raise Refused("no base battery named")
    if results[0].get("mode") != "selected":
        raise Refused(f"the base battery is mode {results[0].get('mode')!r}, not selected")
    if any(r.get("mode") != "delta" for r in results[1:]):
        raise Refused("every later link in the chain must be a delta battery")
    if len(results) > MAX_DELTAS:
        raise Refused(
            f"this would be delta {len(results)} on one selected battery (max {MAX_DELTAS})"
        )
    stages = dict(kv.partition("=")[::2] for kv in results[0].get("stages", "").split(",") if kv)
    if set(stages) != set(PYTEST_STAGES) or any(v != "done" for v in stages.values()):
        # reviewer B (PR 121 review): a base stopped at its first red never measured later stages
        raise Refused(
            f"the base battery's pytest stages did not all finish: {stages or 'no stages line'}"
        )
    if not results[0].get("envkey"):
        raise Refused("the base result carries no envkey line -- run a selected battery")
    if results[0]["envkey"] != env:
        raise Refused(f"runtime key {env} != the base battery's {results[0]['envkey']}")


def check_changes(changes: list[tuple[str, str]]) -> None:
    if not changes:
        raise Refused("the diff from the base head is empty -- nothing to re-run")
    bad = sorted(p for _, p in changes if not allowed(p))
    if bad:
        raise Refused(f"paths outside the allowlist changed -- run a selected battery: {bad[:10]}")


# --- selection --------------------------------------------------------------------------------------


def _names(rel: str) -> set[str]:
    """Every dotted name a tests/ module can be imported by (rootdir or tests/ on sys.path)."""
    mod = rel[:-3].replace("/", ".")
    if mod.endswith(".__init__"):
        mod = mod[: -len(".__init__")]
    parts = mod.split(".")
    return {".".join(parts[i:]) for i in range(len(parts))}


def _facts(rel: str, src: str) -> tuple[set[str], set[str], bool]:
    """(imported dotted names, string constants, lists a tree) for one tests/ file."""
    tree = ast.parse(src)
    pkg = rel.split("/")[:-1]
    imports, strings, lists, names = set(), set(), False, set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = pkg[: len(pkg) - node.level + 1] if node.level else []
            mod = ".".join([*base, *(node.module or "").split(".")]).strip(".")
            imports.add(mod)
            imports |= {f"{mod}.{a.name}".strip(".") for a in node.names}
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            strings.add(node.value)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
    named = any(s.replace("\\", "/").split("/")[0] in ("tests", "docs", "specs") for s in strings)
    if names & LISTING_CALLS and ("__file__" in names or "ROOT" in names or named):
        lists = True
    return imports, strings, lists


def _depends(imports: set[str], strings: set[str], rel: str) -> bool:
    names = _names(rel)
    if any(i == n or i.startswith(n + ".") for i in imports for n in names):
        return True
    base = rel.rsplit("/", 1)[-1]
    return any(s == base or s.endswith("/" + base) or s in names for s in strings)


def _defined(src: str) -> set[str]:
    return {
        n.name
        for n in ast.walk(ast.parse(src))
        if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
    }


def _walk(files: dict, facts: dict, tests: set, changes: list[tuple[str, str]]) -> set[str]:
    """Changed tests/ modules, helpers naming a changed data basename, and their importers."""
    data = {p.rsplit("/", 1)[-1] for _, p in changes if not p.endswith(".py")}
    seeds = {p for _, p in changes if p.startswith("tests/") and p.endswith(".py")}
    seeds |= {rel for rel in files if rel not in tests and any(b in files[rel] for b in data)}
    frontier, seen = set(seeds), set(seeds)
    while frontier:  # importers of a changed module, then their importers, to a fixpoint
        nxt = {
            rel
            for rel, (imp, strs, _) in facts.items()
            if rel not in seen and any(_depends(imp, strs, c) for c in frontier)
        }
        seen |= nxt
        frontier = nxt
    return seen | {rel for rel in tests if any(b in files[rel] for b in data)}


def select(
    root: Path,
    changes: list[tuple[str, str]],
    red: list[str],
    always: list[str],
    since: tuple[list[str], list[tuple[str, str]]] | None = None,
) -> tuple[list[str], list[str], int]:
    """(pytest arguments to run, carried.txt lines, listers selected). `changes` are git A/M/D on
    the head tree; `since` is (the previous link's RED ids, the diff since that link's head).
    Refuses when a RED id is gone from the head, a previous RED's file is not reached by the diff
    since its link (a re-roll), or the import walk reaches a conftest."""
    files = {
        p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted((root / "tests").rglob("*.py"))
        if "__pycache__" not in p.parts
    }
    facts = {rel: _facts(rel, src) for rel, src in files.items()}
    tests = {rel for rel in files if rel.rsplit("/", 1)[-1].startswith("test_")}
    picked = {p for s, p in changes if s in ("A", "M") and p in tests}
    for i in red:  # reviewer B: a RED must PASS in the delta, so it may not vanish from the head
        path, *parts = i.split("::")
        if path not in files or not {p.split("[")[0] for p in parts} <= _defined(files[path]):
            raise Refused(f"RED id {i} is gone from the head -- its removal needs both reviewers")
    if since is not None:  # reviewer B: an unrelated edit may not re-roll a flaky RED
        reached = _walk(files, facts, tests, since[1])
        cold = sorted(i for i in since[0] if i.split("::", 1)[0] not in reached)
        if cold:
            raise Refused(f"the diff since the last link does not reach RED {cold[:5]} (a re-roll)")
    seen = _walk(files, facts, tests, changes)
    hooks = sorted(rel for rel in seen if rel.rsplit("/", 1)[-1] == "conftest.py")
    if hooks:
        raise Refused(f"the change reaches {hooks} -- its collection hooks are out of reach")
    picked |= seen & tests
    listers = {rel for rel in tests if facts[rel][2]}  # a lister sees any add, edit or delete
    picked |= listers
    picked |= {a for a in always if a in tests}
    ids = sorted(i for i in set(red) if i.split("::", 1)[0] not in picked)
    partial = {i.split("::", 1)[0] for i in ids}
    carried = [f"{t} partial" if t in partial else t for t in sorted(tests - picked)]
    return sorted(picked) + ids, carried, len(listers)


def verify_red(red: list[str], junit: list[Path]) -> list[str]:
    """Every chain RED id must be collected and PASS (not fail, error, skip or xfail) in the delta.
    A file-level RED (a collection error) passes only when the file collects at least one case and
    every case in it passes."""
    import xml.etree.ElementTree as ET  # noqa: PLC0415

    seen: dict[tuple[str, str], bool] = {}
    for j in junit:
        for tc in ET.parse(j).getroot().iter("testcase"):
            ok = not any(c.tag in ("failure", "error", "skipped") for c in tc)
            key = (tc.get("classname", ""), tc.get("name", ""))
            seen[key] = seen.get(key, True) and ok
    bad = []
    for i in red:
        path, *parts = i.split("::")
        mod = path[:-3].replace("/", ".")
        if not parts:
            cases = [ok for (c, _), ok in seen.items() if c == mod or c.startswith(mod + ".")]
            if not cases:
                bad.append(f"{i}: not collected")
            elif not all(cases):
                bad.append(f"{i}: did not pass")
            continue
        key = (".".join([mod, *parts[:-1]]), parts[-1])
        if key not in seen:
            bad.append(f"{i}: not collected")
        elif not seen[key]:
            bad.append(f"{i}: did not pass")
    return bad


# --- git and the command line -----------------------------------------------------------------------


def _git(*args: str, root: Path = ROOT) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _is_ancestor(a: str, b: str, root: Path) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root).returncode == 0


def _diff(base: str, root: Path) -> list[tuple[str, str]]:
    out = []
    for line in _git("diff", "--name-status", "--no-renames", base, "HEAD", root=root).splitlines():
        status, path = line.split("\t", 1)
        out.append((status[0], path))
    return out


def check(chain: list[Path], root: Path = ROOT) -> tuple[list[dict], list[tuple[str, str]]]:
    if _git("status", "--porcelain", root=root).strip():
        raise Refused("the tree is dirty -- a delta battery measures a committed head")
    results = []
    for p in chain:
        r = parse_result(p.read_text(encoding="utf-8"))
        r["sha"] = hashlib.sha256(p.read_bytes()).hexdigest()
        r["path"] = str(p.resolve())
        results.append(r)
    check_chain(results, env_key(root))
    heads = [r.get("head", "") for r in results] + [_git("rev-parse", "HEAD", root=root).strip()]
    if not all(_is_ancestor(a, b, root) for a, b in zip(heads, heads[1:], strict=False)):
        raise Refused("each head in the chain must descend from the one before it")
    if not _git("diff", "--name-only", heads[-2], "HEAD", root=root).strip():
        raise Refused(
            "nothing changed since the last link -- a re-roll of the same code is refused"
        )
    changes = _diff(heads[0], root)
    check_changes(changes)
    results[-1]["since"] = _diff(heads[-2], root)
    return results, changes


def delta_from_args(results: list[dict]) -> list[str]:
    return [f"--delta-from={r.get('label')},{r.get('head')},{r['sha']}" for r in results]


def self_check() -> int:
    failures = []

    def refuses(fn, *a) -> bool:
        try:
            fn(*a)
        except Refused:
            return True
        return False

    done = ",".join(f"{s}=done" for s in PYTEST_STAGES)
    sel = {"mode": "selected", "envkey": "k", "stages": done}
    if not refuses(check_changes, [("M", "src/snn_data_lake/engine/brain.py")]):
        failures.append("a src/ change was not refused")
    if not refuses(check_changes, [("M", "tests/conftest.py")]):
        failures.append("a conftest.py change was not refused")
    if refuses(check_changes, [("M", "tests/test_x.py"), ("A", "docs/a.md")]):
        failures.append("an allowlisted diff was refused")
    if not refuses(check_chain, [sel, *[{"mode": "delta"}] * MAX_DELTAS], "k"):
        failures.append(f"delta {MAX_DELTAS + 1} was not refused")
    if not refuses(check_chain, [sel], "other"):
        failures.append("a runtime key mismatch was not refused")
    if refuses(check_chain, [sel], "k") or not refuses(
        check_chain, [{**sel, "stages": done.replace("pool=done", "pool=stopped")}], "k"
    ):
        failures.append("the stages line did not gate the base battery")
    with tempfile.TemporaryDirectory() as d:
        t = Path(d) / "tests"
        t.mkdir()
        (t / "test_census.py").write_text(
            "import pathlib\nT = pathlib.Path(__file__).parent\nF = list(T.glob('test_*.py'))\n"
        )
        (t / "_helper.py").write_text("X = 1\n")
        (t / "test_user.py").write_text("def test_u():\n    from tests._helper import X\n")
        (t / "test_other.py").write_text("def test_o():\n    pass\n")
        run, carried, _ = select(Path(d), [("D", "tests/test_gone.py")], [], [])
        if "tests/test_census.py" not in run:
            failures.append("1216b: deleting a test did not select the tests/ lister")
        run, _, _ = select(
            Path(d), [("M", "tests/_helper.py")], ["tests/test_other.py::test_o"], []
        )
        if "tests/test_user.py" not in run or "tests/test_other.py::test_o" not in run:
            failures.append("a helper's function-local importer or a RED id was not selected")
        if not refuses(
            select, Path(d), [("M", "tests/test_other.py")], ["tests/test_other.py::test_gone"], []
        ):
            failures.append("a RED id removed by the fix was not refused")
        if "tests/test_other.py" not in carried:
            failures.append("an unreached test file was not carried")
    for f in failures:
        print(f"DELTA_BATTERY SELF-CHECK RED: {f}")
    print("delta_battery self-check " + ("FAILED" if failures else "OK"))
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="re-run a selected battery's head after test-only fixes"
    )
    ap.add_argument("--env-key", action="store_true")
    ap.add_argument("--check", nargs="+", type=Path, metavar="RESULT")
    ap.add_argument("--select", nargs="+", type=Path, metavar="RESULT")
    ap.add_argument("--always-run", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--verify", nargs="+", type=Path, metavar="OUT_THEN_JUNIT")
    args = ap.parse_args(argv)
    if args.env_key:
        print(env_key())
        return 0
    if args.verify:
        # reviewer B: the RED ids come from the chain's result files themselves (re-read, re-hashed),
        # not from red.txt, so an emptied list cannot pass; certify matches the shas to --delta-from.
        links = json.loads((args.verify[0] / "chain.json").read_text(encoding="utf-8"))
        shas, red = [], set()
        for link in links:
            rp = Path(link["path"])
            shas.append(_sha(rp))
            red |= set(parse_result(rp.read_text(encoding="utf-8"))["red"])
        red = sorted(red)
        bad = verify_red(red, args.verify[1:])
        (args.verify[0] / "verified.json").write_text(
            json.dumps(
                {
                    "passed": not bad,
                    "chain_shas": shas,
                    "junit": {str(j): _sha(j) for j in args.verify[1:]},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        for b in bad:
            print(f"RED NOT RE-MEASURED {b}")
        print(f"{len(red) - len(bad)} of {len(red)} RED id(s) passed")
        return 2 if bad else 0
    chain = args.check or args.select
    if not chain:
        return self_check()
    if args.select and not (args.always_run and args.out):
        ap.error("--select needs --always-run and --out")
    try:
        results, changes = check(chain)
    except Refused as e:
        print(f"REFUSED {e}")
        return 2
    print(" ".join(delta_from_args(results)))
    if args.select:
        always = args.always_run.read_text(encoding="utf-8").split()
        red = sorted({i for r in results for i in r["red"]})
        try:
            since = (results[-1]["red"], results[-1]["since"])
            run, carried, listers = select(ROOT, changes, red, always, since)
        except Refused as e:
            print(f"REFUSED {e}")
            return 2
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "selected.txt").write_text("\n".join(run) + "\n", encoding="utf-8")
        (args.out / "carried.txt").write_text("\n".join(carried) + "\n", encoding="utf-8")
        (args.out / "red.txt").write_text("\n".join(red) + "\n", encoding="utf-8")
        (args.out / "chain.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"selected {len(run)} ({listers} tree listers), carried {len(carried)} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
