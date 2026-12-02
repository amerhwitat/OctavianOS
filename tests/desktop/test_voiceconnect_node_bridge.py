from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_vendored_voiceconnect_links_to_trusted_nodes_and_labels_media_limit():
    source = (ROOT / "vendor/chimera-ii-os/source/desktop/aurora-shell/assets/apps-voiceconnect.js").read_text(encoding="utf-8")
    assert 'A.openApp("nodes", { title: "Trusted Node Fabric" })' in source
    assert "Voice media signalling is" in source
    assert "not configured" in source
