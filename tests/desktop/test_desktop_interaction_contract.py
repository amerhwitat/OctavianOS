"""Contract checks for the Aurora desktop interaction and overflow behavior."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class DesktopInteractionContract(unittest.TestCase):
    def test_click_sequences_and_icon_properties(self):
        js = (ROOT / "desktop/aurora-shell/assets/shell.js").read_text(encoding="utf-8")
        self.assertIn("clickCount >= 3", js)
        self.assertIn("iconProperties(icon)", js)
        self.assertIn("clickCount === 2", js)
        self.assertIn("openApp(icon.app", js)

    def test_large_medium_small_and_custom_icon_sizes(self):
        js = (ROOT / "desktop/aurora-shell/assets/shell.js").read_text(encoding="utf-8")
        for token in ('large: 96', 'medium: 56', 'small: 32', 'Ctrl+Shift+1', 'Ctrl+Shift+2', 'Ctrl+Shift+3'):
            self.assertIn(token, js)
        self.assertIn('event.ctrlKey', js)
        self.assertIn('addEventListener("wheel"', js)
        self.assertIn('save("iconView", mode)', js)

    def test_desktop_and_window_scrollbars_are_two_dimensional(self):
        css = (ROOT / "desktop/aurora-shell/assets/shell.css").read_text(encoding="utf-8")
        self.assertIn("#desktopIcons", css)
        self.assertIn("overflow: auto", css)
        self.assertIn("grid-auto-columns: calc(var(--icon-size) + 40px)", css)
        self.assertIn(".window .body::-webkit-scrollbar", css)
        self.assertIn("scrollbar-width: thin", css)


if __name__ == "__main__":
    unittest.main()
