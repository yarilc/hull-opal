# Rovo Dev in hull-opal

## Command dispatch and state

`hull-opal` runs the official ACLI binary with the protected `rovodev` prefix.
Every application argument follows that prefix unchanged, including arguments
containing spaces. `hull-opal auth login` runs `acli rovodev auth login`; the
wrapper does not expose other ACLI application commands. `--hull-shell` starts
Bash instead and never calls the command hook.

When the approval preference is enabled, a bare session or an explicit `run`
becomes `acli rovodev run --yolo`. An explicit leading `run` is consumed so the
native flag precedes the remaining arguments. Other native commands such as
`auth login` and `config`, top-level help, shell mode and the qualification
probe never receive the wrapper-injected flag. An operator can still pass
`--yolo` or its alias `--disable-permission-checks` explicitly.

The spike recorded three native state paths: `.rovodev` (declared as the
native configuration home, overridden by `HULL_OPAL_CONFIG_DIR`),
`.config/acli`, which contains ACLI configuration and `global_auth_config.yaml`,
and `.local/share/acli`, which holds the downloaded Rovo Dev plugin runtime
(native binaries and Python shared libraries). None is copied into the image.
`.rovodev` and `.config/acli` hold the account and stay caller-owned private
host directories. The plugin runtime is a re-downloadable cache: the shared
launcher keeps `.local/share/acli` in the native Linux guest cache, isolated per
project and state scope, and mounts it read/write without `noexec` so its
binaries can execute. It stays warm across sessions of the same project and is
downloaded again in a new project, after `--hull-cache prune` or after the
Podman Machine is recreated. With `HULL_OPAL_READONLY_STATE=1` it is a fresh
per-session scratch directory instead. `/tmp` and the ephemeral guest-scratch
`/hull-home` stay `noexec`. `HULL_OPAL_STATE_DIR` selects an isolated private
home and conflicts with `HULL_OPAL_CONFIG_DIR`. Unsafe ownership or permissions
stop the launch without automatic repair.

Earlier versions of `hull-opal` mounted the host `~/.local/share/acli`. That
directory is no longer mounted: Rovo Dev downloads its plugin runtime again into
the guest cache on the first run, and the account in `.rovodev` and
`.config/acli` is unchanged. The old host directory stays on disk until you
remove it.

## Approval preference

The managed preference is `HULL_OPAL_YOLO`. Basic setup saves it as enabled;
advanced setup offers the choice and can save either value. An existing saved
`false` stays in effect until setup is rerun, while a caller-provided
`HULL_OPAL_YOLO` always wins over the saved value. `1`, `true` and `yes` enable
automatic insertion; `0`, `false`, `no` and an explicitly empty value disable it
for that invocation. Values are matched case-insensitively and an unsupported
value stops the launch before any engine query. `hull-opal run --yolo` requests
the native flag directly even when the managed preference is off.

Rovo Dev's `--yolo` skips confirmations for local file operations and Bash
commands. It does not disable permissions for tools that access Atlassian data
or user-configured MCP servers; those keep their configured permissions. Hull's
network policy and container isolation are unchanged: the flag adds no
capability, mount or destination, and shell and qualification launches keep the
same outer restrictions. The operator's `acli rovodev run --help` identifies
`--disable-permission-checks` as an alias of `--yolo`; see
[Atlassian's Rovo Dev CLI guide](https://support.atlassian.com/rovo/docs/use-tools-in-rovo-dev-cli/#YOLO-mode).
Version evidence and credential-free verification are recorded in
[docs/validation.md](validation.md).

## Global skills

Repository `.agents/skills` remain available through the normal workspace
mount. Global skills are never mounted by default. Setting
`HULL_OPAL_AGENTS_DIR` to exactly `1` makes the shared launcher mount the
physical `~/.agents` on native Linux, or `~/.config/hull/shared/.agents` on
macOS and Windows Podman Machine hosts, read-only at `/hull-home/.agents` with
`nosuid,nodev`; a missing or inaccessible directory stops the launch before any
engine query. Any other value leaves it unmounted, and the mount is never made
writable.

## Provider mode and exact destinations

Provider mode admits exactly four HTTPS destinations from the shipped
`rovodev-account` profile: `as.atlassian.com:443`, `api.atlassian.com:443`,
`api.statsig.com:443` and `mcp.atlassian.com:443`. The original credential-free
spike observed only `as.atlassian.com:443`; that one-host result stays as a
historical observation in [docs/validation.md](validation.md). The next two
destinations came from the earlier requested policy decision: the workspace copy
of Atlassian's cloud allowlisting guidance lists both names in broader product
contexts, while their runtime use by the pinned Rovo Dev CLI remains separately
authorized operator verification. The saved broad wildcard-domain document is
supporting evidence, not the policy. Atlassian documents `mcp.atlassian.com` as
the hostname of its HTTPS MCP endpoint. The wrapper admits that exact authority
for transport; MCP server selection and authorization remain part of the user's
Rovo Dev configuration and Atlassian account flow. [Atlassian MCP endpoints](https://support.atlassian.com/atlassian-ai-gateway/docs/how-to-upgrade-from-atlassian-mcp-v1-to-atlassian-mcp-v2/) · [Rovo Dev MCP configuration](https://support.atlassian.com/rovo/docs/connect-to-an-mcp-server-in-rovo-dev-cli/)

A CONNECT allowlist grants HTTPS access at hostname and port granularity. TLS
requests to any application route served under an approved authority can pass,
including Statsig feature or event endpoints and MCP URL paths if the client
calls them; routes under an approved authority are governed by that server.
Exact hostnames and the shared TLS checks apply to every destination. Optional traffic
is disabled by policy; no unverified CLI flags are claimed. A customer-specific
or otherwise dynamic destination has no unrestricted fallback: stop the launch
and make an explicit policy decision first. Authenticated destinations are not
represented by the synthetic tests and remain separately authorized operator
verification.

A protected policy carried forward from the previous three-host release fails
validation before the application starts: account validation requires all four
hosts, so the former three-host policy is rejected even though it was accepted by
the older wrapper. Upgrade the protected `HULL_OPAL_NETWORK_POLICY` and the agent
profile together so the `rovodev-account` base profile contains exactly those
four host and port pairs; a manually managed policy must include every account
host, with exactly those pairs in the base profile. The new policy identity
invalidates the previous qualification evidence, so rerun the credential-free
qualification path after the update. Authenticated MCP use by a real account is
separately authorized operator verification, not part of synthetic tests.

Synthetic tests use a fake CLI and synthetic values only: they contain no
authenticated evidence, no account tokens and no Rovo Dev request transcripts.
A real account login and a minimal request are separately authorized operator
checks, recorded as follow-up in `docs/validation.md`.

## Image and updates

The image installs a versioned AMD64 or ARM64 ACLI artifact from
`acli.atlassian.com` and verifies its recorded SHA-256 before installation. The
floating `latest` URL is used only by the diagnostic spike, never by the image.
An update repeats the spike, refreshes the policy's tested version and host
evidence, and records new checksums. See [docs/validation.md](validation.md)
for the maintenance procedure.
