from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]


class SvgaBootAndDesktopScrollTests(unittest.TestCase):
    def test_boot_menus_prefer_svga_800x600(self):
        for relative in ("boot/iso/grub.cfg", "boot/jasper/jasper.cfg"):
            with self.subTest(path=relative):
                config = (ROOT / relative).read_text(encoding="utf-8")
                gfxmode = next(line for line in config.splitlines() if line.startswith("set gfxmode="))
                self.assertTrue(gfxmode.startswith("set gfxmode=800x600,"), relative)

    def test_desktop_pages_allow_viewport_and_window_overflow(self):
        for relative in ("desktop/aurora-wayland-glass/index.html", "desktop/marine/index.html"):
            with self.subTest(path=relative):
                page = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn("body{overflow:auto}", page)
                self.assertIn("overflow:auto", page)
