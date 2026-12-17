"""tools/smoke.py's picker (owner 2026-12-17, gap 1): changed tests first, then the safety set,
then direct importers of a changed src module; nothing twice, nothing that is not a test file."""

import importlib.util
import pathlib

_SPEC = importlib.util.spec_from_file_location(
    "smoke", pathlib.Path(__file__).resolve().parents[1] / "tools" / "smoke.py"
)
smoke = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(smoke)


def test_pick_orders_changed_safety_importers_without_repeats():
    texts = {t: "" for t in smoke.SAFETY}
    texts["test_a.py"] = "from snn_data_lake.engine import brain\n"
    texts["test_b.py"] = "import snn_data_lake.engine.brain as b\n"
    texts["test_c.py"] = "import snn_data_lake.engine.other\n"
    texts["test_home_guard.py"] = "from snn_data_lake.engine import brain\n"
    changed = ["tests/test_c.py", "src/snn_data_lake/engine/brain.py", "docs/X.md"]
    got = smoke.pick(changed, texts)
    assert got[0] == "test_c.py"
    assert got[1 : 1 + len(smoke.SAFETY)] == smoke.SAFETY
    assert got[1 + len(smoke.SAFETY) :] == ["test_a.py", "test_b.py"]


def test_pick_drops_deleted_or_unknown_files_and_keeps_the_safety_set():
    texts = {t: "" for t in smoke.SAFETY}
    assert smoke.pick(["tests/test_gone.py", "README.md"], texts) == smoke.SAFETY


def test_every_safety_file_exists():
    root = pathlib.Path(smoke.ROOT) / "tests"
    assert [t for t in smoke.SAFETY if not (root / t).is_file()] == []
