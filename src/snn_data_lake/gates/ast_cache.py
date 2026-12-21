"""
ast_cache -- one in-process parse of each Python source text, shared by the static gates.

WHY (2026-12-13, thread "Speed up batteries with Rust hot paths"; evidence in project files
rust-hot-paths/PROFILE-RANKING-1213.md). The static gates re-parse the whole tree on every measure:
py-spy on tests/test_r02b_p6_rust.py's arm test put 43% of its time in `ast.parse` and ~45% in
walking, 96% interpreter. Parsing all of src/ + tools/ once costs ~2.4 s (cloud) and the gate tests
call it dozens of times per process. A content-keyed cache halved three gate tests (432 s -> 226 s,
same verdicts). Reviewers A+B (Dec 13): Python fix first; key on CONTENT, never on timestamps; a red
plants an edit after the cache is filled; a mutant that ignores the content must fail that red.

THE KEY IS THE SOURCE TEXT ITSELF (with the parse mode). A file edited after the cache was filled
is new text and is parsed fresh; nothing is ever served from a stale read. Callers still read the
file every time -- only the parse is shared.

CONTRACT: a returned tree is SHARED. A caller must never mutate it (no NodeTransformer, no attribute
writes on nodes). `mutated()` checks the contract (reviewer A): every cached tree must still dump
equal to a fresh parse of its source. selfcheck_cache rewrites nodes, so it keeps plain `ast.parse`;
move_gate must import nothing it measures, so it does too.
Bounded at MAXSIZE = 1024 entries (src/ + tools/ is ~460 files), oldest evicted first.
MEMORY (cloud, 3.15t, the 43 gate test files on 4 xdist workers): peak RSS per worker 1.0-2.0 GB
(sum 5.9 GB) vs 1.0-1.8 GB (sum 4.8 GB) without the cache; wall 661 s vs 1012 s.
"""

import ast
import sys

MAXSIZE = 1024
_CACHE = {}


def parse(source, filename="<unknown>", mode="exec"):
    """`ast.parse(source, filename, mode)`, shared for identical text. Bytes are parsed uncached.
    The key leaves the filename out: a tree holds no filename, so the same text under another path
    (the gate tests copy the tree into temp folders) shares one entry. A syntax error is never
    cached, so its message always names the caller's own filename."""
    if not isinstance(source, str):
        return ast.parse(source, filename=filename, mode=mode)
    key = (source, mode)
    hit = _CACHE.get(key)
    if hit is None:
        hit = (ast.parse(source, filename=filename, mode=mode), filename)
        if len(_CACHE) >= MAXSIZE:
            del _CACHE[next(iter(_CACHE))]
        _CACHE[key] = hit
    return hit[0]


def cache_clear():
    _CACHE.clear()


def mutated(cache=None):
    """Filenames whose cached tree no longer dumps equal to a fresh parse (the read-only contract)."""
    cache = _CACHE if cache is None else cache
    return [
        f
        for (src, mode), (tree, f) in cache.items()
        if ast.dump(tree, include_attributes=True)
        != ast.dump(ast.parse(src, filename=f, mode=mode), include_attributes=True)
    ]


def self_check(entry=parse, clear=cache_clear):
    """Planted-edit red: fill the cache, change the text, the new parse must see the edit."""
    a = "def f():\n    return 1\n"
    b = "def f():\n    return 2\n"
    clear()
    t1 = entry(a, "planted.py")
    hit = entry(a, "planted.py")
    t2 = entry(b, "planted.py")
    return t1 is hit and t2.body[0].body[0].value.value == 2


def _mutant():
    """Keys on filename only (ignores content): the stale-read defect the red exists for."""
    seen = {}

    def parse_m(source, filename="<unknown>", mode="exec"):
        if filename not in seen:
            seen[filename] = ast.parse(source, filename=filename, mode=mode)
        return seen[filename]

    return parse_m, seen.clear


class _Bump(ast.NodeTransformer):
    """A planted contract breaker: rewrites constants in a shared tree."""

    def visit_Constant(self, node):
        node.value = 99
        return node


def main():
    ok = self_check()
    mutant_caught = not self_check(*_mutant())
    cache_clear()
    parse("x = 1\n", "contract.py")
    clean = mutated() == []
    _Bump().visit(parse("x = 1\n", "contract.py"))
    transformer_caught = mutated() == ["contract.py"]
    cache_clear()
    print(
        f"ast_cache: planted edit re-parsed: {ok}; filename-keyed mutant caught: {mutant_caught}; "
        f"read-only contract clean: {clean}; planted NodeTransformer caught: {transformer_caught}"
    )
    assert ok, "RED: an edit after the cache was filled was served stale"
    assert mutant_caught, "RED: the planted-edit check cannot see a content-blind cache"
    assert clean and transformer_caught, "RED: the read-only contract check is blind"
    return 0


if __name__ == "__main__":
    sys.exit(main())
