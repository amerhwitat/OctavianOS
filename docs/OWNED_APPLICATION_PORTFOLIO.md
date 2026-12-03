# Owned application repository portfolio

The OS portfolio manifest enumerates the public owner repositories that are
eligible for source review and reproducible build discovery. The manifest is
not proof that every project compiles or is included in every ISO.

Current candidates include BizX/BizXtreme, CPU4096/CPU4096Simulator,
PDFreaderPY, NLP/Thamudic, general utilities, and cryptographic utilities.
The build system records each repository's source revision, license,
toolchain availability, build result, and artifact provenance.

Security handling:
- `bruteforce`, `keygen`, and `eth-key-check` require separate source and
  safety review. They are not silently executed or enabled as privileged
  system services.
- Private repositories are not included in public build manifests unless
  explicitly authorized and made available to the build runner.
- Third-party and foreign binaries are not copied into the native OS without
  license, hash, provenance, architecture, and compatibility checks.

Linux implementations are build/dependency references only. Linux ELF
binaries and kernel modules are not automatically native Koronos binaries.
