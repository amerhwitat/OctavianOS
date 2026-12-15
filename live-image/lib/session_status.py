"""Atomic readiness status for the Linux-hosted Aurora X11/WebKit session.

This deliberately reports a hosted session and never claims native Koronos startup.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile


SCHEMA = "OCTAVIAN-HOSTED-DESKTOP-STATUS-1"


def write_session_status(path, profile, desktop_uri, *, state, reason=None):
    if profile not in {"jasper", "gates", "aurora", "marine", "freexp", "freewin11"}:
        raise ValueError(f"unsupported desktop profile: {profile}")
    if state not in {"starting", "ready", "failed"}:
        raise ValueError(f"unsupported session state: {state}")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    document = {
        "schema": SCHEMA,
        "provider": "linux-hosted-x11-webkitgtk",
        "session_kind": "hosted-desktop",
        "profile": profile,
        "desktop_uri": str(desktop_uri),
        "state": state,
        "ready": state == "ready",
        "native_koronos_session_claimed": False,
        "updated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    if reason:
        document["reason"] = str(reason)[:160]
    fd, temporary = tempfile.mkstemp(prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(document, stream, ensure_ascii=False, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
    return document
