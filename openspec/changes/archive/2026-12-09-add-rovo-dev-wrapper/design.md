# Design

## Context

See `proposal.md` for motivation. `hull-opal` is an empty repository, while the five existing agent wrappers pin `hull-core` at `hull-ref-12`. The shared launcher already supports profile-driven commands, account login, private state, optional mounts, restricted networking, desktop launchers, and agent-specific hooks.

The confirmed application interface is `acli rovodev`, with login through `acli rovodev auth login`. Rovo Dev uses `.rovodev/config.yml`, `.rovodev/logs/rovodev.log`, global `~/.agents/skills`, and repository `.agents/skills`. Atlassian distributes native Linux AMD64 and ARM64 ACLI binaries.

The saved Atlassian network document describes broad wildcard domains. The shared provider proxy accepts only exact normalized hostnames, so that document alone cannot define a least-privilege policy. Customer sites may also introduce operator-specific hostnames.

## Goals / Non-Goals

**Goals:**

- Compose the existing shared profile and hooks rather than adding a Rovo-specific launcher.
- Gather reproducible evidence before choosing state mounts, provider destinations, native temporary-storage permissions, and approval-related arguments.
- Keep the diagnostic tool safe to run on an operator's Linux box and make its report easy to transfer back to this workspace.
- Pin every image input and record the reference and validation evidence needed by the wrapper family.

**Non-Goals:**

- Decrypting TLS, capturing account payloads, or collecting real credentials.
- Claiming that proxy-observed traffic is a complete host inventory when the CLI bypasses proxy settings.
- Supporting arbitrary ACLI commands or Teamwork Graph CLI.
- Editing shared components locally or guaranteeing authenticated compatibility from synthetic tests.

## Decisions

### D1. Seed the wrapper from the common `hull-ref-12` baseline

Use `hull-ref-12` for byte-identical `launcher/`, `network/`, `setup/`, and shared tests because all five sibling wrappers currently pin that tag. Use `hull-amber` as the closest structural example for account authentication and `hull-slate` only as the example for an opt-in read-only `.agents` mount.

Create the initial reference manifest directly from the tag. The normal propagation tool upgrades an existing manifest and is not a new-wrapper generator. Do not mix files from current `hull-core` main with the tagged copy.

**Alternative:** start from current `hull-core` main. Rejected for the initial implementation because it would give `hull-opal` a different shared contract from every existing wrapper and complicate parity and validation.

### D2. Compose `acli` and `rovodev` in the agent hook

Set the native command and executable to `acli`. The agent command hook returns `rovodev` for every application invocation; the shared shell mode does not call the hook. User arguments follow that protected prefix unchanged.

The account profile declares login arguments `auth login`; guided setup appends them to the wrapper command, and the command hook supplies the protected `rovodev` prefix. Thus both normal dispatch and guided login resolve to `acli rovodev auth login` without allowing a wrapper argument to select another ACLI application.

**Alternative:** install a separate `rovodev` launcher script in the image. Rejected because it adds a second command path and makes setup and restricted execution easier to diverge.

### D3. Use one private state root and an explicit skills opt-in

Declare `.rovodev` as `native.config_home` and `HULL_OPAL_CONFIG_DIR` as its host override. `HULL_OPAL_STATE_DIR` selects the shared isolated-home behavior. The spike demonstrated an additional credential-bearing path, `.config/acli` (including `global_auth_config.yaml`), so that exact directory is added deliberately as a private shared path rather than mounting the entire host home. No further ACLI path is persisted without evidence.

Repository skills need no special handling because the workspace retains its absolute path. Implement `HULL_OPAL_AGENTS_DIR=1` with early validation and a read-only mount of the physical host `~/.agents` directory. If Rovo Dev requires writes to global skills, document that the read-only integration cannot perform them; do not silently make the mount writable.

**Alternative:** include `.agents` in shared writable state. Rejected because global skills are executable instructions shared across tools and are not needed by default.

### D4. Pin native binaries and revalidate behavior on updates

Use the family's pinned Debian runtime baseline and common toolset. The spike identified versioned AMD64 and ARM64 release artifacts at `https://acli.atlassian.com/linux/1.3.42-stable/acli_1.3.42-stable_linux_<arch>.tar.gz` with independent SHA-256 values recorded in the spike record. The build selects by target architecture, downloads over verified HTTPS, verifies before installation, installs as `/usr/local/bin/acli`, and performs non-credentialed version/help smoke checks.

