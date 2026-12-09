# Rovo Dev in hull-opal

## Command dispatch and state

`hull-opal` runs the official ACLI binary with the protected `rovodev` prefix.
Every application argument follows that prefix unchanged, including arguments
containing spaces. `hull-opal auth login` runs `acli rovodev auth login`; the
wrapper does not expose other ACLI application commands. `--hull-shell` starts
Bash instead and never calls the command hook.

The spike recorded three private native state paths: `.rovodev` (declared as
the native configuration home, overridden by `HULL_OPAL_CONFIG_DIR`),
`.config/acli`, which contains ACLI configuration and `global_auth_config.yaml`,
and `.local/share/acli`, which holds the downloaded Rovo Dev plugin runtime
(native binaries and Python shared libraries). All three are caller-owned
private directories under the home; none is copied into the image. The plugin
directory is mounted read/write without `noexec` so those binaries can execute,
while `/tmp` and the ephemeral `/hull-home` tmpfs stay `noexec`. `HULL_OPAL_STATE_DIR`
selects an isolated private home and conflicts with `HULL_OPAL_CONFIG_DIR`.
Unsafe ownership or permissions stop the launch without automatic repair.

## Global skills

Repository `.agents/skills` remain available through the normal workspace
mount. Global `~/.agents` is never mounted by default. Setting
`HULL_OPAL_AGENTS_DIR` to exactly `1` mounts the physical host directory
read-only at `/hull-home/.agents`; a missing directory stops the launch before
any engine query. Any other value leaves it unmounted, and the mount is never
made writable.

## Provider mode and exact destinations

Provider mode admits only the exact destination recorded by the credential-free
spike: `as.atlassian.com` on port 443. The saved broad wildcard-domain document
is supporting evidence, not the policy. Optional traffic is disabled by policy;
no unverified CLI flags are claimed. A customer-specific or otherwise dynamic
destination has no unrestricted fallback: stop the launch and make an explicit
policy decision first. Authenticated destinations are not represented by the
synthetic tests and remain separately authorized operator verification.

Synthetic tests use a fake CLI and synthetic values only: they contain no
authenticated evidence, no account tokens and no Rovo Dev request transcripts.
A real account login and a minimal request are separately authorized operator
checks, recorded as follow-up in `docs/validation.md`.

There is no evidence-backed approval bypass in the pinned CLI, so `hull-opal`
has no approval variable and never adds one to make a tool work.

## Image and updates

The image installs a versioned AMD64 or ARM64 ACLI artifact from
`acli.atlassian.com` and verifies its recorded SHA-256 before installation. The
floating `latest` URL is used only by the diagnostic spike, never by the image.
An update repeats the spike, refreshes the policy's tested version and host
evidence, and records new checksums. See [docs/validation.md](docs/validation.md)
for the maintenance procedure.
