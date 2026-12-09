# rovo-dev-wrapper Specification

## Purpose

Provides an isolated, reproducible hull wrapper for Atlassian Rovo Dev CLI, including controlled authentication state, skills integration, and provider-network boundaries.

## Requirements

### Requirement: Rovo Dev command dispatch

The wrapper SHALL invoke `acli rovodev` and forward user arguments in their original order and boundaries. It SHALL NOT expose unrelated ACLI application commands as wrapper commands.

#### Scenario: Arguments reach Rovo Dev unchanged

- **WHEN** the operator invokes `hull-opal` with Rovo Dev arguments, including arguments containing spaces
- **THEN** the session runs `acli rovodev` followed by exactly those arguments

#### Scenario: Account login uses the Rovo Dev command

- **WHEN** the operator invokes `hull-opal auth login`
- **THEN** the session runs `acli rovodev auth login`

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

The wrapper SHALL persist `.rovodev`, `.config/acli`, and `.local/share/acli` in private caller-owned state by default. In shared-state mode, all three paths below `/hull-home` SHALL be traversable and writable by the non-root caller, with `.local/share/acli` permitting native plugin execution. It SHALL support `HULL_OPAL_STATE_DIR` and `HULL_OPAL_CONFIG_DIR`, without copying credentials into the image.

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

### Requirement: Skills integration

Repository `.agents/skills` content SHALL be available through the normal workspace mount. Global `~/.agents` content SHALL NOT be mounted by default and SHALL be read-only when explicitly enabled.

#### Scenario: Repository skills

- **WHEN** the workspace contains `.agents/skills`
- **THEN** Rovo Dev can access those skills at the same relative workspace path without an additional host mount

#### Scenario: Opted-in global skills

- **WHEN** the operator sets `HULL_OPAL_AGENTS_DIR=1` and the host global skills directory exists
- **THEN** the wrapper mounts that directory read-only at the corresponding path below the session home

#### Scenario: Default global skills boundary

- **WHEN** the global skills opt-in is absent
- **THEN** no host `~/.agents` directory is visible inside the session

### Requirement: Shared isolation boundary

The wrapper SHALL preserve the adopted shared launcher's rootless Podman checks, read-only image root, dropped capabilities, no-new-privileges setting, resource budgets, and owned-session cleanup in every network mode.

#### Scenario: Application compatibility requires weaker isolation

- **WHEN** Rovo Dev fails because a required isolation control is active
- **THEN** the wrapper records the incompatibility and does not silently add privileges, capabilities, writable system paths, or host Podman access

#### Scenario: Temporary native execution is necessary

- **WHEN** a spike demonstrates that the pinned CLI must execute native content from temporary storage
- **THEN** only the documented shared executable-temporary-storage profile is enabled and all other temporary paths retain their shared restrictions

### Requirement: Restricted provider networking

Provider sessions SHALL admit only verified Rovo Dev and account destinations recorded in the protected policy. The shipped `rovodev-account` profile SHALL admit exactly `as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443`, and `mcp.atlassian.com:443`. A required destination that cannot be represented safely SHALL stop the launch with actionable guidance. The wrapper SHALL NOT fall back to unrestricted networking.

#### Scenario: Verified provider destination

- **WHEN** the selected policy contains an exact hostname and port observed or documented for the selected Rovo Dev account flow
- **THEN** provider networking permits that destination subject to the shared TLS and proxy controls

#### Scenario: Shipped profile allows the three HTTPS destinations

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `as.atlassian.com:443`, `api.atlassian.com:443`, or `api.statsig.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to host and port pairs outside the shipped profile

#### Scenario: Shipped profile allows the Atlassian MCP HTTPS destination

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `mcp.atlassian.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to `mcp.atlassian.com` on any other port under that profile

#### Scenario: Outdated protected account policy

- **WHEN** a launch with the updated wrapper selects a protected `rovodev-account` policy that contains the previous three HTTPS destinations and omits `mcp.atlassian.com:443`
- **THEN** the wrapper reports a policy validation error before starting the application

#### Scenario: Unrepresentable dynamic destination

- **WHEN** the CLI requires a customer-specific or wildcard destination absent from the protected exact-host policy
- **THEN** the provider launch stops before application execution and reports that the destination requires an explicit supported policy decision

### Requirement: Diagnostic spike confidentiality

The portable spike tool SHALL use a disposable home and avoid authentication by default. Authenticated probes SHALL require a separate explicit option, and reports SHALL exclude credential values, authorization headers, and response bodies.

#### Scenario: Default diagnostic run

- **WHEN** the operator runs the spike tool without authenticated options
- **THEN** it collects version, help, filesystem, process, socket, and network metadata without starting account login

#### Scenario: Authenticated diagnostic run

- **WHEN** the operator explicitly selects authenticated probes
- **THEN** the tool identifies the boundary before login and keeps credentials and sensitive payloads out of its report
