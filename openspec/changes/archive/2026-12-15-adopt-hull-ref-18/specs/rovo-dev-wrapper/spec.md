# rovo-dev-wrapper Delta

## MODIFIED Requirements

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