The diagnostic spike may inspect the current `latest` artifact to identify its version and checksum, but that floating URL must not enter the shipped `Containerfile`. An ACLI update repeats the relevant spike, updates tested policy metadata, and records new hashes. If the binary is dynamically linked, add only the runtime libraries it actually needs.

**Alternative:** install through the distribution repository or an install script. Rejected for the runtime image because repository state and installer behavior are less reproducible than a versioned binary with a recorded digest.

### D5. Build provider policy from exact observed destinations

Treat the saved wildcard-domain document as supporting evidence, not as the policy itself. Record exact hostname and port pairs during unauthenticated and separately authorized authenticated probes. Classify each destination as account login, Rovo Dev application traffic, optional telemetry/update traffic, or unrelated host traffic.

The spike observed the exact static destination `as.atlassian.com:443` for the unauthenticated flow; it is the only destination encoded initially. If a required customer-specific destination appears in authenticated operator evidence, stop that provider path and return to the design before implementation continues. Supporting it requires one of these explicit follow-up designs:

1. a protected per-site policy generated during setup;
2. a carefully bounded wildcard capability in `hull-core`;
3. a documented unsupported provider configuration.

No choice permits automatic fallback to `unrestricted`. Optional traffic is disabled only through a verified CLI switch; otherwise it is denied by policy and documented.

### D6. Derive approval and temporary-storage behavior from evidence

Do not invent a `HULL_OPAL_YOLO` mapping. The spike found no approval-bypass flag in the pinned CLI's help, so the profile's approval variable is omitted. Were a bypass demonstrated, it would be mapped to that exact argument or environment setting with shell mode and engine hardening unchanged.

Keep shared noexec temporary storage by default. Enable the profile's executable temporary-storage option only if a captured failure identifies native execution from `/tmp` or the ephemeral home. Record the failing path and successful control run. No exception applies to `/var/tmp`, `/run`, or the image root.

### D7. Keep the spike separate from runtime implementation

Add `tools/spike-rovo-dev.sh` as wrapper-owned diagnostic tooling. It requires Bash, Python 3, curl, and standard Unix tools; it does not require Podman. It uses a disposable home and a report directory selected by the operator, never the operator's normal ACLI/Rovo state.

The script has three explicit levels:

- default: download/version checks and help probes only;
- `--observe-startup`: an unauthenticated, bounded first-start probe with stdin detached;
- `--authenticated`: interactive login and first-start observation, without issuing a model prompt.

The operator must opt into each higher level independently. Authenticated mode prints a boundary notice before login and never runs `auth login` in default mode.

#### Spike record

The design must be updated with results before runtime implementation proceeds. Each run records the following result as `pending` until the operator returns the report.

| Question | Environment | Command or observation | Result |
| --- | --- | --- | --- |
| What version and immutable artifact are available? | Disposable Linux ARM64 account; curl and outbound HTTPS, 2026-12-09 | `bash tools/spike-rovo-dev.sh --report-dir <private> --observe-startup --timeout 15` against the official `latest` binary, then a check of the versioned release artifacts | `acli version 1.3.42-stable`. Versioned tarballs exist at `https://acli.atlassian.com/linux/1.3.42-stable/acli_1.3.42-stable_linux_{amd64,arm64}.tar.gz`; SHA-256 `140d0a3a688cec7e1aa209a3592b129669ce983109da063c3539b4a930021967` (AMD64) and `5342418e889b5f90f7d6f7c66ecb8049f3d2429eaddbf0913cb78682139010b7` (ARM64). The floating `latest` ARM64 binary hashed `0c867fdaf96397ccace04ee67e9557f0dd9bdd870626d7916dfda261a0070c1a` and is not used by the image. The observed file is a static Go binary; the image smoke test confirms that no additional runtime libraries are required. |
| Which state paths and permissions are created? | Empty disposable `HOME` in the report directory | Metadata snapshot after version/help probes and after bounded startup | Version/help probes created `.config` (0700) and `.config/acli/{admin,assets,brie,confluence,global_auth,global,guard,jira,rovodev}_config.yaml` (all 0600), including `global_auth_config.yaml`. Bounded unauthenticated startup added no paths. No `.rovodev` directory was created before authentication; authenticated state and logs remain a separately authorized operator check. |
| Which approval, update, telemetry, and configuration controls exist? | Same isolated CLI installation | `acli --help`, `acli rovodev --help`, `acli auth --help`, `acli rovodev auth login --help`, `acli rovodev config --help` | Root help lists `auth`, `config`, `rovodev`; it has no update or telemetry flag. `acli rovodev --help` and `acli rovodev config --help` exit 1 before authentication with guidance to create a Rovo Dev scoped API token and run `acli rovodev auth login`. Login help documents `--email` and `--token` (token read from standard input), no approval-bypass flag. No `HULL_OPAL_YOLO` mapping is added. |
| Does startup leave processes or listeners? | Same isolated CLI installation | Process-name, listening-socket and state snapshots before/after `timeout 15 acli rovodev` with stdin detached | No new process names, listening sockets or state paths. Bounded startup exited 1 with the authentication-required message; no model prompt was issued. |
| Which exact HTTPS authorities are contacted? | Local loopback CONNECT observer; no CA installation | `HTTPS_PROXY`/`HTTP_PROXY`/`ALL_PROXY` pointed at the observer during bounded startup; only `host:port` recorded | `as.atlassian.com:443` was the only CONNECT authority and connected successfully; no non-CONNECT requests. The saved wildcard-domain document remains supporting evidence only, and the exact observed authority is encoded in the provider policy. Authenticated and customer-site destinations remain operator evidence. |
| Does the CLI need executable temporary files or non-default privileges? | Disposable container or bubblewrap control environment | Run with read-only root and noexec temporary storage; record failure path, then change only the single suspected condition for the control | Not exercised in the spike session: the CLI was run on the host, not inside the restricted image. The image smoke check in task 3.2 records the temporary-storage profile used by the shipped image; no noexec exception is enabled on evidence from this spike alone. |

