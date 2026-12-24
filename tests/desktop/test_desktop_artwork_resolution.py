"""Desktop artwork and display-mode menu safety contracts."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / "desktop/aurora-shell/assets/shell.js"
CATALOG = ROOT / "desktop/artwork/wallpapers.json"
WALLPAPER = ROOT / "desktop/artwork/aurora-mountain-dusk.svg"


class DesktopArtworkAndResolutionTests(unittest.TestCase):
    def test_bundled_wallpaper_is_local_and_declared_for_all_profiles(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        entry = next(item for item in data["wallpapers"] if item["id"] == "aurora-mountain-dusk")
        self.assertEqual(entry["desktop"], "all")
        self.assertTrue((CATALOG.parent / entry["local_file"]).is_file())
        self.assertIn("<svg", WALLPAPER.read_text(encoding="utf-8"))

    def test_shell_loads_current_catalog_shape_and_recovers_missing_icons(self):
        source = SHELL.read_text(encoding="utf-8")
        self.assertIn('../artwork/wallpapers.json', source)
        self.assertIn('payload.wallpapers || []', source)
        self.assertIn('img.addEventListener("error"', source)
        self.assertIn('appGlyphNode(icon.glyph, ICON_SYMBOLS[icon.id])', source)

    def test_resolution_menu_requires_real_native_backend(self):
        source = SHELL.read_text(encoding="utf-8")
        self.assertIn('label: "Display resolution…"', source)
        self.assertIn('window.chimeraDisplay', source)
        self.assertIn('typeof bridge.getModes === "function"', source)
        self.assertIn('typeof bridge.setMode === "function"', source)
        self.assertIn('result.ok !== true', source)
        self.assertIn('Native resolution control unavailable', source)


if __name__ == "__main__":
    unittest.main()
