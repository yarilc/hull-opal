# shared-launcher Delta

## MODIFIED Requirements

### Requirement: One shared launcher core
Every wrapper SHALL run through the shared Bash core `launcher/core.sh`, copied byte for byte from the reference tag and containing no agent identifiers. It SHALL require only Podman, GNU coreutils, and (for restricted modes, setup, qualification, and toolchains) Python 3. Project cache keying (including linked Git worktrees without `git`), guest scratch setup, mount depth sorting, and crash reconciliation SHALL stay pure Bash/coreutils.

#### Scenario: Core edited in a wrapper
- **WHEN** a wrapper's `launcher/core.sh` differs from the reference tag
- **THEN** the reference-copy test fails naming the file

#### Scenario: Unrestricted session without host Python
- **WHEN** an unrestricted session with the toolchain library disabled starts on a host without Python
- **THEN** the core launches it, and only the optional diagnostics filter is skipped

#### Scenario: Unrestricted session computes project cache and scratch without host Python
- **WHEN** an unrestricted session with `<P>_TOOLCHAINS=0` launches in a linked Git worktree on a host without Python 3
- **THEN** `launcher/core.sh` resolves the verified main repository path, computes the SHA-256 project cache key, reconciles orphaned scratch directories, and mounts `/hull-cache` and `/hull-scratch` using only Bash and GNU coreutils

### Requirement: Agent launcher part consistent with the profile
Each wrapper SHALL provide `agent/launcher.sh` with plain assignments of the profile values the core needs (including `AGENT_CACHE_DIRS` and `AGENT_SCRATCH_DIRS` matching `native.cache_dirs` and `native.scratch_dirs`), the agent's fixed session settings by scope (always, restricted, provider), unset and reserved variable names, and its hooks. The profile values SHALL equal `agent/profile.json` and `agent/policies/default.json`, checked by a credential-free test.

#### Scenario: Profile and launcher part disagree
- **WHEN** `agent/launcher.sh` and `agent/profile.json` declare different values for the same property
- **THEN** the alignment test fails naming the property

#### Scenario: Credentials follow the default policy
- **WHEN** the default policy declares a policy profile whose authentication method has a credential variable
- **THEN** `AGENT_CREDENTIALS` lists that profile with that variable, and the alignment test fails if it does not

#### Scenario: Profile guest cache and scratch directories match launcher part
- **WHEN** `agent/profile.json` declares `native.cache_dirs` or `native.scratch_dirs` entries and `agent/launcher.sh` omits or mismatches `AGENT_CACHE_DIRS` or `AGENT_SCRATCH_DIRS` (including `exec` flags)
- **THEN** the alignment test fails naming the mismatched field

### Requirement: Common launcher interface
Every wrapper SHALL accept the same `--hull-*` options and `<P>_*` variables (including `<P>_AGENTS_DIR=1` for read-only `/hull-home/.agents`) and SHALL export `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`. Default networking SHALL be `provider` with auth methods or `offline` otherwise, shell-command profiles always run in shell mode, and agent-specific variables appear after common ones in `--hull-help`.

#### Scenario: Agent profile without a mode
- **WHEN** a wrapper whose profile has authentication methods starts without `<P>_NETWORK` and without provider settings
- **THEN** it selects `provider`, stops with setup guidance, and performs no engine or state operation

#### Scenario: Shell profile
- **WHEN** the reference starts with or without `--hull-shell`
- **THEN** it runs `/bin/bash` with the arguments in both cases

#### Scenario: Common storage environment variables and global skills opt-in
- **WHEN** any wrapper starts a session or prints `--hull-help`
- **THEN** the session exports `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`
- **AND** `--hull-help` lists `<P>_AGENTS_DIR=1` in the common variables section

### Requirement: Bounded agent hooks
The core SHALL call agent code only through the documented hooks `agent_validate`, `agent_approval_bypass`, `agent_command_args`, `agent_environment`, `agent_mounts` and `agent_build_args`, each at its documented point. A missing hook SHALL fall back to the core default. The core SHALL refuse a hook output outside its contract and SHALL stop with the hook's name when a hook fails. No hook SHALL run during shutdown or help.

#### Scenario: Agent part without hooks
- **WHEN** `agent/launcher.sh` defines none of the hooks
- **THEN** the session runs with the core's default behavior

#### Scenario: Hooks never see session identity
- **WHEN** the fixture agent part records the variables visible to each hook
- **THEN** none contains the session token or the container ID

#### Scenario: Hook output outside its contract
- **WHEN** a hook returns a writable bind, a mount over `/tmp`, `/run`, `/var/tmp`, `/hull-cache`, `/hull-scratch`, `/hull-home/.agents`, a profile `cache_dirs` or `scratch_dirs` destination, the workspace, the home or another mount, a malformed tmpfs size, or a variable name the core sets (including `HULL_CACHE_DIR` and `HULL_SCRATCH_DIR`)
- **THEN** the core refuses to start the session and names the hook

#### Scenario: Leftover help hook
- **WHEN** a wrapper's `agent/launcher.sh` still defines `agent_help`
- **THEN** the alignment check fails and names `agent/help.txt` as the place for its text
- **AND** the core never calls the function
