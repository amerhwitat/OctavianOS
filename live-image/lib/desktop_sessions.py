"""Fail-closed resolution of allowlisted live-image desktop sessions."""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
from typing import Any


class SessionResolutionError(ValueError):
    """Raised when a requested desktop cannot safely resolve in the payload."""


SESSION_ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]*")
SUPPORTED_RUNTIME = "linux-webkit-session"
SUPPORTED_ARCHITECTURE = ["x86_64"]
SUPPORTED_STATUSES = {"prototype", "experimental", "supported", "unavailable"}


def _read_manifest(manifest_path: Path) -> dict[str, Any]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SessionResolutionError(f"cannot read desktop session manifest: {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sessions"), list):
        raise SessionResolutionError("desktop session manifest has no sessions list")
    return manifest


def _session_for_id(manifest: dict[str, Any], session_id: str) -> dict[str, Any]:
    if not isinstance(session_id, str):
        raise SessionResolutionError("unknown desktop session")
    matches = [
        session
        for session in manifest["sessions"]
        if isinstance(session, dict) and session.get("id") == session_id
    ]
    if len(matches) != 1:
        raise SessionResolutionError(f"unknown desktop session: {session_id!r}")
    return matches[0]


def _safe_entrypoint(session: dict[str, Any]) -> tuple[str, ...]:
    entrypoint = session.get("entrypoint")
    if not isinstance(entrypoint, str) or not entrypoint:
        raise SessionResolutionError("desktop entrypoint must be a safe relative path")
    posix_path = PurePosixPath(entrypoint)
    windows_path = PureWindowsPath(entrypoint)
    if (
        "\\" in entrypoint
        or posix_path.is_absolute()
        or windows_path.is_absolute()
        or ".." in posix_path.parts
        or not posix_path.parts
    ):
        raise SessionResolutionError("desktop entrypoint must be a safe relative path")
    return posix_path.parts


def validate_manifest(manifest_path) -> dict[str, Any]:
    """Read and validate the live-session manifest before any path resolution."""
    manifest = _read_manifest(Path(manifest_path))
    if manifest.get("schema_version") != 1:
        raise SessionResolutionError("unsupported desktop session manifest version")
    if manifest.get("contract") != "octavianos.live.desktop-sessions":
        raise SessionResolutionError("unsupported desktop session manifest contract")

    session_ids = set()
    for session in manifest["sessions"]:
        if not isinstance(session, dict):
            raise SessionResolutionError("desktop session record is not an object")
        session_id = session.get("id")
        if not isinstance(session_id, str) or not SESSION_ID_PATTERN.fullmatch(session_id):
            raise SessionResolutionError("desktop session has an invalid id")
        if session_id in session_ids:
            raise SessionResolutionError(f"desktop session id is duplicated: {session_id!r}")
        session_ids.add(session_id)
        if not isinstance(session.get("name"), str) or not session["name"].strip():
            raise SessionResolutionError("desktop session has an invalid name")
        if session.get("runtime") != SUPPORTED_RUNTIME:
            raise SessionResolutionError("desktop session has an unsupported runtime")
        if session.get("architecture") != SUPPORTED_ARCHITECTURE:
            raise SessionResolutionError("desktop session has an unsupported architecture")
        if not isinstance(session.get("capability"), str) or not session["capability"].strip():
            raise SessionResolutionError("desktop session has an invalid capability")
        if session.get("status") not in SUPPORTED_STATUSES:
            raise SessionResolutionError("desktop session has an unsupported status")
        _safe_entrypoint(session)

    if manifest.get("default") not in session_ids:
        raise SessionResolutionError("desktop session default is not declared")
    return manifest


def resolve_session(manifest_path, session_id, desktop_root) -> Path:
    """Return a declared, existing page beneath *desktop_root* or fail closed.

    The manifest is always treated as untrusted input: resolution does not
    construct a path from the requested ID, and a resolved symlink target must
    remain below the staged desktop root.
    """
    manifest = validate_manifest(manifest_path)
    parts = _safe_entrypoint(_session_for_id(manifest, session_id))
    try:
        root = Path(desktop_root).resolve(strict=True)
    except OSError as exc:
        raise SessionResolutionError(f"desktop root does not exist: {exc}") from exc
    if not root.is_dir():
        raise SessionResolutionError("desktop root is not a directory")

    candidate = root.joinpath(*parts)
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise SessionResolutionError(f"desktop entrypoint does not exist: {exc}") from exc
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise SessionResolutionError("desktop entrypoint escapes desktop root") from exc
    if not resolved.is_file():
        raise SessionResolutionError("desktop entrypoint does not exist as a file")
    return resolved

