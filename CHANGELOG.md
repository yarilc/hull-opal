# Changelog

All notable changes to `hull-opal` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Pin ACLI `1.3.43-stable`, admitted at the 2026-12-20 update check
  (previously `1.3.42-stable`). The `rovodev-account` hosts and the policy
  revision are unchanged. The ACLI help now announces that Atlassian will
  deprecate ACLI in favor of the Teamwork Graph CLI.

## [1.1.0]

First public release of `hull-opal`, the rootless Podman wrapper for Atlassian
Rovo Dev CLI (`acli rovodev`).

### Added

- Guided setup on Linux and WSL, with dedicated Podman Machine entry points on
  Apple Silicon macOS and Windows. `--hull-version` reports the product version
  without starting Podman or the machine.
- Restricted provider networking with the Rovo Dev account profile, local
  qualification and an offline mode. The [Rovo Dev guide](docs/rovo-dev.md)
  describes account login, the saved approval preference and its session
  override, private ACLI state and the read-only global skills opt-in.
- Shared reference `hull-ref-15` with persistent schema 3 toolchain state,
  dependency mirrors, project egress ACLs (`--hull-acl`, `hull-fetch`) and
  `--hull-netlog`. Following a session emits its final complete records in
  order even when retention moves the log between reads.
- Optional OpenSpec through the [standalone OpenSpec kit](https://github.com/yarilc/openspec-toolchain).
  Register its recipe with `hull-opal --hull-toolchain add <recipe.json>`. To
  reuse configuration from an earlier checkout, copy its contents manually to
  `openspec/.config/openspec/` inside the [toolchain state root](docs/toolchains.md#toolchain-state).
  The root defaults to `~/.config/hull-toolchain-state/` on Linux and WSL and
  to `.config/hull/shared/.config/hull-toolchain-state/` in your desktop home on
  macOS and Windows.
- `.tar.gz` and `.zip` release archives include the user guides linked from
  the README and a `SHA256SUMS` manifest. The packager checks local links in
  each archive and pins links to repository-only documents to their source
  revisions.

### Changed

- Update the shared runtime base to Node.js 22.24.0, which includes security fixes.
  Rebuild the runtime image under maintenance to use the updated base.

## [1.0.0]

Unpublished preparation baseline for the first public release.

### Added

- Initial `hull-opal` packaging for the hardened, unprivileged Podman launcher
  for Atlassian Rovo Dev CLI (`acli rovodev`).
- Restricted egress with Landlock ABI-3 and additive seccomp confinement and
  local qualification (`--hull-qualify`). Provider mode is the default. Its
  `account` profile allows `as.atlassian.com:443`, `api.atlassian.com:443`,
  `api.statsig.com:443` and `mcp.atlassian.com:443`. Offline mode is available
  for sessions without external network access. Restricted modes never fall
  back to unrestricted networking automatically.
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
