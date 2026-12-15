# VoiceConnect ICE/TURN integration — OctavianOS

This directory defines the OS-side configuration contract for the separately built
`amerhwitat/VoiceConnect-P2P` client. It does not pretend that the current OctavianOS
ISO already contains a working VoiceConnect media stack.

## Contract

- Use the shared VoiceConnect native core and pinned libjuice v1.7.6 integration for
  native builds; browser/Aurora clients use WebRTC `RTCPeerConnection`.
- Use authenticated HTTPS rendezvous for one-time signaling tickets and ephemeral
  TURN REST credentials; use WSS for SDP and trickled ICE signaling.
- Use coturn operated by the system owner. The configuration is intentionally empty.
- The client must not connect automatically; peer trust approval and user consent
  remain mandatory.
- TURN credentials are memory-only and expire. Never persist them in settings,
  logs, peer caches, model inputs or release artifacts.
- Do not harvest third-party application accounts, private peers, relay credentials
  or unauthenticated public proxy endpoints.

## Provisioning

Copy `voice/voiceconnect.json` into the OctavianOS managed application configuration
location and set the rendezvous WebSocket URL, HTTPS signaling-ticket endpoint and
HTTPS TURN-credential endpoint. Configure the OctavianOS credential broker to provide
a short-lived bearer token to VoiceConnect at runtime. Set the coturn relay URLs only
through the authenticated credential response or a protected administrator profile.

## Current integration status

- [x] OS configuration contract and fail-closed defaults.
- [x] Desktop launcher registration for an independently installed VoiceConnect app.
- [ ] Vendor/ship a VoiceConnect application bundle in the OctavianOS image.
- [ ] Wire the OS credential broker to the VoiceConnect runtime token-provider API.
- [ ] Add native shared-core build and package job to OctavianOS CI.
- [ ] Exercise WSS signaling, STUN, TURN-only relay and media on the OctavianOS image.
- [ ] Physical two-peer and NAT-diverse acceptance.

The hosted Koronos bridge and desktop prototype are not proof that the native OS
runtime or VoiceConnect media path is production-complete.
