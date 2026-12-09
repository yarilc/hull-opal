# Spec Delta

## MODIFIED Requirements

### Requirement: Reproducible native CLI installation

The runtime image SHALL install an official ACLI binary matching the container architecture from a versioned source with a recorded cryptographic checksum. Builds SHALL NOT use floating `latest` inputs or execute a remote installer script. After build-time steps, `/hull-home` SHALL be empty with mode `1777`. The image SHALL NOT install OpenSpec; operators obtain it from the toolchain library. Image checks SHALL verify that `openspec` is absent rather than pin a version.

#### Scenario: Supported Linux architecture

- **WHEN** the image is built for Linux AMD64 or ARM64
- **THEN** the build selects the corresponding official binary and verifies its recorded checksum before installation

#### Scenario: Changed or undeclared binary

- **WHEN** a downloaded binary does not match its recorded checksum or the architecture has no pinned input
- **THEN** the build fails without installing the binary

#### Scenario: Clean image home directory

- **WHEN** the runtime image finishes building after running build-time `acli` and package-installation commands as `root`
- **THEN** `/hull-home` in the resulting image exists with mode `1777` and contains no residual files or root-owned subdirectories such as `.config` or `.npm`

#### Scenario: No bundled OpenSpec CLI

- **WHEN** the image smoke check runs in the built image
- **THEN** `acli` is present and verified and `openspec` is not found on `PATH`

#### Scenario: OpenSpec packaging is rejected by the pin checks

- **WHEN** a recipe adds an OpenSpec npm package, an `OPENSPEC_VERSION` argument, or a floating `latest` input
- **THEN** the credential-free image pin checks report a violation

### Requirement: Private Rovo Dev state

The wrapper SHALL persist `.rovodev`, `.config/acli`, and `.local/share/acli` in private caller-owned state by default. In shared-state mode these paths below `/hull-home` SHALL be traversable and writable by the non-root caller, with `.local/share/acli` permitting native plugin execution. `HULL_OPAL_STATE_DIR` and `HULL_OPAL_CONFIG_DIR` SHALL be supported without copying credentials into the image. Toolchain state SHALL NOT shadow these paths; a conflict SHALL stop the launch.

#### Scenario: Shared native state

- **WHEN** no isolated state or configuration override is selected
- **THEN** the wrapper mounts the validated host `.rovodev`, `.config/acli`, and `.local/share/acli` directories at `/hull-home/.rovodev`, `/hull-home/.config/acli`, and `/hull-home/.local/share/acli` inside the session
- **AND** the non-root caller can traverse intermediate parent directories and read and write inside all three paths, and execute downloaded plugin binaries from `/hull-home/.local/share/acli`

#### Scenario: Isolated state

- **WHEN** the operator selects a valid `HULL_OPAL_STATE_DIR`
- **THEN** Rovo Dev state remains inside that private isolated home and the wrapper rejects a conflicting configuration override

#### Scenario: Unsafe state

- **WHEN** selected state is not private, is not caller-owned, or escapes its permitted root
- **THEN** the wrapper stops before starting the application and does not repair permissions automatically

#### Scenario: Toolchain state does not shadow wrapper state

- **WHEN** an operator adds a toolchain recipe whose declared state overlaps the wrapper's configuration directory or any of `.rovodev`, `.config/acli`, and `.local/share/acli`
- **THEN** the recipe check or the launch-time conflict gate names the path and its owner and the session does not start with that state mount

## ADDED Requirements

### Requirement: Static rendered management help

Wrapper help SHALL come from static files: `help/main.txt` for `--hull-help` and `help/<topic>.txt` for the four management topics. Agent lines SHALL live verbatim in `agent/help.txt` (LF, ASCII), not in a launcher hook. Help SHALL NOT query Podman, the engine, the machine, the installation, or saved preferences, and SHALL NOT require credentials. A missing help file SHALL stop with an actionable error and a non-zero status.

#### Scenario: Agent help is rendered verbatim

- **WHEN** the operator runs `hull-opal.sh --hull-help`
- **THEN** the output contains the two `agent/help.txt` lines about the exact `HULL_OPAL_AGENTS_DIR=1` opt-in and the default of not mounting `~/.agents`

#### Scenario: Management topic help resolves locally

- **WHEN** the operator runs `hull-opal.sh --hull-<topic> help` or `--hull-<topic> --help` for toolchain, mirror, acl or netlog
- **THEN** the launcher prints the corresponding checked-in `help/<topic>.txt` and makes no Podman or state query

#### Scenario: Missing help fails closed

- **WHEN** a required help file is absent from the checkout or installed copy
- **THEN** the launcher reports the missing path with reinstall or setup guidance and exits with status 1
