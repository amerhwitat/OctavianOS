from __future__ import annotations
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CommandCatalogueToolsTest(unittest.TestCase):
    def test_linux_catalogue_audit_is_complete_and_evidence_scoped(self):
        catalog = ROOT / "catalogs/commands/chimera-command-list.json"
        doc = json.loads(catalog.read_text(encoding="utf-8"))
        self.assertEqual(len(doc["linux_bash"]), 301)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "provider-report.json"
            subprocess.run(
                [sys.executable, str(ROOT / "tools/command-catalog/audit-host-commands.py"),
                 "--catalog", str(catalog), "--output", str(out)],
                check=True, env={**os.environ, "PATH": os.environ.get("PATH", "")},
            )
            report = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(report["catalogue_entries"], 301)
            self.assertEqual(report["available"] + report["missing"] + report["special_shell_tokens"], 301)
            self.assertIn("does not prove", report["policy"])

    def test_arabic_alias_generation_is_utf8_and_opt_in(self):
        registry = ROOT / "catalogs/i18n/arabic-command-aliases.json"
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "aliases.sh"
            subprocess.run(
                [sys.executable, str(ROOT / "tools/command-catalog/generate-arabic-aliases.py"),
                 "--registry", str(registry), "--output", str(out)],
                check=True,
            )
            content = out.read_text(encoding="utf-8")
            self.assertIn("alias عرض=", content)
            self.assertIn("alias شبكة=", content)
            self.assertEqual(sum(line.startswith("alias ") for line in content.splitlines()), 12)

if __name__ == "__main__":
    unittest.main()
