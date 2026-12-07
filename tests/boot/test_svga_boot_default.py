from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_boot_menus_prefer_svga_800x600():
    for relative in ("boot/iso/grub.cfg", "boot/jasper/jasper.cfg"):
        config = (ROOT / relative).read_text(encoding="utf-8")
        gfxmode = next(line for line in config.splitlines() if line.startswith("set gfxmode="))
        assert gfxmode.startswith("set gfxmode=800x600,"), relative


def test_desktop_pages_allow_viewport_overflow():
    for relative in ("desktop/aurora-wayland-glass/index.html", "desktop/marine/index.html"):
        page = (ROOT / relative).read_text(encoding="utf-8")
        assert "body{overflow:auto}" in page, relative
        assert "overflow:auto" in page, relative
