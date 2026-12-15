"""SVGA-first boot and Init.mp4 firmware fallback contract tests."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "live-image" / "build.sh"


class SvgaBootFallbackTests(unittest.TestCase):
    def test_real_init_video_is_present_and_frames_are_staged(self):
        self.assertTrue((ROOT / "desktop/aurora/assets/Init.mp4").is_file())
        self.assertIn('BOOT_VIDEO="$PAY/desktop/aurora/assets/Init.mp4"', BUILD.read_text())
        self.assertIn("tpad=stop_mode=clone:stop_duration=12", BUILD.read_text())
        self.assertIn('-frames:v 12 -start_number 1', BUILD.read_text())
        self.assertIn(r'frame-\$frame.png', BUILD.read_text())

    def test_grub_prefers_svga_and_uses_serial_and_graphical_fallback(self):
        source = BUILD.read_text()
        self.assertIn("set gfxmode=800x600,1024x768", source)
        self.assertIn("terminal_output gfxterm console serial", source)
        self.assertIn("insmod png", source)
        self.assertIn(r"background_image --mode stretch /boot/visual/init-frames/frame-\$frame.png", source)

    def test_kernel_boot_entries_keep_verbose_console_logging(self):
        source = BUILD.read_text()
        self.assertIn("console=tty0 console=ttyS0,115200n8 loglevel=7", source)
        self.assertNotIn("quiet loglevel=3", source)


if __name__ == "__main__":
    unittest.main()