### Spike findings applied to the runtime contract

- The CLI persists native configuration under `.config/acli`, not only `.rovodev`.
  That directory is deliberately added as a caller-owned private shared path;
  the whole host home is never mounted.
- The unauthenticated flow needs one exact destination, `as.atlassian.com:443`.
  No dynamic or customer-specific destination was observed, so no
  dynamic-provider blocker is open for the unauthenticated path.
- No approval-bypass flag was demonstrated, so the profile omits an approval
  variable. Optional-traffic flags are not claimed either.
- These results are credential-free. Authenticated login, Rovo Dev state and
  authenticated destination inventories stay separately authorized operator
  follow-up and are not represented as evidence here.

#### Report confidentiality and completeness

The report includes an allowlisted environment summary, CLI version/help, command exit statuses, state metadata, process names, socket metadata, and CONNECT authorities. It excludes environment dumps, process arguments, configuration contents, file hashes of credential stores, authorization headers, request paths, response bodies, and packet payloads. Authenticated login output remains on the operator's terminal and is not copied into the report.

The CONNECT observer forwards encrypted bytes without inspecting them and logs only the requested `host:port`. It rejects non-CONNECT methods. If the CLI ignores proxy variables, the report marks host discovery as inconclusive rather than complete. Direct-traffic or DNS observation, if needed, is a separately authorized follow-up in an isolated network namespace.

Synthetic tests for the script use a fake `acli` and fake observer traffic. They prove that default mode never invokes login, higher levels require explicit flags, and sensitive values do not enter reports. They do not prove real Rovo Dev compatibility.

## Risks / Trade-offs

- [ACLI is supported for a limited release lifetime and is planned for eventual deprecation] → Pin the tested version, document updates, and keep Teamwork Graph migration outside this change.
- [The binary or Rovo Dev writes credentials outside `.rovodev`] → Compare disposable-home snapshots and add only demonstrated private paths.
- [A required site hostname is dynamic] → Stop provider implementation and design protected per-site support or a shared policy extension before proceeding.
- [Proxy-based observation misses direct connections] → Mark evidence inconclusive and perform a separate isolated direct-traffic probe if necessary.
- [Authenticated output contains login codes or account data] → Keep it out of files and do not request a model prompt during the spike.
- [Global skills can alter agent behavior] → Mount them only by explicit opt-in and always read-only.
- [A new CLI version changes flags, state, or endpoints] → Bind updates to a repeated spike and refreshed policy/test metadata.

## Migration Plan

There is no existing `hull-opal` installation to migrate. Implement the diagnostic tool first, record its evidence in this design, then seed the shared baseline and add the Rovo-specific profile, image, documentation, and tests. Do not publish a runtime release while required spike results remain pending or a required provider destination has no supported representation.

Rollback before release is removal of the unmerged change. After release, follow the shared last-working-release rollback procedure; never delete user `.rovodev` or `.agents` state as part of rollback.
