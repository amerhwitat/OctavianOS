"""Pointer/touch and keyboard contracts for Aurora window management."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / "desktop/aurora-shell/assets/shell.js"
STYLE = ROOT / "desktop/aurora-shell/assets/shell.css"


class PointerWindowInteractionTests(unittest.TestCase):
    def test_window_drag_uses_pointer_events_and_capture(self):
        source = SHELL.read_text(encoding="utf-8")
        drag = source.split("function makeDraggable", 1)[1].split("function makeResizable", 1)[0]
        for token in ('addEventListener("pointerdown"', 'setPointerCapture',
                      'window.addEventListener("pointermove"', 'window.addEventListener("pointerup"',
                      'window.addEventListener("pointercancel"', 'lostpointercapture',
                      'event.pointerId !== activePointer'):
            self.assertIn(token, drag)

    def test_window_resize_supports_touch_pointer_and_keyboard(self):
        source = SHELL.read_text(encoding="utf-8")
        resize = source.split("function makeResizable", 1)[1].split("// ----", 1)[0]
        for token in ('addEventListener("pointerdown"', 'setPointerCapture',
                      'pointermove', 'pointerup', 'pointercancel',
                      'event.key === "ArrowLeft"', 'event.key === "ArrowRight"',
                      'event.key === "ArrowUp"', 'event.key === "ArrowDown"',
                      'aria-label", "Resize window"'):
            self.assertIn(token, resize)

    def test_touch_gestures_do_not_scroll_the_titlebar_or_resize_grip(self):
        css = STYLE.read_text(encoding="utf-8")
        self.assertRegex(css, r"\.window \.titlebar\s*\{[^}]*touch-action:\s*none")
        self.assertRegex(css, r"\.window \.resize\s*\{[^}]*touch-action:\s*none")

    def test_window_controls_have_accessible_names(self):
        source = SHELL.read_text(encoding="utf-8")
        self.assertGreaterEqual(source.count('setAttribute("aria-label", "Close window")'), 2)
        self.assertGreaterEqual(source.count('setAttribute("aria-label", "Minimise window")'), 2)
        self.assertGreaterEqual(source.count('setAttribute("aria-label", "Maximise window")'), 2)


if __name__ == "__main__":
    unittest.main()
