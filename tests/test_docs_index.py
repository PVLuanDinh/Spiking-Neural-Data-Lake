"""docs/INDEX.md names every file in docs/ and nothing that is not there.

Added 2026-12-17 (Luan: "Close all the gaps"). A fresh agent finds the docs through this map, so a
stale map hides files. Each failure says how to fix it. It lists docs/ (os.scandir), which the
docs-only battery's runtime map records (its os.listdir/os.scandir audit events), so a docs-only
push that adds a file still selects this test."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"`([^`/]+\.(?:md|json))`")


def index_problems(index_text, files):
    named = set(NAME.findall(index_text))
    missing = sorted(set(files) - named - {"INDEX.md"})
    stale = sorted(named - set(files))
    return [f"docs/{f} is not in docs/INDEX.md: add one line for it" for f in missing] + [
        f"docs/INDEX.md names docs/{f}, which does not exist: remove or rename that line"
        for f in stale
    ]


def test_index_matches_docs_folder():
    docs = ROOT / "docs"
    files = [p.name for p in docs.iterdir() if p.is_file() and p.suffix in (".md", ".json")]
    assert index_problems((docs / "INDEX.md").read_text(encoding="utf-8"), files) == []


def test_index_red_missing_and_stale():
    got = index_problems("- `A.md`: a\n- `GONE.md`: b\n", ["A.md", "NEW.md", "INDEX.md"])
    assert got == [
        "docs/NEW.md is not in docs/INDEX.md: add one line for it",
        "docs/INDEX.md names docs/GONE.md, which does not exist: remove or rename that line",
    ]


def test_agents_md_points_at_index():
    assert "docs/INDEX.md" in (ROOT / "AGENTS.md").read_text(encoding="utf-8")
