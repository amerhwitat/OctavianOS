# VoiceConnect desktop integration

Launches the real Electron/WebRTC client from amerhwitat/test at pinned commit `c323bdfc8081fd608ea09d8d92707699310c9545`.
The first launch fetches only the VoiceConnect application directory and installs its
lockfile dependencies. Requires Git, npm, Node.js 24+, and network access on first run.
No fake contacts or simulated calls are shown in the Aurora panel.

Install to a staged root filesystem with:
`DESTDIR=/path/to/rootfs bash tools/voiceconnect/install-desktop-integration.sh`.

This optional source bootstrap is not an offline installer or a signed release.
