from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class AuroraRTLContractTests(unittest.TestCase):
    def test_language_switch_persists_arabic_rtl(self):
        html = (ROOT / "desktop/aurora-shell/index.html").read_text(encoding="utf-8")
        js = (ROOT / "desktop/aurora-shell/assets/aurora-language.js").read_text(encoding="utf-8")
        css = (ROOT / "desktop/aurora-shell/assets/shell.css").read_text(encoding="utf-8")
        self.assertIn('src="assets/aurora-language.js"', html)
        self.assertIn("document.documentElement.lang = resolved", js)
        self.assertIn('document.documentElement.dir = resolved === "ar" ? "rtl" : "ltr"', js)
        self.assertIn('store("language", resolved)', js)
        self.assertIn('store("direction", resolved === "ar" ? "rtl" : "ltr")', js)
        self.assertIn('setAttribute("aria-pressed", String(resolved === "ar"))', js)
        self.assertIn('html[dir="rtl"]', css)
        self.assertIn("Noto Sans Arabic", css)
        self.assertIn("العربية", js)


if __name__ == "__main__":
    unittest.main()
