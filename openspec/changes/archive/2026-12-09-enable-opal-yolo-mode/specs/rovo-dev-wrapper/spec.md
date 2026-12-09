# Rovo Dev Wrapper Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
