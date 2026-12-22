from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
VENDOR_LIBRARY = ROOT / "vendor/chimera-ii-os/source/desktop/aurora/assets/library"
BUILDER = ROOT / "boot/iso/build-iso.sh"

class OctavianLibraryArtworkTests(unittest.TestCase):
    def test_library_wallpapers_are_available(self):
        expected = [
            "Aurora Wayland Desktop - boot background.jpg",
            "Aurora Wayland Desktop Showcase.png",
            "Aurora-Wayland-Glass-Desktop.png",
            "Aurora-Wayland-Glass-Desktop.png(1).jpg",
        ]
        for name in expected:
            self.assertTrue((VENDOR_LIBRARY / name).is_file(), name)

    def test_builder_stages_runtime_library_and_catalog(self):
        source = BUILDER.read_text(encoding="utf-8")
        self.assertIn('"$ISO_ROOT/usr/share/chimera/aurora/assets/library/"', source)
        self.assertIn('wallpaper-catalog.json', source)
        self.assertIn('"default":"Aurora Wayland Desktop - boot background.jpg"', source)
        self.assertIn('"$ISO_ROOT/boot/visual/library/$asset"', source)

if __name__ == "__main__":
    unittest.main()
