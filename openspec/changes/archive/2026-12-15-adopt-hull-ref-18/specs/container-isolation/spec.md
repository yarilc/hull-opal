# container-isolation Delta

## MODIFIED Requirements

### Requirement: Ephemeral constrained temporary storage
Sessions SHALL provide `tmpfs` mounts with `rw,nosuid,nodev,noexec` at `/tmp` (128 MiB, mode `1777`), `/var/tmp` (64 MiB, mode `1777`), and `/run` (32 MiB), leaving `hull-egress-guard` unchanged. Shared and read-only modes SHALL back ephemeral `/hull-home` on empty guest scratch (`noexec`). Every session SHALL mount executable `/hull-scratch` and `noexec` `/hull-cache`. `native.exec_tmp` drops `noexec` only from `/tmp` and ephemeral `/hull-home`.

#### Scenario: Temporary file lifecycle
- **WHEN** a session writes temporary files in `/tmp`, `/var/tmp`, `/hull-scratch`, and ephemeral `/hull-home`, and a new container starts after its removal
- **THEN** all four paths accept caller writes and the previous files are absent
- **AND** `/tmp` (128 MiB), `/var/tmp` (64 MiB), and `/run` (32 MiB) remain `tmpfs` with `nosuid,nodev,noexec` (unless `exec_tmp` drops `noexec` on `/tmp`)

#### Scenario: Temporary mounts are explicit
- **WHEN** a shell session is created in shared or isolated state mode
- **THEN** `/tmp`, `/run`, `/var/tmp`, `/dev/shm`, `/hull-scratch`, and `/hull-cache` are explicitly provisioned, and `/dev` with its `devpts` is left to the engine
- **AND** no writable `/var/log` tmpfs or writable `/dev/shm` is introduced by automatic read-only provisioning

#### Scenario: Execution restrictions apply to both temporary directories
- **WHEN** a session without `native.exec_tmp` attempts to execute a copied executable directly from `/tmp`, `/var/tmp`, ephemeral `/hull-home`, or `/hull-cache`
- **THEN** the mount policy prevents direct execution from those directories
- **AND** ordinary temporary file writes remain possible

#### Scenario: Dedicated executable scratch and noexec cache
- **WHEN** a session writes and runs a compiled binary under `/hull-scratch` and attempts to execute a binary under `/hull-cache`
- **THEN** execution succeeds in `/hull-scratch` (on an executable native guest filesystem) and is denied in `/hull-cache`
- **AND** `hull-egress-guard` continues granting Landlock `MAKE_SOCK` exclusively to `/tmp`, `/run`, and `/var/tmp` `tmpfs`

#### Scenario: Profile declares executable temporary storage
- **WHEN** a profile sets `native.exec_tmp` to true
- **THEN** `/tmp` and the guest-backed ephemeral `/hull-home` allow execution while `/var/tmp`, `/run`, and `/hull-cache` keep `noexec`

### Requirement: Launch inputs on SELinux hosts
Restricted launches SHALL mount staged release files with `:Z`, and host CA trust SHALL stage a `0400` copy from a labeled directory. On SELinux engines, launches SHALL apply `:Z` to agent-exclusive scratch binds (`/hull-home`, `/hull-scratch`, `scratch_dirs`), label newly created session, project cache, and trusted mirror cache directories with `container_file_t:s0`, and fail closed without relabeling when any mounted existing wrapper-owned directory lacks a container label.

#### Scenario: Guard from a release that containers cannot map
- **WHEN** SELinux is enforcing and the release lives where confined containers cannot map or read its files
- **THEN** the session runs a staged copy of the guard whose digest matches the verified guard, with staged copies of the resolver configuration and, in mirror and provider modes, of the relay modules
- **AND** the release files keep their labels and the copies are removed with the session

#### Scenario: Existing directory without a container label
- **WHEN** SELinux is enabled and an existing state directory, toolchain library, toolchain state directory, project cache directory, or trusted mirror cache directory (`~/.cache/hull/mirror`) that the launch mounts has neither the shared container label nor a fixed filesystem context
- **THEN** the launch stops before creating the container, names the directory and directs the operator to rerun setup or to label that directory
- **AND** the launch does not relabel the directory

#### Scenario: Directory created by the launch
- **WHEN** SELinux is enabled and the launch creates a new state directory, toolchain library, project cache directory, or trusted mirror cache directory
- **THEN** it gives that new empty directory the shared container label (`container_file_t:s0`) before mounting it

#### Scenario: Per-session scratch directories receive private container isolation on SELinux
- **WHEN** SELinux is enforcing and a session starts with guest scratch `/hull-home` and `/hull-scratch`
- **THEN** those agent-exclusive scratch bind mounts receive private per-container SELinux MCS labels (`:Z`) while the shared proxy/agent egress session directory and trusted mirror cache keep the shared `container_file_t:s0` label

#### Scenario: Session directory on an SELinux engine
- **WHEN** SELinux is enforcing and a launch creates its private session directory, in the egress runtime directory or the scratch directory
- **THEN** the new empty directory gets the shared container label before any session file is created in it
- **AND** the egress proxy can read its configuration and write its transport and logs, and the agent and the session container engine can read the session files mounted into them
- **AND** a failure to label it stops the launch before any container is created

#### Scenario: Host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and a launch runs with host CA trust enabled for a custom bundle file in the operator's home directory
- **THEN** the launch writes a private `0400` copy of the bundle into the labeled session directory and mounts that copy read-only into the agent container (and into the session container engine when active)
- **AND** confined containers read the staged bundle without relabeling the operator's original file, and the staged copy is removed at shutdown

#### Scenario: Image build with host CA bundle on an SELinux engine
- **WHEN** SELinux is enforcing and `--hull-build`, an on-demand build, or setup's guard-toolchain build runs with host CA trust enabled
- **THEN** the build creates a private temporary stage directory, gives the empty directory the shared container label before writing the `0400` bundle copy, passes the staged copy as `id=build-ca`, and removes the stage directory afterwards
- **AND** a failure to label the stage directory stops the build before invoking `podman build` and removes the stage directory

#### Scenario: Engine without SELinux
- **WHEN** the verified engine reports SELinux disabled
- **THEN** no label check or labeling takes place, and launches still mount staged release copies and staged host CA copies

#### Scenario: Operator workspace
- **WHEN** the operator's workspace has a label that confined containers cannot use
- **THEN** the launch neither labels nor checks it, and the engine reports any denial

### Requirement: Ephemeral home disables image copy-up
When a session mounts an ephemeral `/hull-home` in shared-state or read-only-state mode, the mount SHALL bind a freshly created empty per-session guest scratch directory so the ephemeral home starts completely empty, inherits no image-layer files, caches, or root-owned directories, and never triggers image copy-up below nested state mounts.

#### Scenario: Ephemeral home does not copy image-layer files
- **WHEN** a session starts in shared-state or read-only-state mode with a guest-scratch ephemeral `/hull-home` and a nested mount below `$AGENT_HOME` (such as `$AGENT_HOME/.config/<dir>`)
- **THEN** `/hull-home` starts completely empty with no image-layer files or root-owned caches
- **AND** intermediate mount-point directories created inside that scratch directory are owned by the mapped caller and removed when the session ends
