#include "chimera/driver.h"
#include "chimera/device.h"
#include "chimera/framebuffer.h"
namespace {
static inline void outw_(uint16_t p,uint16_t v){__asm__ volatile("outw %0,%1"::"a"(v),"Nd"(p));}
static inline uint16_t inw_(uint16_t p){uint16_t v;__asm__ volatile("inw %1,%0":"=a"(v):"Nd"(p));return v;}
static uint16_t vr(uint16_t i){outw_(0x01CEu,i);return inw_(0x01CFu);}
static void vw(uint16_t i,uint16_t v){outw_(0x01CEu,i);outw_(0x01CFu,v);}
static int bochs_probe(const void *raw){
 const auto*d=static_cast<const chimera_device*>(raw);
 if(!d||d->vendor_id!=0x1234u||d->device_id!=0x1111u||d->class_code!=3u)return -1;
 const uint32_t bar=chimera_pci_config_read32(d->bdf,0x10u);
 if(bar==0xFFFFFFFFu||(bar&1u)||((bar>>1u)&3u)!=0u)return -2;
 const uint64_t fb=bar&0xFFFFFFF0u;if(fb<0x100000u||fb>=0x100000000ull)return -3;
 const uint32_t cmd=chimera_pci_config_read32(d->bdf,4u);
 if(cmd==0xFFFFFFFFu||chimera_pci_config_write32(d->bdf,4u,(cmd&0xFFFFu)|2u))return -4;
 if(vr(0u)<0xB0C0u)return -5;vw(0u,0xB0C5u);if(vr(0u)<0xB0C0u)return -6;
 vw(4u,0u);vw(1u,800u);vw(2u,600u);vw(3u,32u);vw(6u,800u);vw(4u,0x41u);
 if(vr(1u)!=800u||vr(2u)!=600u||vr(3u)!=32u||(vr(4u)&0x41u)!=0x41u)return -7;
 return chimera_framebuffer_set_external(fb,800u,600u,3200u,32u,16u,8u,8u,8u,0u,8u);
}
static inline void outl_(uint16_t p,uint32_t v){__asm__ volatile("outl %0,%1"::"a"(v),"Nd"(p));}
static inline uint32_t inl_(uint16_t p){uint32_t v;__asm__ volatile("inl %1,%0":"=a"(v):"Nd"(p));return v;}
static uint32_t sr(uint16_t b,uint32_t r){outl_(b,r);return inl_(b+1u);}
static void sw(uint16_t b,uint32_t r,uint32_t v){outl_(b,r);outl_(b+1u,v);}
static int vmware_probe(const void *raw){
 const auto*d=static_cast<const chimera_device*>(raw);
 if(!d||d->vendor_id!=0x15ADu||d->device_id!=0x0405u||d->class_code!=3u)return -1;
 const uint32_t io=chimera_pci_config_read32(d->bdf,0x10u);
 if(io==0xFFFFFFFFu||(io&1u)==0u)return -2;
 const uint16_t base=(uint16_t)(io&0xFFFCu);if(base<0x100u||base>0xFFFCu)return -3;
 const uint32_t cmd=chimera_pci_config_read32(d->bdf,4u);
 if(cmd==0xFFFFFFFFu||chimera_pci_config_write32(d->bdf,4u,(cmd&0xFFFFu)|5u))return -4;
 sw(base,0u,0x90000002u);if(sr(base,0u)!=0x90000002u)return -5;
 sw(base,23u,1u); /* SVGA_GUEST_OS_OTHER */
 sw(base,1u,0u);sw(base,2u,800u);sw(base,3u,600u);sw(base,7u,32u);sw(base,1u,1u);sw(base,20u,1u);
 if(sr(base,2u)!=800u||sr(base,3u)!=600u||sr(base,7u)!=32u)return -6;
 const uint32_t fb_start=sr(base,13u),fb_offset=sr(base,14u),fb_size=sr(base,16u);
 const uint64_t fb=static_cast<uint64_t>(fb_start)+fb_offset;
 if(fb<0x100000u||fb>=0x100000000ull||fb_size<3200u*600u||fb+3200u*600u>0x100000000ull)return -7;
 return chimera_framebuffer_set_external(fb,800u,600u,3200u,32u,16u,8u,8u,8u,0u,8u);
}
static chimera_driver_descriptor bochs{KORONOS_DRIVER_ABI,CHM_BUS_PCI,CHM_DRV_DISPLAY,0,0x1234u,0x1111u,0,"bochs-vbe-dispi","bochs-vbe","1",3u,0,0,0,"native",bochs_probe};
static chimera_driver_descriptor vmware{KORONOS_DRIVER_ABI,CHM_BUS_PCI,CHM_DRV_DISPLAY,0,0x15ADu,0x0405u,0,"vmware-svga-ii","vmware-svga","2",3u,0,0,0,"native",vmware_probe};
}
/* Firmware framebuffer fallback: bind only when the bootloader handed off a
 * validated RGB framebuffer. This is a console/display fallback, not a GPU
 * acceleration driver or a replacement for a native mode-setting adapter. */
static int probe_firmware_framebuffer(const void *raw){
 const auto*d=static_cast<const chimera_device*>(raw);
 if(!d||d->class_code!=3u)return -1;
 const chimera_framebuffer_info *fb=chimera_framebuffer_get_info();
 if(!fb||!fb->valid||fb->address==0u||fb->width==0u||fb->height==0u||
    fb->pitch<fb->width*4u||fb->bpp!=32u)return -2;
 return 0;
}
static chimera_driver_descriptor firmware_vga{KORONOS_DRIVER_ABI,CHM_BUS_PCI,CHM_DRV_DISPLAY,0,0xFFFFu,0xFFFFu,0,
 "firmware-framebuffer-vga","bootloader-framebuffer","1",3u,0,0,0,"fallback",probe_firmware_framebuffer};

extern "C" void chimera_register_display_drivers(void){chimera_driver_register(&bochs);chimera_driver_register(&vmware);chimera_driver_register(&firmware_vga);}
