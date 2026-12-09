# Proposal

## Why

After a successful `hull-opal auth login`, the first authenticated `acli rovodev` invocation downloads and unpacks the Rovo Dev plugin runtime (724 MiB, including `atlassian_cli_rovodev`, `_internal/` Python 3.13 shared libraries, `twg-bin`, `rg`, and `git-ai`) into `/hull-home/.local/share/acli/<version>/plugin/rovodev/`. Because `.local/share/acli` is not currently a persistent shared directory, it falls onto the 512 MiB `noexec` ephemeral `/hull-home` tmpfs, causing extraction to fail (`Downloading new Rovo Dev version...` followed by `✗ Error: failed to execute the command`) and preventing execution of the downloaded native binaries.

## What Changes

- Add `.local/share/acli` to `native.shared_dirs` in `agent/profile.json` and `AGENT_SHARED_DIRS` in `agent/launcher.sh`, keeping `private_shared_dirs: true` and `AGENT_EXEC_TMP=0` (`/tmp` and the ephemeral `/hull-home` tmpfs remain `noexec`).
- Update the `rovo-dev-wrapper` specification (`Private Rovo Dev state`) to cover private persistent `.local/share/acli` plugin storage alongside `.rovodev` and `.config/acli` in shared-state mode.
- Update wrapper documentation (`docs/rovo-dev.md`, `AGENTS.md`, and rendered family docs such as `docs/security.md`) and tests (`tests/test_wrapper.py`, `tests/image-smoke.sh`, `tests/test_runtime.py`) to reflect and verify `.local/share/acli`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper`: Persist `.local/share/acli` as a private caller-owned shared directory in default shared-state mode so `acli rovodev` can store and execute its downloaded plugin runtime without relaxing `noexec` on `/tmp` or `/hull-home`.

## Impact

- **Wrapper-owned files:** `agent/profile.json`, `agent/launcher.sh`, `docs/rovo-dev.md`, `AGENTS.md`, rendered docs (e.g., `docs/security.md`), `openspec/specs/rovo-dev-wrapper/spec.md`, `tests/test_wrapper.py`, `tests/image-smoke.sh`, `tests/test_runtime.py`, and `docs/validation.md`.
- **Shared files untouched:** No changes to `hull-core`, `launcher/core.sh`, `network/`, `setup/`, or shared tests.
- **Host state layout:** On native Linux, `~/.local/share/acli` is mounted read/write (private `0700`); on macOS and Windows Podman Machine hosts, `<host_root>/shared/.local/share/acli` is mounted read/write at `/hull-home/.local/share/acli`. Ephemeral `.cache` (`code-nautilus`, `code-nemo`) and `.nemo` remain on the ephemeral `/hull-home` tmpfs.
- **Out of scope:** Pre-installing the Rovo Dev plugin inside the image (requires authenticated download), capturing authenticated `provider` egress hosts for plugin download/API calls, or changing `AGENT_EXEC_TMP`.
