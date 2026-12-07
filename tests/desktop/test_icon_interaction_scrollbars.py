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
