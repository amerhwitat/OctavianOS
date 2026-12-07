"""Aurora shell wallpaper catalog contract.

The OctavianOS live image generates `/opt/aurora/wallpapers/index.json`, but a
browser checkout serves the shell from the repository root. The catalog here
mirrors the staged artwork so the picker is populated and every swatch resolves
without a network request.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHELL_DIR = REPO / "desktop" / "aurora-shell"
CATALOG = REPO / "wallpapers" / "index.json"


def test_shell_candidate_resolves_to_shipped_catalog() -> None:
    # shell.js probes ../../wallpapers/index.json first.
    assert (SHELL_DIR / "../../wallpapers/index.json").resolve() == CATALOG.resolve()
    assert CATALOG.is_file(), "wallpaper catalog missing"


def test_catalog_entries_are_unique_and_shipped() -> None:
    entries = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert isinstance(entries, list) and len(entries) >= 20
    ids = [entry["id"] for entry in entries]
    assert len(ids) == len(set(ids)), "duplicate wallpaper ids"
    assert "octopus-aurora" in ids
    for entry in entries:
        assert entry["name"].strip()
        relative = entry.get("file") or entry.get("url")
        assert relative, entry
        assert not relative.startswith(("http://", "https://", "file:")), relative
        assert (CATALOG.parent / relative).resolve().is_file(), f"{entry['id']} -> {relative}"
