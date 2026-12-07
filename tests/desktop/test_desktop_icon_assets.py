"""Desktop icon artwork contract.

The desktop uses PNG tiles sliced from the two reference showcase sheets. Each
tile is named from an OCR label, never from a guess, and the slicer records the
source image hash, the label box and the output hash in `manifest.json`.

This test keeps the shipped files and the JS references honest:

* every manifest PNG exists and matches its recorded SHA-256;
* every `image: "assets/icons/sliced/..."` reference in the shell exists;
* every profile/app role in the manifest resolves to a shipped PNG;
* no tile is empty or the wrong size.

Runs under `python -m unittest discover -s tests/desktop`; Pillow is installed
by the desktop-artwork workflow.
"""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
ASSETS = REPO / "desktop" / "aurora-shell" / "assets"
SLICED = ASSETS / "icons" / "sliced"
MANIFEST = SLICED / "manifest.json"
SHELL = ASSETS / "shell.js"
REFERENCE = re.compile(r'image:\s*"(assets/icons/sliced/[^"]+)"')


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class DesktopIconAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not MANIFEST.is_file():
            raise unittest.SkipTest("run tools/assets/slice_desktop_icons.py first")
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        assert cls.manifest["schema"] == "CHIMERA-DESKTOP-ICON-MANIFEST-1"

    def test_manifest_tiles_match_recorded_hashes(self) -> None:
        icons = self.manifest["icons"]
        self.assertTrue(icons, "manifest has no icons")
        for icon in icons:
            path = SLICED / icon["png"]
            self.assertTrue(path.is_file(), f"missing tile {icon['png']}")
            self.assertEqual(sha256(path), icon["png_sha256"], f"hash drift for {icon['png']}")
            self.assertTrue(icon["label"].strip(), f"{icon['png']} has no label provenance")
            self.assertTrue(icon["source_sha256"], f"{icon['png']} has no source hash")

    def test_tiles_are_transparent_square_tiles(self) -> None:
        for icon in self.manifest["icons"]:
            with Image.open(SLICED / icon["png"]) as image:
                image = image.convert("RGBA")
                self.assertEqual(image.size, tuple(icon["png_size"]), icon["png"])
                self.assertEqual(image.width, image.height, icon["png"])
                self.assertEqual(image.width, 120, icon["png"])
                coverage = sum(value * count for value, count in enumerate(image.getchannel("A").histogram())) / 255
                self.assertGreater(coverage, 4000, f"{icon['png']} is nearly empty")
                self.assertIsNotNone(image.getbbox(), f"{icon['png']} is fully transparent")

    def test_shell_references_shipped_tiles(self) -> None:
        shipped = {icon["png"] for icon in self.manifest["icons"]}
        references = REFERENCE.findall(SHELL.read_text(encoding="utf-8"))
        self.assertTrue(references, "shell.js maps no sliced icon artwork")
        for reference in references:
            name = reference.rsplit("/", 1)[-1]
            self.assertIn(name, shipped, f"shell references unshipped tile {reference}")
            self.assertTrue((REPO / "desktop" / "aurora-shell" / reference).is_file(), reference)

    def test_manifest_roles_resolve(self) -> None:
        roles = self.manifest["roles"]
        self.assertTrue(roles.get("apps"), "manifest has no app roles")
        self.assertTrue(roles.get("profiles"), "manifest has no profile roles")
        for section in ("apps", "profiles"):
            for role, entry in roles[section].items():
                self.assertTrue((SLICED / entry["png"]).is_file(), f"{section}.{role} -> {entry['png']}")
                self.assertTrue(entry["label"].strip(), f"{section}.{role} has no label")

    def test_every_desktop_icon_app_has_a_role_or_glyph(self) -> None:
        """Mapped apps must resolve; unmapped icons intentionally keep their glyph."""
        shell = SHELL.read_text(encoding="utf-8")
        block = re.search(r"const DEFAULT_DESKTOP = \[(.*?)\n  \];", shell, re.S)
        self.assertTrue(block, "DEFAULT_DESKTOP block not found")
        apps = set(self.manifest["roles"]["apps"])
        for match in re.finditer(r'app:\s*"([^"]+)"(?:,\s*image:\s*"([^"]+)")?', block.group(1)):
            app, image = match.group(1), match.group(2)
            if image:
                self.assertIn(app, apps, f"{app} ships artwork but has no manifest role")
                self.assertTrue((REPO / "desktop" / "aurora-shell" / image).is_file(), image)
