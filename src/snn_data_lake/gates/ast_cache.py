"""
ast_cache -- one in-process parse of each Python source text, shared by the static gates.

WHY (2026-12-13, thread "Speed up batteries with Rust hot paths"; evidence in project files
rust-hot-paths/PROFILE-RANKING-1213.md). The static gates re-parse the whole tree on every measure:
py-spy on tests/test_r02b_p6_rust.py's arm test put 43% of its time in `ast.parse` and ~45% in
walking, 96% interpreter. Parsing all of src/ + tools/ once costs ~2.4 s (cloud) and the gate tests
call it dozens of times per process. A content-keyed cache halved three gate tests (432 s -> 226 s,
same verdicts). Reviewers A+B (Dec 13): Python fix first; key on CONTENT, never on timestamps; a red
plants an edit after the cache is filled; a mutant that ignores the content must fail that red.

THE KEY IS THE SOURCE TEXT ITSELF (with filename and mode). A file edited after the cache was filled
is new text and is parsed fresh; nothing is ever served from a stale read. Callers still read the
file every time -- only the parse is shared.

CONTRACT: a returned tree is SHARED. A caller must never mutate it (no NodeTransformer, no attribute
writes on nodes). selfcheck_cache rewrites nodes, so it keeps plain `ast.parse`.
Bounded at MAXSIZE entries (whole tree ~460 files plus overlays; ~0.45 GB when full).
"""

import ast
import functools
import sys

MAXSIZE = 2048


@functools.lru_cache(maxsize=MAXSIZE)
def _parse(source, filename, mode):
    return ast.parse(source, filename=filename, mode=mode)


def parse(source, filename="<unknown>", mode="exec"):
    """`ast.parse(source, filename, mode)`, shared for identical text. Bytes are parsed uncached."""
    if not isinstance(source, str):
        return ast.parse(source, filename=filename, mode=mode)
    return _parse(source, filename, mode)


def self_check(cache=_parse, entry=parse):
    """Planted-edit red: fill the cache, change the text, the new parse must see the edit.
    Run once on the real cache, and once on a mutant keyed on filename only, which must fail."""
    a = "def f():\n    return 1\n"
    b = "def f():\n    return 2\n"
    cache.cache_clear()
    t1 = entry(a, "planted.py")
    hit = entry(a, "planted.py")
    t2 = entry(b, "planted.py")
    got = t2.body[0].body[0].value.value
    return t1 is hit and got == 2


def _mutant():
    """Keys on filename only (ignores content): the stale-read defect the red exists for."""
    seen = {}

    def parse_m(source, filename="<unknown>", mode="exec"):
        if filename not in seen:
            seen[filename] = ast.parse(source, filename=filename, mode=mode)
        return seen[filename]

    parse_m.cache_clear = seen.clear
    return parse_m


def main():
    ok = self_check()
    m = _mutant()
    mutant_caught = not self_check(cache=m, entry=m)
    _parse.cache_clear()
    print(f"ast_cache: planted edit re-parsed: {ok}; filename-keyed mutant caught: {mutant_caught}")
    assert ok, "RED: an edit after the cache was filled was served stale"
    assert mutant_caught, "RED: the planted-edit check cannot see a content-blind cache"
    return 0


if __name__ == "__main__":
    sys.exit(main())
