"""Aurora shell wallpaper catalog contract.

The OctavianOS live image generates `/opt/aurora/wallpapers/index.json`, but a
browser checkout serves the shell from the repository root. The catalog here
mirrors the staged artwork so the picker is populated and every swatch resolves
without a network request.

Runs under `python -m unittest discover -s tests/desktop`.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHELL_DIR = REPO / "desktop" / "aurora-shell"
CATALOG = REPO / "wallpapers" / "index.json"


class ShellWallpaperCatalogTests(unittest.TestCase):
    def test_shell_candidate_resolves_to_shipped_catalog(self) -> None:
        # shell.js probes ../../wallpapers/index.json first.
        self.assertEqual((SHELL_DIR / "../../wallpapers/index.json").resolve(), CATALOG.resolve())
        self.assertTrue(CATALOG.is_file(), "wallpaper catalog missing")

    def test_catalog_entries_are_unique_and_shipped(self) -> None:
        entries = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertIsInstance(entries, list)
        self.assertGreaterEqual(len(entries), 20)
        ids = [entry["id"] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)), "duplicate wallpaper ids")
        self.assertIn("octopus-aurora", ids)
        for entry in entries:
            self.assertTrue(entry["name"].strip())
            relative = entry.get("file") or entry.get("url")
            self.assertTrue(relative, entry)
            self.assertFalse(relative.startswith(("http://", "https://", "file:")), relative)
            self.assertTrue((CATALOG.parent / relative).resolve().is_file(), f"{entry['id']} -> {relative}")
