#include "chimera/driver.h"
#include "chimera/device.h"
#include "chimera/display.h"

/*
 * Firmware-framebuffer fallback for PCI VGA-compatible display controllers.
 * This only binds after the Multiboot2 framebuffer has been validated and
 * mapped by the native display backend. It does not claim GPU acceleration.
 */
static int probe_firmware_framebuffer(const void *opaque) {
    const auto *device = static_cast<const chimera_device *>(opaque);
    if (!device || device->bus != CHM_BUS_PCI || device->class_code != 0x03u)
        return -1;
    if (device->subclass != 0x00u && device->subclass != 0x80u)
        return -1;

    const koronos_display_info *fb = koronos_display_get_info();
    if (!fb || !fb->ready || !fb->framebuffer_physical ||
        fb->width < 320u || fb->height < 200u ||
        fb->width > 8192u || fb->height > 8192u ||
        fb->bpp != 32u || fb->format != 1u ||
        fb->pitch < fb->width * 4u)
        return -1;
    return 0;
}

static const chimera_driver_descriptor vga{
    KORONOS_DRIVER_ABI, CHM_BUS_PCI, CHM_DRV_DISPLAY, 0,
    0xFFFF, 0xFFFF, 0, "firmware-framebuffer-vga", "multiboot2-rgb-framebuffer", "1",
    0x03, 0, 0, 0, "builtin", probe_firmware_framebuffer
};

extern "C" void chimera_register_display_drivers() {
    chimera_driver_register(&vga);
}
