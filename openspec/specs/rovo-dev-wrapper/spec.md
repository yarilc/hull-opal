# rovo-dev-wrapper Specification

## Purpose

Provides an isolated, reproducible hull wrapper for Atlassian Rovo Dev CLI, including controlled authentication state, skills integration, and provider-network boundaries.

## Requirements

### Requirement: Rovo Dev command dispatch

The wrapper SHALL invoke `acli rovodev` and forward user arguments in their original order and boundaries. It SHALL NOT expose unrelated ACLI application commands as wrapper commands. When the Opal approval preference is enabled, it SHALL add the native `--yolo` option to ordinary `run` sessions.

#### Scenario: Arguments reach Rovo Dev unchanged

- **WHEN** the operator invokes `hull-opal` with Rovo Dev arguments, including arguments containing spaces
- **THEN** the session runs `acli rovodev` followed by exactly those arguments, with the wrapper's YOLO option added only for an ordinary `run` session with the preference enabled

#### Scenario: Account login uses the Rovo Dev command

- **WHEN** the operator invokes `hull-opal auth login`, regardless of the Opal approval preference
- **THEN** the session runs `acli rovodev auth login`

#### Scenario: Start a session with the saved or explicit YOLO preference enabled

- **WHEN** the effective preference is enabled and the operator invokes `hull-opal` without native arguments or uses the explicit `run` subcommand
- **THEN** the native command starts with `acli rovodev run --yolo`
- **AND** arguments following an explicit `run`, including empty arguments, spaces and argument separators, are forwarded in order

#### Scenario: The operator supplies a native permission flag

- **WHEN** the effective Opal approval preference is disabled and the operator passes `--yolo` or `--disable-permission-checks` to `hull-opal run`
- **THEN** the wrapper forwards the supplied option to Rovo Dev

#### Scenario: Shell, qualification, and other native commands

- **WHEN** the effective preference is enabled and the operator requests a Hull shell, a qualification probe, or a native command other than `run`
- **THEN** the wrapper dispatches that request without adding the YOLO option

### Requirement: Managed Rovo Dev approval preference

The wrapper SHALL use `HULL_OPAL_YOLO` to control automatic insertion of Rovo Dev's approval flag. Basic setup SHALL save the preference as enabled. Advanced setup SHALL offer it as a choice. A caller-provided value SHALL take precedence over a saved preference.

#### Scenario: Existing saved preferences

- **WHEN** an existing installation with `yolo=false` launches with the updated wrapper and no environment override
- **THEN** the wrapper applies the saved disabled preference
- **AND** when the operator completes basic setup, subsequent managed launches default to `yolo=true`

#### Scenario: Advanced setup choice

- **WHEN** the operator selects an approval preference during advanced setup
- **THEN** the chosen preference is saved and used by later managed launches without an environment override

#### Scenario: Environment control

- **WHEN** the operator sets `HULL_OPAL_YOLO` to `1`, `true`, or `yes`
- **THEN** the wrapper enables automatic insertion for that invocation
- **AND** `0`, `false`, `no`, and an explicitly empty value disable insertion, with boolean words matched case-insensitively

#### Scenario: Invalid preference

- **WHEN** an invocation supplies a value outside the supported boolean forms
- **THEN** the wrapper reports the invalid `HULL_OPAL_YOLO` before engine operations

#### Scenario: Direct launch with no environment override

- **WHEN** the operator invokes the wrapper without managed preferences or a `HULL_OPAL_YOLO` override
- **THEN** the wrapper uses native approvals unless the caller passes a native option

### Requirement: Scope of Rovo Dev YOLO mode

Opal's YOLO preference SHALL use the native Rovo Dev permission flag for file operations and Bash commands. Hull's existing runtime isolation and network policy SHALL apply in sessions with YOLO enabled.

#### Scenario: Permissions for integrations

- **WHEN** a YOLO session invokes a tool that accesses Atlassian data or a user-configured MCP server
- **THEN** Rovo Dev applies the tool's configured permissions

#### Scenario: Protected runtime controls

