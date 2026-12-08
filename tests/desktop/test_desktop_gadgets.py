"""Desktop gadget rail contract for OctavianOS.

The rail must be useful without pretending to be a native provider:

* it mounts into `#desktop` and never duplicates itself;
* the clock and session cards read real values from the browser session;
* geolocation is requested only after an explicit button press;
* the Arabic switch relabels the rail and flips direction;
* the stylesheet keeps the rail above the wallpaper and inside the viewport.

Runs under `python -m unittest discover -s tests/desktop`.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL_DIR = ROOT / "desktop" / "aurora-shell"
GADGETS = SHELL_DIR / "assets" / "apps-gadgets.js"
STYLE = SHELL_DIR / "assets" / "shell.css"
INDEX = SHELL_DIR / "index.html"


class DesktopGadgetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = GADGETS.read_text(encoding="utf-8")

    def test_shell_loads_the_rail_after_the_shell(self) -> None:
        html = INDEX.read_text(encoding="utf-8")
        self.assertIn('src="assets/apps-gadgets.js"', html)
        self.assertLess(html.index('src="assets/shell.js"'), html.index('src="assets/apps-gadgets.js"'))
        self.assertLess(html.index('src="assets/apps-gadgets.js"'), html.index("Aurora.boot()"))

    def test_rail_mounts_once_and_registers_a_panel(self) -> None:
        self.assertIn('querySelector("#desktopGadgets")', self.source)
        self.assertIn('host.id = "desktopGadgets"', self.source)
        self.assertIn('A.registerApp({', self.source)
        self.assertIn('id: "gadgets"', self.source)
        self.assertIn("A.registerPanel({", self.source)
        self.assertIn('addEventListener("aurora:ready"', self.source)

    def test_clock_and_session_are_live_not_placeholders(self) -> None:
        # Real values: Intl formatting for the clock, navigator/screen facts
        # for the session card. No hard-coded times or host metrics.
        self.assertIn("new Intl.DateTimeFormat", self.source)
        self.assertIn("setInterval(tick, 1000)", self.source)
        self.assertIn("navigator.hardwareConcurrency", self.source)
        self.assertIn("window.innerWidth", self.source)
        self.assertNotRegex(self.source, r"\b(9[0-9]|1[0-9]{2})%\s*(CPU|RAM)")

    def test_geolocation_requires_an_explicit_click(self) -> None:
        # The only call site is inside requestWeather, and requestWeather is
        # bound to button clicks (rail + app), never invoked during mount.
        call_sites = [m.start() for m in re.finditer(r"getCurrentPosition\(", self.source)]
        self.assertEqual(len(call_sites), 1, "unexpected geolocation call sites")
        function_at = self.source.index("function requestWeather(")
        self.assertGreater(call_sites[0], function_at)
        mount_block = self.source.split("function mountGadgets(")[1].split("function requestWeather(")[0]
        self.assertNotIn("requestWeather(", mount_block)
        self.assertIn('button.addEventListener("click", requestWeather)', self.source)
        self.assertIn('nodes.button = button', self.source)
        # No background polling of the weather service either.
        self.assertNotIn("setInterval(requestWeather", self.source)
        self.assertNotIn("setInterval(fetch", self.source)

    def test_fetch_only_happens_after_position_is_granted(self) -> None:
        granted_at = self.source.index("navigator.geolocation.getCurrentPosition")
        fetch_at = self.source.index("const response = await fetch(url)")
        self.assertGreater(fetch_at, granted_at)
        self.assertIn("https://api.open-meteo.com/v1/forecast?", self.source)

    def test_arabic_labels_and_direction_are_shipped(self) -> None:
        self.assertIn("أدوات سطح المكتب", self.source)
        self.assertIn('addEventListener("aurora:language"', self.source)
        self.assertIn("LABELS[document.documentElement.lang === \"ar\" ? \"ar\" : \"en\"]", self.source)

    def test_stylesheet_positions_the_rail_logically(self) -> None:
        css = STYLE.read_text(encoding="utf-8")
        self.assertIn("desktop gadget rail", css)
        self.assertIn("#desktopGadgets {", css)
        self.assertIn("inset-inline-end", css)
        self.assertIn('html[dir="rtl"] #desktopGadgets .meta', css)
        self.assertIn("pointer-events: auto", css)
        self.assertIn("@media (max-width: 700px)", css)


if __name__ == "__main__":
    unittest.main()
