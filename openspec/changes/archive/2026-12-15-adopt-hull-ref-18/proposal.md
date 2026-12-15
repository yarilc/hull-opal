# Proposal

## Why

`hull-core` released `hull-ref-18` (merge commit `93259e4`). Since `hull-ref-17`, it completed the four-class storage program:

- `storage-classes-foundation` separates session storage into `persistent` (host), `cache` (native Linux guest, isolated per canonical project and state scope at `/hull-cache`, `HULL_CACHE_DIR`), `scratch` (native Linux guest, per session and crash-reconciled, at `/hull-scratch`, `HULL_SCRATCH_DIR`, and the ephemeral `/hull-home`), and bounded `memory` `tmpfs` (`/tmp` 128 MiB, `/var/tmp` 64 MiB, `/run` 32 MiB). It adds the profile fields `native.cache_dirs` and `native.scratch_dirs`, isolated-mode `.cache` and `.npm` guest overlays, and the centralized read-only `<P>_AGENTS_DIR=1` opt-in.
- `trusted-mirror-cache` backs the egress proxy cache on native Linux guest storage, mounted only in the proxy container.
- `guest-storage-hygiene` adds `--hull-cache list|prune` (`setup/cache.py`) and launcher-only cache metadata outside container mounts.

The tag's family path table lists `hull-opal` with `.config/acli` as its only shared directory and `.local/share/acli` as a guest cache directory, without an `agent_mounts` destination. The Rovo Dev plugin runtime in `.local/share/acli` is a re-downloadable cache of native binaries, so it belongs on executable guest cache storage rather than in host state. The wrapper-local `.agents` mount duplicates the core's opt-in, which now owns `/hull-home/.agents`, and `tools/propagate.py` reports it as a migration.

## What Changes

- Adopt `hull-ref-18` from `hull-ref-17` with `tools/propagate.py`. It copies the shared files, adds `setup/cache.py`, `tests/test_cache.py` and the fixture `help/cache.txt` files, updates `tests/test_reference_copy.py`, and re-renders `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md` and `help/{main,cache}.txt`.
- Move `.local/share/acli` from `native.shared_dirs` to `native.cache_dirs` with `exec: true` in `agent/profile.json`, and mirror it in `agent/launcher.sh` as `AGENT_SHARED_DIRS=(.config/acli)`, `AGENT_CACHE_DIRS=(.local/share/acli:exec)` and `AGENT_SCRATCH_DIRS=()`.
- Remove the wrapper-local global skills hook from `agent/launcher.sh` (`rovodev_agents_dir`, `rovodev_opt_in`, `agent_validate` and `agent_mounts`) and its two lines from `agent/help.txt`: the core mounts `/hull-home/.agents` read-only with `nosuid,nodev` for the exact `HULL_OPAL_AGENTS_DIR=1` and lists the variable among the common variables.
- Update `docs/rovo-dev.md`, `docs/setup.md`, `AGENTS.md` and `docs/network-contract.md`: the plugin runtime on the executable guest cache, the move away from the host `~/.local/share/acli`, the core's skills opt-in, and the reference's SELinux labeling paragraph.
- Update `tests/test_wrapper.py` for the profile fields, the guest cache mount, the help order and the core's `.agents` mount, and keep its guest storage off host shares as the reference's test does; update `tests/test_runtime.py` for the plugin runtime on the guest cache and the guest-scratch `/hull-home`, and the comments of `tests/image-smoke.sh`.
- Sync the wrapper specifications with the reference, update `rovo-dev-wrapper`, and add the `storage-classes` and `guest-cache-management` capabilities.

## Capabilities

### New Capabilities

- `storage-classes`: the four storage classes, project- and state-scoped guest cache, per-session guest scratch with crash reconciliation, profile guest cache and scratch directories, the read-only global skills opt-in, the trusted mirror cache and launcher-only cache metadata.
- `guest-cache-management`: the `--hull-cache list|prune` host command.

### Modified Capabilities

- `container-isolation`: `Ephemeral constrained temporary storage`, `Launch inputs on SELinux hosts` and `Ephemeral home disables image copy-up` follow the reference.
- `container-setup`: `Protected complete installation`, `Setup labels wrapper-owned directories on SELinux hosts` and `Persistent non-secret managed launch preferences` follow the reference.
- `dependency-mirror`: `Bounded mirror cache` and `Bounded metadata rewrite concurrency and strict route/header parsing` follow the reference.
- `macos-launcher`: `Protected managed installation in the guest`, `Workspace mapping and entry protection`, `Host data directory handoff on macOS` and `Local machine selection` follow the reference.
- `network-egress`: `Single protected agent profile` lists the new profile fields; `Qualification preflight resolves host-backed state and guest storage` is added.
- `rovo-dev-wrapper`: `Private Rovo Dev state` moves `.local/share/acli` to the executable guest cache; `Skills integration` relies on the core's opt-in; `Static rendered management help` covers `--hull-cache` and the common `HULL_OPAL_AGENTS_DIR` line.
- `shared-launcher`: `One shared launcher core`, `Agent launcher part consistent with the profile`, `Common launcher interface` and `Bounded agent hooks` follow the reference.
- `windows-launcher`: `Host-verified Windows NTFS sandbox data directory`, `State mounts stay clear of machine and shared data` and `Windows management command help` follow the reference.

## Impact

- **Changed by tag:** the shared `launcher/`, `network/`, `setup/` and test files listed by the propagation plan, `tests/test_reference_copy.py`, the rendered guides and help, and the new `setup/cache.py`, `tests/test_cache.py` and fixture `help/cache.txt` files.
- **Changed locally:** `agent/profile.json`, `agent/launcher.sh`, `agent/help.txt`, `AGENTS.md`, `docs/rovo-dev.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, `tests/test_wrapper.py`, `tests/test_runtime.py`, `tests/image-smoke.sh` and `openspec/specs/`.
- Existing users keep `.rovodev` and `.config/acli` on the host. Rovo Dev downloads its plugin runtime again into the guest cache on the first run in each project; the old host `~/.local/share/acli` is no longer mounted and stays on disk until the operator removes it.
- Sessions keep the ephemeral home on per-session guest scratch instead of RAM, and the temporary `tmpfs` mounts shrink to 128, 64 and 32 MiB.
