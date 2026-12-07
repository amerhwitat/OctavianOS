"""SVGA-first boot and firmware-safe Init.mp4 fallback contracts."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SvgIntroContract(unittest.TestCase):
    def test_grub_prefers_svga_and_plays_extracted_frames(self):
        grub = (ROOT / "boot/iso/grub.cfg").read_text(encoding="utf-8")
        self.assertIn("set gfxmode=800x600", grub)
        self.assertIn("terminal_output gfxterm serial", grub)
        self.assertIn("/boot/visual/init-frames/frame-$f.png", grub)
        self.assertIn("OCTAVIAN_MENU_READY", grub)
        self.assertIn("chm.log=verbose", grub)

    def test_iso_builder_extracts_twelve_svga_frames(self):
        builder = (ROOT / "boot/iso/build-iso.sh").read_text(encoding="utf-8")
        self.assertIn("ffmpeg", builder)
        self.assertIn("fps=2,scale=800:600", builder)
        self.assertIn("-frames:v 12", builder)
        self.assertIn("frame-%02d.png", builder)
        self.assertIn("Init.mp4", builder)

    def test_ci_installs_ffmpeg_and_allows_intro_duration(self):
        workflow = (ROOT / ".github/workflows/native-iso-candidate.yml").read_text(encoding="utf-8")
        self.assertIn("imagemagick ffmpeg qemu-system-x86", workflow)
        self.assertIn("timeout 60s qemu-system-x86_64", workflow)


if __name__ == "__main__":
    unittest.main()
