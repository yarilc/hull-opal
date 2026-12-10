# Changelog

All notable changes to `hull-opal` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0]

### Added

- Initial `1.0.0` release of `hull-opal`, the hardened, unprivileged Podman
  launcher for Atlassian Rovo Dev CLI (`acli rovodev`).
- Offline-by-default restricted egress with Landlock ABI-3 and additive seccomp
  confinement, local qualification (`--hull-qualify`), and an exact provider
  policy admitting only `as.atlassian.com:443`, `api.atlassian.com:443`,
  `api.statsig.com:443` and `mcp.atlassian.com:443`, with no unrestricted
  fallback.
- Guided setup (`--hull-setup`, `--hull-advanced-setup`) across Linux/WSL,
  Apple Silicon macOS (dedicated `hull` Podman Machine) and Windows
  (`--hull-install` / `--hull-uninstall`).
- Shared host toolchain library (`--hull-toolchain`), dependency mirrors
  (`--hull-mirror`), per-project read-only egress ACLs (`--hull-acl`), a session
  traffic log (`--hull-netlog`) and a private session container engine.
- A read-only rootless container with caller-owned private state for `.rovodev`,
  `.config/acli` and `.local/share/acli`, plus a read-only opt-in mount of the
  host's global `~/.agents` directory.
- Product version file (`VERSION`) and `--hull-version` across Linux/WSL,
  macOS and Windows without starting Podman, WSL or the Podman Machine.
- Shared GitHub Actions CI and tag-triggered release automation from
  `hull-core`, with deterministic `.tar.gz`/`.zip` archives, `SHA256SUMS` and
  build provenance attestations.

### Changed

- Pinned the architecture-specific ACLI artifact and its checksums in the
  `Containerfile`, and aligned the shared `network/`, `setup/`, `launcher/` and
  test components with `hull-core` tag `hull-ref-14`.
