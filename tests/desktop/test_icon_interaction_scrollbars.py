"""OctavianOS desktop interaction contract.

Covers the pointer semantics and overflow behaviour the shell promises:

* one click selects, a second click renames, two open, three show Properties;
* the disambiguation window is short and shared, so the native double-click
  event cannot fire a second action;
* an overflowing icon grid or window body scrolls in both axes;
* Ctrl+wheel and the named views share one 24-112 px clamp;
* window and menu opacity are user preferences, persisted across boots.

Runs under `python -m unittest discover -s tests/desktop`.
"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / "desktop/aurora-shell/assets/shell.js"
STYLE = ROOT / "desktop/aurora-shell/assets/shell.css"
APPS = ROOT / "desktop/aurora-shell/assets/apps.js"


class DesktopInteractionTests(unittest.TestCase):
    def test_icons_support_single_double_and_triple_click_actions(self) -> None:
        source = SHELL.read_text(encoding="utf-8")
        self.assertIn("OCTAVIAN_TRIPLE_CLICK", source)
        self.assertIn("clickCount += 1", source)
        self.assertIn("count === 1", source)
        self.assertIn("count === 2", source)
        self.assertIn("iconProperties(icon)", source)
        # The disambiguation window must be short enough to feel responsive.
        self.assertIn("}, 280);", source)
        # The old split handlers would double-fire after the timer.
        icon_node = source.split("function iconNode")[1].split("function select")[0]
        self.assertNotIn('addEventListener("dblclick"', icon_node)

    def test_overflowing_desktop_and_windows_have_both_scrollbars(self) -> None:
        css = STYLE.read_text(encoding="utf-8")
        self.assertIn("OctavianOS scrollbars (vertical + horizontal)", css)
        self.assertIn("#desktopIcons {", css)
        self.assertIn(".window .body,", css)
        self.assertIn("#startMenu {", css)
        # Both axes must be sized, not just the vertical scrollbar.
        self.assertIn("width: 12px;", css)
        self.assertIn("height: 12px;", css)
        self.assertIn("scrollbar-width: thin", css)
        self.assertIn("overflow: auto;", css)

    def test_ctrl_wheel_and_named_views_share_one_clamp(self) -> None:
        source = SHELL.read_text(encoding="utf-8")
        self.assertIn('document.addEventListener("wheel"', source)
        self.assertIn("!event.ctrlKey", source)
        self.assertIn("applyIconSize(state.iconSize +", source)
        self.assertIn("Math.max(24, Math.min(112", source)
        self.assertIn("function setIconView(mode)", source)
        self.assertIn("large: 96, medium: 56, small: 32", source)
        self.assertIn('key === "1" ? "large"', source)
        self.assertIn('save("iconView", mode)', source)
        self.assertIn('load("iconView", null)', source)

    def test_opacity_is_user_controlled_and_persisted(self) -> None:
        source = SHELL.read_text(encoding="utf-8")
        css = STYLE.read_text(encoding="utf-8")
        apps = APPS.read_text(encoding="utf-8")
        self.assertIn("function applyVisualPreferences()", source)
        self.assertIn("function setVisualOpacity(kind, value)", source)
        self.assertIn("--window-opacity", source)
        self.assertIn("--menu-opacity", source)
        self.assertIn("Math.max(35, Math.min(100", source)
        self.assertIn(".window { opacity: var(--window-opacity); }", css)
        self.assertIn("#menubar, #taskbar, #dock, #startMenu, #ctxMenu { opacity: var(--menu-opacity); }", css)
        self.assertIn("Window opacity", apps)
        self.assertIn("A.setVisualOpacity(kind, range.value)", apps)

    def test_interaction_evidence_is_bound_to_shipped_files(self) -> None:
        record = json.loads((ROOT / "desktop/aurora-shell/INTERACTION-EVIDENCE.json").read_text(encoding="utf-8"))
        self.assertIs(record["all_checks_passed"], True, record.get("checks"))
        self.assertTrue(record["scope"].startswith("browser checkout"))
        checks = record.get("checks", {})
        for name in ["single_click_selects_without_opening", "double_click_opens_window", "triple_click_shows_properties",
                     "ctrl_wheel_scales_icons", "icon_size_clamps_at_24", "named_view_large_is_96", "named_view_small_is_32",
                     "opacity_control_is_live", "gadget_rail_mounts", "gadget_clock_ticks",
                     "weather_never_auto_requests_location", "weather_click_requests_location", "geolocation_request_is_bounded",
                     "gadget_arabic_labels", "gadget_rtl_applied", "gadget_language_restored"]:
            self.assertIs(checks.get(name), True, name)
        post_capture = record.get("post_capture_changes", {})
        self.assertIn("assets/shell.js", post_capture)
        self.assertIn("profile registry", post_capture["assets/shell.js"])
        for rel, meta in record["source_files"].items():
            if rel in post_capture:
                continue
            actual = hashlib.sha256((ROOT / "desktop/aurora-shell" / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, meta["sha256"], f"evidence is stale for {rel}; regenerate it")


if __name__ == "__main__":
    unittest.main()
