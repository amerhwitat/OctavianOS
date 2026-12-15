"""Tests for OctavianOS hosted session routing and honest readiness claims."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "live-image" / "lib"))
from session_status import SCHEMA, write_session_status


class SessionProfileRuntimeContractTests(unittest.TestCase):
    def test_all_published_profiles_have_consistent_session_manifests(self):
        expected = {"aurora", "marine", "freexp", "freewin11"}
        for profile in expected:
            path = ROOT / "desktop" / "sessions" / f"{profile}.json"
            document = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(document["schema"], "CHM-DESKTOP-SESSION-1")
            self.assertEqual(document["id"], profile)
            self.assertEqual(document["host_preview"]["protocol"], "x11")
            self.assertEqual(document["host_preview"]["launcher"], "/usr/local/bin/aurora-kiosk.py")
            self.assertEqual(document["host_preview"]["arguments"], [])
            self.assertEqual(document["target"]["protocol"], "wayland-native-pending")
            self.assertEqual(document["status"], "prototype")
            self.assertIn("desktop-shell-ready-marker", document["acceptance"])
        schema = json.loads((ROOT / "desktop/sessions/session-manifest.schema.json").read_text())
        self.assertEqual(set(schema["properties"]["id"]["enum"]), expected)
        shell = (ROOT / "desktop/aurora-shell/assets/shell.js").read_text()
        self.assertIn('freewin11: { name: "FreeWin11"', shell)
        self.assertIn('freexp: { name: "FreeXP Classic"', shell)
        self.assertIn('dataset.sessionProfile = name', shell)

    def test_boot_selection_points_to_every_profile_manifest(self):
        selection = json.loads((ROOT / "boot/live/desktop-sessions.json").read_text())
        profiles = {item["id"]: item for item in selection["sessions"]}
        self.assertEqual(set(profiles), {"aurora", "marine", "freexp", "freewin11"})
        self.assertEqual(selection["host_session_status"], "/run/aurora/session-status.json")
        self.assertFalse(selection["native_koronos_session_claimed"])
        for profile, item in profiles.items():
            self.assertEqual(item["launch_manifest"], f"/usr/share/octavianos/sessions/{profile}.json")
            self.assertEqual(item["status"], "prototype")

    def test_host_session_launcher_accepts_all_profiles_and_has_shell_fallback(self):
        launcher = (ROOT / "userspace/bin/aurora-session").read_text()
        for profile in ("aurora", "marine", "freexp", "freewin11"):
            self.assertIn(profile, launcher)
        self.assertIn("AURORA_SESSION_STATUS", launcher)
        self.assertIn("recovery shell", launcher.lower())
        self.assertIn("freexp|freewin11", launcher)
        self.assertIn("RuntimeDirectory=aurora", (ROOT / "userspace/systemd/aurora-session.service").read_text())
        self.assertIn('session_status.py', (ROOT / "live-image/build.sh").read_text())

    def test_kiosk_publishes_readiness_only_after_page_load_and_window_map(self):
        kiosk = (ROOT / "live-image/lib/aurora-kiosk.py").read_text()
        self.assertIn("WebKit2.LoadEvent.FINISHED", kiosk)
        self.assertIn('readiness["mapped"]', kiosk)
        self.assertIn('readiness["loaded"]', kiosk)
        self.assertIn('state="ready"', kiosk)
        self.assertIn("native Koronos session is not claimed", kiosk)

    def test_status_marker_is_atomic_and_explicitly_hosted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run/aurora/session-status.json"
            document = write_session_status(path, "freewin11", "file:///opt/aurora/desktop/index.html", state="ready")
            persisted = json.loads(path.read_text())
            self.assertEqual(document["schema"], SCHEMA)
            self.assertEqual(persisted["provider"], "linux-hosted-x11-webkitgtk")
            self.assertTrue(persisted["ready"])
            self.assertFalse(persisted["native_koronos_session_claimed"])
            self.assertEqual(persisted["profile"], "freewin11")

    def test_invalid_profile_and_state_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                write_session_status(Path(tmp) / "status.json", "unknown", "file:///x", state="ready")
            with self.assertRaises(ValueError):
                write_session_status(Path(tmp) / "status.json", "aurora", "file:///x", state="unknown")


if __name__ == "__main__":
    unittest.main()