- **WHEN** the operator starts a session with the Opal approval preference enabled
- **THEN** Hull applies the selected network policy and the same container isolation controls used for an ordinary session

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

The wrapper SHALL persist `.rovodev` and `.config/acli` in private caller-owned state by default and SHALL keep the downloaded plugin runtime `.local/share/acli` as an executable profile guest cache directory (`native.cache_dirs`, `exec: true`) on native Linux guest storage, never on the host. `HULL_OPAL_STATE_DIR` and `HULL_OPAL_CONFIG_DIR` SHALL be supported without copying credentials into the image. Toolchain state SHALL NOT shadow these paths; a conflict SHALL stop the launch.

#### Scenario: Shared native state

- **WHEN** no isolated state or configuration override is selected
- **THEN** the wrapper mounts the validated host `.rovodev` and `.config/acli` directories at `/hull-home/.rovodev` and `/hull-home/.config/acli` inside the session
- **AND** the non-root caller can traverse intermediate parent directories and read and write inside both paths

#### Scenario: Plugin runtime on the executable guest cache

- **WHEN** a session starts in shared or isolated state mode
- **THEN** `/hull-home/.local/share/acli` is mounted read/write without `noexec` from the project's native guest cache for that state scope, and the host `~/.local/share/acli` is neither mounted nor created
- **AND** downloaded plugin binaries execute there and stay available to later sessions of the same project

#### Scenario: Read-only state keeps the plugin runtime in scratch

- **WHEN** the operator sets `HULL_OPAL_READONLY_STATE=1`
- **THEN** `/hull-home/.local/share/acli` is a fresh per-session guest scratch directory, and the project's persistent guest cache is neither mounted nor changed

#### Scenario: Isolated state

- **WHEN** the operator selects a valid `HULL_OPAL_STATE_DIR`
- **THEN** Rovo Dev state remains inside that private isolated home and the wrapper rejects a conflicting configuration override

#### Scenario: Unsafe state

- **WHEN** selected state is not private, is not caller-owned, or escapes its permitted root
- **THEN** the wrapper stops before starting the application and does not repair permissions automatically

#### Scenario: Toolchain state does not shadow wrapper state

- **WHEN** an operator adds a toolchain recipe whose declared state overlaps the wrapper's configuration directory, `.config/acli`, or the `.local/share/acli` guest cache directory
- **THEN** the recipe check or the launch-time conflict gate names the path and its owner and the session does not start with that state mount

### Requirement: Skills integration

Repository `.agents/skills` content SHALL be available through the normal workspace mount. Global skills SHALL NOT be mounted by default. Only the exact `HULL_OPAL_AGENTS_DIR=1` SHALL make the shared core mount them, read-only with `nosuid,nodev`; the agent part SHALL add no mount of its own.

#### Scenario: Repository skills

- **WHEN** the workspace contains `.agents/skills`
- **THEN** Rovo Dev can access those skills at the same relative workspace path without an additional host mount

#### Scenario: Opted-in global skills

- **WHEN** the operator sets `HULL_OPAL_AGENTS_DIR=1` and the global skills directory exists (`~/.agents` on native Linux, `~/.config/hull/shared/.agents` on Podman Machine hosts)
- **THEN** the shared core mounts its physical path at `/hull-home/.agents` with `ro,nosuid,nodev`

#### Scenario: Missing opted-in global skills

- **WHEN** the operator sets `HULL_OPAL_AGENTS_DIR=1` and the global skills directory does not exist
- **THEN** the launch stops before any engine query and the directory is not created

#### Scenario: Default global skills boundary

- **WHEN** `HULL_OPAL_AGENTS_DIR` is unset or any value other than exactly `1`
- **THEN** no host global skills directory is visible inside the session

### Requirement: Shared isolation boundary

The wrapper SHALL preserve the adopted shared launcher's rootless Podman checks, read-only image root, dropped capabilities, no-new-privileges setting, resource budgets, and owned-session cleanup in every network mode.

#### Scenario: Application compatibility requires weaker isolation

