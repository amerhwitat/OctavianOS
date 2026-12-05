/* Aurora VoiceConnect integration. Launches the real Electron/WebRTC client. */
(function () {
  "use strict";
  const A = window.Aurora;
  const { el, row } = A;
  function render(body) {
    const wrap = el("section", "vc");
    const launch = el("a", "btn primary", "Open VoiceConnect P2P");
    launch.href = "voiceconnect-p2p://open";
    launch.setAttribute("aria-label", "Launch the VoiceConnect P2P desktop application");
    wrap.append(
      el("h2", "", "VoiceConnect P2P"),
      el("p", "sub", "Real Electron/WebRTC client for voice, camera, chat and peer discovery"),
      el("p", "status", "This desktop panel does not simulate contacts, calls, or media."),
      launch,
      row("Network default", "IPv4 signaling; IPv6 is opt-in"),
      row("Media", "WebRTC; camera/microphone permission required"),
      row("NAT traversal", "STUN/TURN; production TURN service must be configured"),
      el("p", "sub", "If the client is not installed, use the VoiceConnect P2P entry in Applications to install it on first launch.")
    );
    body.replaceChildren(wrap);
  }
  A.registerApp({ id: "voiceconnect", name: "VoiceConnect P2P", glyph: "🎙", render(body) { render(body); } });
  A.registerPanel({ id: "voiceconnect", name: "VoiceConnect P2P", glyph: "🎙", category: "communication" });
})();
