# Shared Linux command catalogue and Arabic aliases

The source of truth is the ChimeraIIOS catalogue and reviewed alias registry:
- `commands/chimera-command-list.json`: all namespaces, including the complete Linux/Bash list.
- `i18n/arabic-command-aliases.json`: reviewed UTF-8 Arabic aliases (opt-in).

These are **reference/catalogue data**, not a promise that every command is installed or implemented by this OS. Run the host audit to generate a per-machine availability report:

```sh
python3 tools/command-catalog/audit-host-commands.py --output build/command-provider-report.json
```

Generate optional Bash/Zsh aliases (never enabled automatically):

```sh
python3 tools/command-catalog/generate-arabic-aliases.py --output build/chimera-arabic-aliases.sh
source build/chimera-arabic-aliases.sh
```

A command marked available means only that an executable with that name is on PATH. It does not certify GNU/BSD option compatibility, security, license provenance, or native Koronos implementation. Missing providers remain explicit. Do not create no-op shims. Platform-specific namespaces (macOS, Windows CMD, PowerShell, VBScript, SQL) must not be executed as Linux commands.

The upstream provider/package map remains maintained in ChimeraIIOS. Install only reviewed packages through each distribution's package manager and record package version, license, binary hash, smoke test and target architecture before promoting a provider to a release image.
