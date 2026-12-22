# OctavianOS boot and recovery UI reference implementation

The vendored Koronos GRUB 2 menu now uses the Aurora theme layout and presents Live desktop, Installer, Recovery terminal and Diagnostics as the first four visible targets. The theme is SVGA-first at 1024x768 with an 800x600 fallback and an 8-second timeout. Octavian's existing octopus background asset remains the theme artwork.

The Jasper recovery menu uses a matching recovery theme. The vendored recovery console adds process, memory, kernel, filesystem and device views plus ps/top/free/uname/df/nodes/echo/cat/kill/iconsize/rtl command support. Flashing is blocked without a verified signed updater. The desktop command does not claim a native compositor handoff.

Static checks were added to the native ISO candidate workflow. They are not a substitute for BIOS/UEFI boot screenshots and interactive recovery-shell tests. The native Koronos compositor and production recovery service remain incomplete.
