"""gates/ast_cache: the shared content-keyed parse (2026-12-13).

Reviewers A+B's conditions on PR 78: a planted edit is re-parsed, a content-blind mutant is
caught, and the read-only contract holds both at run time (every cached tree dumps equal to a
fresh parse after real gates ran in-process) and statically (no caller rewrites AST nodes)."""

import ast
import sys
from pathlib import Path

from snn_data_lake.gates import ast_cache

ROOT = Path(__file__).resolve().parents[1]

# names a gate binds AST nodes to; an attribute write on one of these is a node write
_NODE_NAMES = {"node", "n", "child", "sub", "tree", "fn", "stmt", "expr", "call", "target"}


def _callers():
    files = sorted((ROOT / "src" / "snn_data_lake").rglob("*.py")) + sorted(
        (ROOT / "tools").glob("*.py")
    )
    return [
        p
        for p in files
        if p.name != "ast_cache.py" and "ast_cache.parse(" in p.read_text(encoding="utf-8")
    ]


def node_writes(source):
    """(line, what) for every NodeTransformer subclass, and every setattr or attribute write on a
    node-named variable (and any `.parent`): the shapes that would mutate a shared tree."""
    out = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.ClassDef) and any(
            getattr(b, "attr", getattr(b, "id", "")) == "NodeTransformer" for b in n.bases
        ):
            out.append((n.lineno, f"NodeTransformer subclass {n.name}"))
        elif (
            isinstance(n, ast.Call)
            and getattr(n.func, "id", "") == "setattr"
            and n.args
            and getattr(n.args[0], "id", "") in _NODE_NAMES
        ):
            out.append((n.lineno, f"setattr({n.args[0].id}, ...)"))
        elif isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name):
                    if t.attr in ("parent", "_parent") or t.value.id in _NODE_NAMES:
                        out.append((n.lineno, f"{t.value.id}.{t.attr} ="))
    return out


def test_the_self_check_fires_its_reds():
    assert ast_cache.main() == 0


def test_the_static_scan_sees_its_planted_shapes():
    planted = (
        "import ast\n"
        "class T(ast.NodeTransformer):\n    pass\n"
        "for node in ast.walk(t):\n    node.parent = None\n    setattr(node, 'x', 1)\n"
    )
    assert [w for _, w in node_writes(planted)] == [
        "NodeTransformer subclass T",
        "node.parent =",
        "setattr(node, ...)",
    ]
    assert node_writes("self.x = 1\nfor node in ast.walk(t):\n    print(node.lineno)\n") == []


def test_no_caller_writes_to_a_shared_tree():
    callers = _callers()
    assert len(callers) >= 15, [p.name for p in callers]
    found = {p.name: w for p in callers if (w := node_writes(p.read_text(encoding="utf-8")))}
    assert found == {}, found


def test_real_gates_leave_every_cached_tree_untouched():
    """Real gates run in-process through the cache; every entry must still equal a fresh parse."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import p6_gate

        from snn_data_lake.gates import dormancy_gate, gradient_claim_gate, unit_label_gate

        ast_cache.cache_clear()
        p6_gate.measure(str(ROOT))
        gradient_claim_gate.census()
        unit_label_gate.main(["--assert"])
        dormancy_gate.coverage()
        assert len(ast_cache._CACHE) > 100
        assert ast_cache.mutated() == []
    finally:
        sys.path.remove(str(ROOT / "tools"))
        ast_cache.cache_clear()
