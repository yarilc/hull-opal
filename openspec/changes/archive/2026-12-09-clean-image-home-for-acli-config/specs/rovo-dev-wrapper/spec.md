# Spec Delta

## MODIFIED Requirements

### Requirement: Reproducible native CLI installation

The runtime image SHALL install an official ACLI binary matching the container architecture from a versioned source with a recorded cryptographic checksum. Builds SHALL NOT use floating `latest` inputs or execute a remote installer script. After build-time CLI verification and package installation steps complete, the image build SHALL leave `/hull-home` empty with mode `1777` so no root-owned configuration directories, caches, or logs remain in the image layer.

#### Scenario: Supported Linux architecture

- **WHEN** the image is built for Linux AMD64 or ARM64
- **THEN** the build selects the corresponding official binary and verifies its recorded checksum before installation

#### Scenario: Changed or undeclared binary

- **WHEN** a downloaded binary does not match its recorded checksum or the architecture has no pinned input
- **THEN** the build fails without installing the binary

#### Scenario: Clean image home directory

- **WHEN** the runtime image finishes building after running build-time `acli` and package-installation commands as `root`
- **THEN** `/hull-home` in the resulting image exists with mode `1777` and contains no residual files or root-owned subdirectories such as `.config` or `.npm`

### Requirement: Private Rovo Dev state

The wrapper SHALL persist `.rovodev` configuration and logs and `.config/acli` authentication configuration in private caller-owned state by default. In shared-state mode, both `/hull-home/.rovodev` and `/hull-home/.config/acli` SHALL be traversable and writable by the non-root session caller. It SHALL support isolated state through `HULL_OPAL_STATE_DIR` and a shared configuration override through `HULL_OPAL_CONFIG_DIR`, without copying credentials into the image.

#### Scenario: Shared native state

- **WHEN** no isolated state or configuration override is selected
- **THEN** the wrapper mounts the validated host `.rovodev` directory at the Rovo Dev configuration path and the validated host `.config/acli` directory at `/hull-home/.config/acli` inside the session
- **AND** the non-root caller can traverse `/hull-home/.config` and read and write inside both `/hull-home/.rovodev` and `/hull-home/.config/acli`

#### Scenario: Isolated state

- **WHEN** the operator selects a valid `HULL_OPAL_STATE_DIR`
- **THEN** Rovo Dev state remains inside that private isolated home and the wrapper rejects a conflicting configuration override

#### Scenario: Unsafe state

- **WHEN** selected state is not private, is not caller-owned, or escapes its permitted root
- **THEN** the wrapper stops before starting the application and does not repair permissions automatically
