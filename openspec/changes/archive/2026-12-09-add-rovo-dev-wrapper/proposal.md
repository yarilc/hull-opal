# Proposal

## Why

The hull wrapper family does not currently support Atlassian Rovo Dev CLI. A dedicated `hull-opal` wrapper will let operators run `acli rovodev` with the same container isolation, persistent-state controls, guided setup, and restricted-network model as the existing agent wrappers.

## What Changes

- Create the `hull-opal` Linux, macOS, and Windows entries around `acli rovodev`, reusing the shared `hull-core` launcher, setup, network, and test components.
- Add a pinned runtime image that installs the official native ACLI binaries for Linux AMD64 and ARM64 with recorded checksums and a documented update procedure.
- Add Rovo Dev account authentication through `acli rovodev auth login` and persist its private `.rovodev` configuration and log directory without embedding credentials in the image.
- Support repository skills through the existing workspace mount and evaluate an explicit read-only opt-in for global `~/.agents` skills.
- Add a provider policy based on observed Rovo Dev endpoints. Resolve any customer-specific or otherwise dynamic destinations without silently broadening access or falling back to unrestricted networking.
- Add a portable, credential-free spike script to establish ACLI versions, state writes, process behavior, network destinations, temporary-storage requirements, and available approval or telemetry controls before finalizing the runtime contract.
- Add wrapper-specific documentation, synthetic tests, real-engine tests, and validation records. Authenticated account checks remain separately authorized operator verification.

Teamwork Graph CLI, unrelated ACLI application commands, and changes to other agent wrappers are out of scope. A shared-code deficiency discovered by the spike will require a separate `hull-core` change rather than a local fork.

## Capabilities

### New Capabilities

- `rovo-dev-wrapper`: Run Rovo Dev CLI in an isolated container with controlled arguments, authentication state, skills integration, runtime hardening, and explicit network policy.

### Modified Capabilities

None.

## Impact

- Introduces the wrapper entries, `Containerfile`, `.containerignore`, `agent/` profile and policy files, rendered documentation and wrapper help, wrapper tests, and the portable spike tool.
- Adopts byte-identical shared files from a recorded `hull-core` reference tag; the initial candidate is `hull-ref-12`, currently used by all five sibling wrappers.
- Depends on Atlassian-distributed native ACLI binaries and the Atlassian account and Rovo Dev services used by the CLI.
- May identify a follow-up `hull-core` requirement if Rovo Dev needs behavior not represented by the existing profile schema or hooks, particularly for dynamic customer-site network destinations.
