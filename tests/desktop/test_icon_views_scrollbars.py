from pathlib import Path
import unittest

CSS = Path(__file__).parents[2] / "desktop" / "aurora-shell" / "assets" / "shell.css"

class DesktopScrollbarTests(unittest.TestCase):
    def test_icon_surface_and_window_bodies_scroll_both_axes(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertIn("#desktopIcons {\n  overflow: auto;", css)
        self.assertIn(".window .body,\n#startMenu {\n  overflow: auto;", css)
        self.assertIn("::-webkit-scrollbar-thumb", css)
        self.assertIn("scrollbar-width: thin", css)

if __name__ == "__main__":
    unittest.main()
