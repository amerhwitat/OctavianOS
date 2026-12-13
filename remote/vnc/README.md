# VNC server integration — OctavianOS

**State: integration contract committed for review; no production VNC daemon or native desktop adapter is claimed.**

OctavianOS must expose VNC as a user-session service, not as an early boot service. The selected Aurora/Marine/FreeXP/FreeWin11 session must publish a compositor capture provider and an authenticated input-injection provider before the service becomes ready.

## Runtime contract

- RFB 3.8; Raw encoding required; negotiate only implemented encodings.
- Capture from the active compositor/session, never from an unrelated host display or arbitrary device memory.
- Inject keyboard/pointer input through the active session and seat policy.
- Handle display resize and pixel-format changes; clipboard remains opt-in.
- Start only after graphical-session readiness. Stop on logout/session teardown.
- Installer and recovery profiles remain disabled unless explicitly selected.

## Security policy

Loopback-only listener by default. Remote listening requires TLS-protected RFB or an SSH tunnel plus explicit user enablement and authentication. SecurityType None is forbidden on non-loopback interfaces. No automatic firewall/UPnP changes. Bound client count, dimensions, message sizes, and authentication attempts. Do not persist plaintext credentials or log clipboard/password data.

## Integration boundary

The adjacent manifest is a service declaration, not proof of a server executable or desktop adapter. The Octavian native ISO builder must package the server, provider, service manifest, and tests together before advertising VNC as available. A missing provider must fail closed and must not silently expose a blank or unrelated desktop.

## Acceptance

RFB protocol tests; negative security tests; Aurora/Marine/FreeXP/FreeWin11 session tests; resize/multi-display/input/clipboard permission tests; session lifecycle tests; and an actual VNC viewer connection to a booted ISO graphical session.

## Automatic boot integration boundary

The target boot policy is: ring-3 PID 1 → display/framebuffer probe → visible loading artwork/progress → network and authentication readiness → optional SSH → Xorg/display session → selected desktop → compositor/session health marker → optional VNC. The `remote/session/graphical-startup.json` file is the machine-readable gate for this order.

A visible `koronos:/#` prompt is a terminal fallback, **not** desktop readiness. The native target must not report success until the display provider, input path, desktop process, and shell health checks pass. The preferred display request is SVGA 800×600 only when firmware and the selected driver confirm support; otherwise use the actual firmware-reported framebuffer mode.

Important current limitation: this repository contains the startup contract and artwork references, not a production native Xorg, SSH daemon, RFB daemon, compositor, or native service supervisor. The native kernel still needs process creation/exec/wait, VFS reads, display/framebuffer, keyboard/pointer, network, and service-health APIs before it can execute these steps. The host Aurora scripts are not proof of native Koronos execution. SSH and VNC remain disabled by default; VNC starts only after a real desktop session is ready and the user explicitly enables it.
