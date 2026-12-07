"""OctavianOS desktop interaction contract.

Covers the pointer semantics and overflow behaviour the shell promises:

* one click selects, a second click renames, two open, three show Properties;
* the disambiguation window is short and shared, so the native double-click
  event cannot fire a second action;
* an overflowing icon grid or window body scrolls in both axes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / "desktop/aurora-shell/assets/shell.js"
STYLE = ROOT / "desktop/aurora-shell/assets/shell.css"


def test_icons_support_single_double_and_triple_click_actions():
    source = SHELL.read_text(encoding="utf-8")
    assert "OCTAVIAN_TRIPLE_CLICK" in source
    assert "clickCount += 1" in source
    assert "count === 1" in source
    assert "count === 2" in source
    assert "iconProperties(icon)" in source
    # The disambiguation window must be short enough to feel responsive.
    assert "}, 280);" in source
    # The old split handlers would double-fire after the timer.
    assert 'addEventListener("dblclick"' not in source.split("function iconNode")[1].split("function select")[0]


def test_overflowing_desktop_and_windows_have_both_scrollbars():
    css = STYLE.read_text(encoding="utf-8")
    assert "OctavianOS scrollbars (vertical + horizontal)" in css
    assert "#desktopIcons {" in css
    assert ".window .body," in css
    assert "#startMenu {" in css
    # Both axes must be sized, not just the vertical scrollbar.
    assert "width: 12px;" in css
    assert "height: 12px;" in css
    assert "scrollbar-width: thin" in css
    assert "overflow: auto;" in css


def test_ctrl_wheel_and_named_views_share_one_clamp():
    source = SHELL.read_text(encoding="utf-8")
    assert 'document.addEventListener("wheel"' in source
    assert "!event.ctrlKey" in source
    assert "applyIconSize(state.iconSize +" in source
    assert "Math.max(24, Math.min(112" in source
    assert "function setIconView(mode)" in source
    assert "large: 96, medium: 56, small: 32" in source
    assert 'key === "1" ? "large"' in source
    assert 'save("iconView", mode)' in source
    assert 'load("iconView", null)' in source


def test_opacity_is_user_controlled_and_persisted():
    source = SHELL.read_text(encoding="utf-8")
    css = STYLE.read_text(encoding="utf-8")
    apps = (ROOT / "desktop/aurora-shell/assets/apps.js").read_text(encoding="utf-8")
    assert "function applyVisualPreferences()" in source
    assert "function setVisualOpacity(kind, value)" in source
    assert "--window-opacity" in source and "--menu-opacity" in source
    assert "Math.max(35, Math.min(100" in source
    assert ".window { opacity: var(--window-opacity); }" in css
    assert "#menubar, #taskbar, #dock, #startMenu, #ctxMenu { opacity: var(--menu-opacity); }" in css
    assert "Window opacity" in apps
    assert "A.setVisualOpacity(kind, range.value)" in apps


def test_interaction_evidence_is_bound_to_shipped_files():
    import hashlib
    import json

    record = json.loads((ROOT / "desktop/aurora-shell/INTERACTION-EVIDENCE.json").read_text(encoding="utf-8"))
    assert record["all_checks_passed"] is True, record.get("checks")
    assert record["scope"].startswith("browser checkout")
    for rel, meta in record["source_files"].items():
        actual = hashlib.sha256((ROOT / "desktop/aurora-shell" / rel).read_bytes()).hexdigest()
        assert actual == meta["sha256"], f"evidence is stale for {rel}; regenerate it"

