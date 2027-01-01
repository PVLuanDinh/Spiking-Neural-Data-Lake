# distinct-from: gates/method_dormancy_gate.py -- counts live-path call sites of learning-verb METHODS; this counts readers of four named past-episode stores per (enclosing function, attribute)
# distinct-from: instruments/eligible_circuit_census.py -- finds CONSTRUCTION sites of object handles in driver classes; this counts every touch of four store attributes, keyed by enclosing function
# distinct-from: instruments/sleep_pruner_census.py -- a sleep-pruning workload census at runtime; no AST walk of store readers
"""CI1's R-L5 census (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s3.3 R-L5 and its SITE KEY).

An AST walk of engine/brain.py counts, per (enclosing function qualname, attribute), every touch of the four stores
s3.8 rows 7-17 audit: the episode consolidator (`self._episode_consolidator`), the in-memory episodic store
(`self._episodic`), the lake episode records (`save_episode` / `load_episodes` / `iter_episodes` / `recall_episode_durable` and
`self._episode_window`) and `Brain.buffer`. Keyed by symbol, never by line number. The counts must equal EXPECTED, the
census taken at this build (re-pinned in the CI1 A-section at the freeze head): a new reader, or a changed count for a
symbol, reds it, and the row goes to SWITCH or STOP (s3.3).
"""

import ast
import collections
from pathlib import Path

STORE_ATTRS = frozenset({"_episode_consolidator", "_episodic", "buffer", "_episode_window"})
STORE_CALLS = frozenset(
    {"iter_episodes", "load_episodes", "recall_episode_durable", "save_episode"}
)
BRAIN_SRC = Path(__file__).resolve().parents[1] / "engine" / "brain.py"

#: taken on claude/project-thread-gseyoc after 0f6504e6 (CI1 driver); pinned again in the CI1 A-section
EXPECTED = {
    ("Brain.__init__", "_episode_consolidator"): 3,
    ("Brain.__init__", "_episode_window"): 1,
    ("Brain.__init__", "_episodic"): 3,
    ("Brain.__init__", "buffer"): 1,
    ("Brain._append_learner_event", "save_episode"): 1,
    # 2026-12-29 (PR 314): a boot already refused for a bad posed source walks its rows once more, only to
    # name the reason; the row's text goes into the refusal, nothing reaches a store or the grower
    ("Brain._r2_boot", "iter_episodes"): 1,
    ("Brain._restore_episodes", "_episode_consolidator"): 3,
    ("Brain._restore_episodes", "_episode_window"): 1,
    ("Brain._restore_episodes", "load_episodes"): 1,
    # 2026-12-24 (P4b part 2): the boot refills the recall store from the lake's episodes. A new writer, not a reader: chat and the percept route still read it, and
    # neither feeds the grower directly. The percept route's recall adds to the action choice, so after
    # a restart it can change the first actions, where the store used to start empty
    ("Brain._restore_recall", "_episode_consolidator"): 2,
    ("Brain._restore_recall", "_episode_window"): 1,
    ("Brain._restore_recall", "_episodic"): 3,
    ("Brain._restore_recall.lake", "iter_episodes"): 1,
    ("Brain._route_percept_to_action", "_episodic"): 2,
    ("Brain._sleep_tick", "_episode_consolidator"): 3,
    ("Brain._sleep_tick", "buffer"): 1,
    ("Brain._w8_tick", "_episode_consolidator"): 6,
    ("Brain._w8_tick", "_episode_window"): 2,
    ("Brain._w8_tick", "_episodic"): 2,
    ("Brain._w8_tick", "save_episode"): 1,
    ("Brain._wake_tick", "buffer"): 1,
    ("Brain.recall_episode_durable", "_episode_consolidator"): 2,
    ("Brain.recall_episode_durable", "_episode_window"): 3,
    ("Brain.recall_episode_durable", "load_episodes"): 2,  # piece 2: the LakeChanged re-read
    ("Brain.respond", "_episode_consolidator"): 3,
    ("Brain.respond", "_episodic"): 2,
    ("Brain.respond", "recall_episode_durable"): 1,
}

#: a planted test-only consumer: a store read inside the wake tick that would feed the grower
PLANTED = "\n\nclass Brain:\n    def _wake_tick(self):\n        return self._episodic\n"


def census(source):
    """{(qualname, attribute): count} over the source text."""
    counts = collections.Counter()

    class _Walk(ast.NodeVisitor):
        def __init__(self):
            self.stack = []

        def _scoped(self, node):
            self.stack.append(node.name)
            self.generic_visit(node)
            self.stack.pop()

        visit_ClassDef = visit_FunctionDef = visit_AsyncFunctionDef = _scoped

        def visit_Attribute(self, node):
            own = isinstance(node.value, ast.Name) and node.value.id == "self"
            if (own and node.attr in STORE_ATTRS) or node.attr in STORE_CALLS:
                counts[(".".join(self.stack), node.attr)] += 1
            self.generic_visit(node)

        def visit_Name(self, node):
            if node.id in STORE_CALLS:
                counts[(".".join(self.stack), node.id)] += 1

    _Walk().visit(ast.parse(source))
    return dict(counts)


def drift(source=None):
    """{key: (expected, found)} for every symbol whose count differs from EXPECTED (empty = the census holds)."""
    found = census(BRAIN_SRC.read_text(encoding="utf-8") if source is None else source)
    keys = set(found) | set(EXPECTED)
    return {
        k: (EXPECTED.get(k, 0), found.get(k, 0))
        for k in sorted(keys)
        if EXPECTED.get(k, 0) != found.get(k, 0)
    }


def main() -> int:
    assert drift() == {}, drift()
    planted = drift(BRAIN_SRC.read_text(encoding="utf-8") + PLANTED)
    assert planted == {("Brain._wake_tick", "_episodic"): (0, 1)}, planted
    print("ci1_census: R-L5 store-reader census holds; a planted reader in _wake_tick reds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
