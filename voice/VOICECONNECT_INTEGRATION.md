# VoiceConnect P2P integration for OctavianOS

This integration brings the upstream VoiceConnect P2P application into the OctavianOS application surface while preserving a shared C++ core and platform-native lifecycle adapters.

## Included upstream surfaces

- Shared C++ engine and discovery/cache models from [VoiceConnect-P2P](https://github.com/amerhwitat/VoiceConnect-P2P).
- Contacts, LAN discovery, authenticated HTTPS room/peer directory UI, pending-approval state, text messaging and basic call controls where the platform frontend supports them.
- Original VoiceConnect orbital app mark, feature icon sprite and emoji avatar presets from the upstream assets.
- Platform packaging and launch integration; no third-party communication-app code or logos are copied.

## Platform integration

Aurora shell frontend: `desktop/aurora-shell/assets/apps-voiceconnect.js`; transport: `desktop/aurora-shell/assets/voiceconnect-transport.js`; shared configuration is mirrored through the existing Chimera source import. Native package integration must be verified independently of the hosted desktop shell.

## Capability boundaries

The current upstream implementation is not a production-complete replacement for Signal, Matrix/Element, Jami or Mumble. Group messaging/rooms, full end-to-end encrypted messaging, verified device identity, completed ICE connectivity checks and nomination, TURN allocation/relay traffic, video/screen sharing, attachments, push/background calling and moderation still require implementation and tests.

Discovery is not authentication: Internet peers stay pending until identity verification and explicit user approval. No auto-connect, auto-answer, silent recording or embedded shared TURN credentials are permitted.

## Native ICE adapter

The OS-shared C++17 core now vendors the VoiceConnect libjuice v1.7.6 adapter (`ice_transport.h/.cpp`), pins upstream through CMake FetchContent, and tests both agent lifecycle and the fail-closed relay-only guard. The adapter supports STUN, authenticated UDP TURN, SDP and trickled candidates. Its `relay_only` option rejects non-relay candidates and blocks data sends until the selected pair is relay/relay. MPL-2.0 notices and license text are included under `voice/native-core/`.

This is a reusable native transport component, not yet a production OS call runtime: the OS frontends do not yet route their microphone/audio engine through the ICE agent, authenticated native signaling, or an audited DTLS-SRTP media stack. Do not infer that native calls are relay-only or end-to-end encrypted until those integrations and two-device relay tests pass.

## Acceptance gates

1. Build the OS package and verify app metadata, icon, launch URI and dependency closure.
2. Verify the native app starts and can discover LAN peers without a network service being preconfigured.
3. Verify authenticated room/peer directory fetch, token non-persistence, bounded JSON and pending approval.
4. Verify message and call state against real peer endpoints; do not treat signaling success as a connected call.
5. Verify ICE direct, TURN-only relay, IPv4 and IPv6 policy on two physical devices.
6. Verify audio focus, device changes, app suspend/resume, notification and shutdown lifecycle.
7. Complete security, privacy, accessibility, localization and rollback checks before production acceptance.

Status: Integration scaffolded; desktop shell assets exist, but native Koronos runtime and production communications acceptance are not claimed.
