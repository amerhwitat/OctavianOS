"""Contract tests for fail-closed Linux WebKit desktop-session selection."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "live-image" / "lib"))

from desktop_sessions import SessionResolutionError, resolve_session  # noqa: E402


MANIFEST = ROOT / "live-image" / "desktop-sessions.json"
EXPECTED_SESSIONS = {
    "aurora": ("Aurora Wayland Glass Desktop", "aurora-wayland-glass/index.html"),
    "marine": ("Marine Desktop", "marine/index.html"),
    "seelen-ui": ("Seelen UI Desktop", "seelen-ui/index.html"),
    "koronos-workbench": ("Koronos Workbench Desktop", "koronos-workbench/index.html"),
    "nova": ("Nova Desktop", "nova/index.html"),
    "mobile-edition": ("Mobile Edition", "mobile-edition/index.html"),
}


def staged_desktop_root(manifest: dict) -> tempfile.TemporaryDirectory:
    temporary = tempfile.TemporaryDirectory()
    root = Path(temporary.name) / "desktop"
    for session in manifest["sessions"]:
        entrypoint = root / session["entrypoint"]
        entrypoint.parent.mkdir(parents=True, exist_ok=True)
        entrypoint.write_text("<!doctype html>", encoding="utf-8")
    return temporary


def write_manifest(directory: Path, manifest: dict) -> Path:
    path = directory / "desktop-sessions.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


class DesktopSessionContractTests(unittest.TestCase):
    def test_manifest_declares_exactly_the_six_linux_webkit_sessions(self):
        """Catches a missing, renamed, duplicate, or unsupported session record."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        sessions = manifest["sessions"]

        self.assertEqual({session["id"] for session in sessions}, set(EXPECTED_SESSIONS))
        self.assertEqual(len(sessions), len(EXPECTED_SESSIONS))
        self.assertEqual(len({session["name"] for session in sessions}), len(EXPECTED_SESSIONS))
        for session in sessions:
            expected_name, expected_entrypoint = EXPECTED_SESSIONS[session["id"]]
            self.assertEqual(session["name"], expected_name)
            self.assertEqual(session["entrypoint"], expected_entrypoint)
            self.assertEqual(session["runtime"], "linux-webkit-session")
            self.assertEqual(session["architecture"], ["x86_64"])
            self.assertIn(session["status"], {"prototype", "experimental", "supported"})
            self.assertTrue(session["capability"])

        mobile = next(session for session in sessions if session["id"] == "mobile-edition")
        self.assertEqual(mobile["capability"], "responsive-x86_64")

    def test_resolve_session_returns_declared_staged_entrypoint(self):
        """Catches selection that does not resolve an allowlisted, staged page."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        with staged_desktop_root(manifest) as temporary:
            temporary_path = Path(temporary)
            manifest_path = write_manifest(temporary_path, manifest)
            desktop_root = temporary_path / "desktop"

            for session_id, (_, expected_entrypoint) in EXPECTED_SESSIONS.items():
                with self.subTest(session_id=session_id):
                    self.assertEqual(
                        resolve_session(manifest_path, session_id, desktop_root),
                        (desktop_root / expected_entrypoint).resolve(),
                    )

    def test_resolve_session_rejects_unknown_id(self):
        """Catches a resolver that turns an unlisted session ID into a file path."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        with staged_desktop_root(manifest) as temporary:
            temporary_path = Path(temporary)
            with self.assertRaisesRegex(SessionResolutionError, "unknown desktop session"):
                resolve_session(
                    write_manifest(temporary_path, manifest),
                    "../../not-a-session",
                    temporary_path / "desktop",
                )

    def test_resolve_session_rejects_manifest_with_unsupported_runtime(self):
        """Catches a manifest that advertises a backend the kiosk cannot launch."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        manifest["sessions"][0]["runtime"] = "native-wayland-session"
        with staged_desktop_root(manifest) as temporary:
            temporary_path = Path(temporary)
            with self.assertRaisesRegex(SessionResolutionError, "unsupported runtime"):
                resolve_session(
                    write_manifest(temporary_path, manifest),
                    "aurora",
                    temporary_path / "desktop",
                )

    def test_resolve_session_rejects_absolute_and_parent_traversal(self):
        """Catches unsafe entrypoints before they can escape the staged desktop root."""
        for entrypoint in ("/etc/passwd", "../outside.html", "folder/../../outside.html"):
            with self.subTest(entrypoint=entrypoint):
                manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
                manifest["sessions"][0]["entrypoint"] = entrypoint
                with staged_desktop_root({"sessions": manifest["sessions"][1:]}) as temporary:
                    temporary_path = Path(temporary)
                    with self.assertRaisesRegex(SessionResolutionError, "safe relative path"):
                        resolve_session(
                            write_manifest(temporary_path, manifest),
                            "aurora",
                            temporary_path / "desktop",
                        )

    def test_resolve_session_rejects_symlink_escape(self):
        """Catches a declared relative entrypoint that reaches outside via symlink."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        manifest["sessions"][0]["entrypoint"] = "escape/index.html"
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            desktop_root = temporary_path / "desktop"
            desktop_root.mkdir()
            outside = temporary_path / "outside"
            outside.mkdir()
            (outside / "index.html").write_text("outside", encoding="utf-8")
            try:
                (desktop_root / "escape").symlink_to(outside, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"symlinks unavailable in this environment: {exc}")

            with self.assertRaisesRegex(SessionResolutionError, "escapes desktop root"):
                resolve_session(
                    write_manifest(temporary_path, manifest), "aurora", desktop_root
                )

    def test_resolve_session_rejects_missing_entrypoint(self):
        """Catches publishing a selection record whose page is absent from payload."""
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        with staged_desktop_root(manifest) as temporary:
            temporary_path = Path(temporary)
            desktop_root = temporary_path / "desktop"
            (desktop_root / EXPECTED_SESSIONS["nova"][1]).unlink()

            with self.assertRaisesRegex(SessionResolutionError, "does not exist"):
                resolve_session(write_manifest(temporary_path, manifest), "nova", desktop_root)

