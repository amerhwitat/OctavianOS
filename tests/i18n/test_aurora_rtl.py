from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_aurora_desktop_restores_saved_direction_before_shell_boot():
    html = (ROOT / "desktop/aurora-shell/index.html").read_text(encoding="utf-8")
    assert 'localStorage.getItem("aurora.direction")' in html
    assert html.index('document.documentElement.dir = direction') < html.index('assets/shell.js')

def test_aurora_settings_exposes_persistent_rtl_choice():
    js = (ROOT / "desktop/aurora-shell/assets/apps.js").read_text(encoding="utf-8")
    assert '"direction"' in js
    assert '"rtl", "Right to left (Arabic)"' in js
    assert 'localStorage.setItem("aurora.direction", select.value)' in js

def test_aurora_rtl_rules_cover_desktop_panels_and_terminal():
    css = (ROOT / "desktop/aurora-shell/assets/shell.css").read_text(encoding="utf-8")
    assert 'html[dir="rtl"]' in css
    assert 'unicode-bidi: plaintext' in css
    assert 'direction: ltr' in css

def test_aurora_defaults_to_arabic_rtl_unless_user_saved_another_direction():
    html = (ROOT / "desktop/aurora-shell/index.html").read_text(encoding="utf-8")
    assert 'localStorage.getItem("aurora.language") || "ar"' in html
    assert 'savedDirection || (language === "ar" ? "rtl" : "ltr")' in html
    assert 'document.documentElement.dir = "rtl"' in html
    assert html.index('document.documentElement.dir = direction') < html.index('assets/shell.js')

def test_live_image_builder_keeps_noto_fonts_for_arabic_rendering():
    builder = (ROOT / "live-image/build.sh").read_text(encoding="utf-8")
    assert "fonts-noto-core" in builder
    assert "Keep Noto fonts" in builder
    assert 'rm -rf "$WORK"/usr/share/fonts/truetype/noto' not in builder
