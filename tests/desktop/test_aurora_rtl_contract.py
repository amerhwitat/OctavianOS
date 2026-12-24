from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_aurora_language_switch_persists_arabic_rtl():
    html = (ROOT / "desktop/aurora-shell/index.html").read_text(encoding="utf-8")
    js = (ROOT / "desktop/aurora-shell/assets/aurora-language.js").read_text(encoding="utf-8")
    css = (ROOT / "desktop/aurora-shell/assets/shell.css").read_text(encoding="utf-8")
    assert 'src="assets/aurora-language.js"' in html
    assert 'document.documentElement.lang = resolved' in js
    assert 'document.documentElement.dir = resolved === "ar" ? "rtl" : "ltr"' in js
    assert 'store("language", resolved)' in js
    assert 'store("direction", resolved === "ar" ? "rtl" : "ltr")' in js
    assert 'setAttribute("aria-pressed", String(resolved === "ar"))' in js
    assert 'html[dir="rtl"]' in css
    assert 'Noto Sans Arabic' in css
    assert "العربية" in js
