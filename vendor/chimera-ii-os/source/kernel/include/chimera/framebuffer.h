#pragma once
#include <stdint.h>
#include "chimera/multiboot_modules.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef chimera_mb2_framebuffer chimera_framebuffer_info;
const chimera_framebuffer_info *chimera_framebuffer_get_info(void);
int chimera_framebuffer_init(void);
int chimera_framebuffer_set_external(uint64_t address, uint32_t width, uint32_t height,
                                     uint32_t pitch, uint32_t bpp,
                                     uint8_t red_position, uint8_t red_mask_size,
                                     uint8_t green_position, uint8_t green_mask_size,
                                     uint8_t blue_position, uint8_t blue_mask_size);
int chimera_framebuffer_present_boot_ui(const char *title, const char *status);
void chimera_framebuffer_console_write(const char *text);
#ifdef __cplusplus
}
#endif