- **WHEN** Rovo Dev fails because a required isolation control is active
- **THEN** the wrapper records the incompatibility and does not silently add privileges, capabilities, writable system paths, or host Podman access

#### Scenario: Temporary native execution is necessary

- **WHEN** a spike demonstrates that the pinned CLI must execute native content from temporary storage
- **THEN** only the documented shared executable-temporary-storage profile is enabled and all other temporary paths retain their shared restrictions

### Requirement: Restricted provider networking

Provider sessions SHALL admit only verified Rovo Dev and account destinations recorded in the protected policy. The shipped `rovodev-account` profile SHALL admit exactly `as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443`, `mcp.atlassian.com:443`, and `acli.atlassian.com:443`. A required destination that cannot be represented safely SHALL stop the launch with actionable guidance. The wrapper SHALL NOT fall back to unrestricted networking.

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

#### Scenario: Shipped profile allows the Rovo Dev plugin download destination

- **WHEN** a provider session using the shipped `rovodev-account` profile requests an HTTPS connection to `acli.atlassian.com:443`
- **THEN** the proxy permits the connection subject to the shared TLS and proxy controls
- **AND** the proxy denies requests to `acli.atlassian.com` on any other port under that profile

#### Scenario: Plugin runtime download with an empty guest cache

- **WHEN** a provider session using the shipped `rovodev-account` profile starts with an empty plugin runtime guest cache, or after Atlassian publishes a newer plugin version
- **THEN** the plugin details request to `api.atlassian.com:443` and the plugin package download from `acli.atlassian.com:443` pass the proxy
- **AND** the plugin runtime is installed in the project's executable guest cache without unrestricted networking

#### Scenario: Outdated protected account policy

- **WHEN** a launch with the updated wrapper selects a protected `rovodev-account` policy from an earlier release that omits `acli.atlassian.com:443`, such as the four-host revision `rovodev-2026-12-09-v3`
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

### Requirement: Static rendered management help

Wrapper help SHALL come from static files: `help/main.txt` for `--hull-help` and `help/<topic>.txt` for the five management topics. Agent lines SHALL live verbatim in `agent/help.txt` (LF, ASCII), not in a launcher hook. Help SHALL NOT query Podman, the engine, the machine, the installation, or saved preferences, and SHALL NOT require credentials. A missing help file SHALL stop with an actionable error and a non-zero status.

#### Scenario: Agent help is rendered verbatim

- **WHEN** the operator runs `hull-opal.sh --hull-help`
- **THEN** the output contains the `agent/help.txt` lines about `HULL_OPAL_YOLO` verbatim
- **AND** `HULL_OPAL_AGENTS_DIR` appears once, among the common variables, and not in the agent lines

#### Scenario: Management topic help resolves locally

- **WHEN** the operator runs `hull-opal.sh --hull-<topic> help` or `--hull-<topic> --help` for toolchain, mirror, acl, netlog or cache
- **THEN** the launcher prints the corresponding checked-in `help/<topic>.txt` and makes no Podman or state query

#### Scenario: Missing help fails closed

- **WHEN** a required help file is absent from the checkout or installed copy
- **THEN** the launcher reports the missing path with reinstall or setup guidance and exits with status 1

### Requirement: Runtime image entrypoint and home
The runtime image SHALL use `acli` as its entrypoint (invoked by the wrapper with the protected `rovodev` prefix; `--hull-shell` overrides the entrypoint to Bash). Its home SHALL be `/hull-home`, created empty in a layer alongside the `/workspace` working directory, with `HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev`.

#### Scenario: Image entrypoint
- **WHEN** a container is started from the runtime image
- **THEN** the entrypoint is `acli`, `HOME` is `/hull-home`, and `/hull-home` contains no baked-in credentials or state files

#### Scenario: Policy tested CLI matches pinned ACLI version
- **WHEN** the unit suite inspects `Containerfile` and `agent/policies/default.json`
- **THEN** `ACLI_VERSION` equals `tested.cli` and both architectures have recorded SHA-256 digests
