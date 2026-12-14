# Interactive sandbox setup

The durable contracts are [Rovo Dev setup](../openspec/specs/rovo-dev-wrapper/spec.md)
and the shared [container setup](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/openspec/specs/container-setup/spec.md).
The shared `setup/` components are copied unchanged from `hull-core` at the
reference tag recorded in [the network contract](network-contract.md). Rovo Dev
values come from `agent/profile.json`; harness-specific detail stays in
[docs/rovo-dev.md](rovo-dev.md).

Setup is the mandatory first step for new users. Run
`bash ./hull-opal.sh --hull-setup` from a reviewed checkout as the non-root
Linux/WSL user who will use the sandbox. On desktop, follow the
[macOS guide](macos.md) or the [Windows guide](windows.md). Podman and its
rootless dependencies must already be installed. Host Python 3, Bash and GNU
coreutils are also required. Setup needs terminal stdin/stdout; redirected
answers and combinations with launch flags or Rovo Dev arguments are rejected.
Help is always available through `--hull-help` without loading preferences or
using Podman.

## Choices

Basic setup asks for the Podman endpoint and the authentication method. The
`account` method reuses Rovo Dev account login through ACLI
(`hull-opal auth login`) and selects the protected `rovodev-account` profile
with exactly these HTTPS destinations: `as.atlassian.com:443`,
`api.atlassian.com:443`, `api.statsig.com:443` and `mcp.atlassian.com:443`.
Setup never asks for credentials. Real-account verification is operator
follow-up and requires separate authorization.

Advanced setup additionally covers network access (`provider`, `mirror`,
`offline` or `unrestricted`), shared or isolated state, permission bypass,
worktree scope, host CA trust, installation and command paths, and the Podman
endpoint. The saved choice is offered for review on reruns; Enter keeps it.
A direct launch with `HULL_OPAL_NETWORK` unset or empty selects `provider`;
without a protected installation and saved provider settings the launcher
stops with setup guidance before engine queries or state creation.

## Rovo Dev state

Three private caller-owned directories are used and never copied into the
image: `.rovodev` (configuration home, overridable with
`HULL_OPAL_CONFIG_DIR`), `.config/acli` (ACLI configuration and account data)
and `.local/share/acli` (the downloaded plugin runtime, mounted read/write
without `noexec`). `HULL_OPAL_STATE_DIR` selects an isolated private home and
conflicts with `HULL_OPAL_CONFIG_DIR`. Unsafe ownership or permissions stop the
launch without automatic repair.

Global skills under `~/.agents` are never mounted unless
`HULL_OPAL_AGENTS_DIR` is exactly `1`, in which case the physical host
directory is mounted read-only at `/hull-home/.agents`. Repository
`.agents/skills` remain available through the ordinary workspace mount.

## OpenSpec toolchain

The image does not bundle the OpenSpec CLI and sessions do not share the
host's OpenSpec configuration directory. Add the OpenSpec toolchain from the
[`openspec-toolchain`](toolchains.md#standalone-toolchain-repositories) kit to
keep using it. Its configuration persists as
[toolchain state](toolchains.md#toolchain-state) under `<area>/openspec/`, so
it cannot conflict with Rovo Dev's reserved paths. A wrapper still on an older
reference tag refuses schema 3 recipes; adopt this release in every wrapper
before recreating a machine with a schema 3 snapshot.

## Setup images

Each wrapper owns its setup image IDs. Setup labels the proxy, engine and guard
toolchain images it builds with `io.hull.product=hull-opal`, so different
wrappers on the same Podman engine get distinct immutable image IDs while
Podman still shares their underlying filesystem layers on disk. Multiple
releases of Opal can still share an image ID when build inputs are unchanged,
and pre-migration installations built before this label existed may still share
an unlabeled image ID across wrappers until setup reruns (causing `podman ps`
to display another wrapper's tag for those older containers). Setup records
these images by immutable ID and removes the tags of a candidate it does not
activate, but never removes the tags of older releases or killed runs. Remove a
`setup-*` tag by hand only when no `setup.json` of any wrapper on the same
Podman engine names it or records its image ID, with `podman untag`; never use
`podman image rm --force`, which deletes the image for every release or
pre-migration installation that records it. The reference's
[managed installation guide](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/setup.md#managed-installation-and-launch)
shows how to read each container's image ID and gives the read-only commands
that list the removable tags.

## Upgrading Hull

Shared host stores (`hull-toolchains` and host-saved recipe snapshots,
`hull-mirrors`, and `hull-acl`) are not guaranteed backward-compatible across
Hull upgrades. Before upgrading Hull, list and remove installed entries with
`hull-opal --hull-toolchain`, `hull-opal --hull-mirror`, and
`hull-opal --hull-acl` (`list` then `remove`), then reload them with `add`
after upgrading; wrapper credentials, project files, and persistent toolchain
state stay intact. See the full upgrade checklist in the reference's
[managed installation guide](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/setup.md#managed-installation-and-launch).

## Verification

After setup, `hull-opal --hull-version` confirms the installed product and
`hull-opal --hull-help` lists all options and environment variables. See
[the validation record](validation.md) for the checks available in the working
session and the remaining host and real-account follow-up.

## Dependency mirror profiles

Opal uses the shared mirror profile format in `mirror` and `provider` modes.
See [Managing mirror profiles](mirrors.md#managing-mirror-profiles) for
registration and verification, and the [reference profile schema](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/setup.md#dependency-mirror-profiles)
for the supported fields and examples.
