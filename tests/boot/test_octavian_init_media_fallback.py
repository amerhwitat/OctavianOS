from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
VENDOR_MEDIA = ROOT / "vendor" / "chimera-ii-os" / "source" / "desktop" / "aurora" / "assets"
BUILD = ROOT / "boot" / "iso" / "build-iso.sh"
GRUB = ROOT / "boot" / "iso" / "grub.cfg"

class OctavianInitMediaTests(unittest.TestCase):
    def test_iso_builder_stages_video_and_all_svga_frames(self):
        source = BUILD.read_text(encoding="utf-8")
        self.assertIn('"$ISO_ROOT/boot/grub/Init.mp4"', source)
        self.assertIn('"$ISO_ROOT/boot/visual/Init.mp4"', source)
        self.assertIn('"$ISO_ROOT/boot/visual/init-frames/frame-$frame.png"', source)
        for n in range(1, 13):
            self.assertTrue((VENDOR_MEDIA / "init-frames" / f"frame-{n:02d}.png").is_file())

    def test_grub_prefers_svga_and_plays_frame_fallback(self):
        source = GRUB.read_text(encoding="utf-8")
        self.assertIn("set gfxmode=800x600", source)
        self.assertIn("set octavian_gfx=1", source)
        self.assertIn("/boot/visual/init-frames/frame-01.png", source)
        self.assertIn("sleep 1", source)
        self.assertIn("chm.log=verbose", source)

if __name__ == "__main__":
    unittest.main()
