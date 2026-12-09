# Design

## Context

See `proposal.md` for motivation. `hull-opal` currently declares:
- `agent/profile.json`: `"config_home": ".rovodev"`, `"shared_dirs": [".config/acli"]`, `"private_shared_dirs": true`
- `agent/launcher.sh`: `AGENT_CONFIG_HOME=.rovodev`, `AGENT_SHARED_DIRS=(.config/acli)`, `AGENT_PRIVATE_SHARED_DIRS=1`, `AGENT_EXEC_TMP=0`

The shared launcher core (`launcher/core.sh`) mounts each entry in `AGENT_SHARED_DIRS` read/write (without `noexec`) at `$AGENT_HOME/$relative` from `~/.<relative>` on Linux or `<host_root>/shared/<relative>` on macOS and Windows Podman Machine hosts, enforces caller-owned private (`0700`) permissions when `AGENT_PRIVATE_SHARED_DIRS=1`, and creates the corresponding child directories in isolated-state mode (`HULL_OPAL_STATE_DIR`) and read-only binds in read-only-state mode (`HULL_OPAL_READONLY_STATE=1`).

### Operator diagnostic evidence (Windows Podman Machine / WSL2, 2026-12-09)

After authenticating with `hull-opal auth login` (`✓ Authentication successful`), running `hull-opal` in `HULL_OPAL_NETWORK=unrestricted` default shared-state mode produced:
- `Downloading new Rovo Dev version...` followed by `✗ Error: failed to execute the command`.
- Inspecting `/hull-home` inside `hull-opal --hull-shell` after running `acli rovodev --version` showed `acli` created `/hull-home/.local/share/acli/1.3.42-stable/plugin/rovodev` on the 512 MiB `noexec` ephemeral `/hull-home` tmpfs, leaving it empty (`40` bytes) after cleanup.
- Control experiment inside `hull-opal --hull-shell`: redirecting only `/hull-home/.local/share/acli` via symlink to an exec-capable, disk-backed directory (`$PWD/.acli-probe/acli`) with `TMPDIR=$PWD/.acli-probe/tmp` succeeded immediately:
  - `acli rovodev --version` printed `Rovo Dev CLI: 202611.10.1`, `Operating System: Linux 6.18.58.1-microsoft-standard-WSL2 (x86_64)`, `Git: git version 2.39.5`.
  - `acli rovodev --help` printed the full Rovo Dev command menu (`run`, `auth`, `oauth`, `config`, `log`, `mcp`, `serve`, `acp`, `lsp`, `legacy`, `doctor`).
  - Disk usage: `724M` in `.local/share/acli` (`atlassian_cli_rovodev` 46 MiB PyInstaller `onedir` bundle + `_internal/` Python 3.13 `.so` modules, `twg/amd64/twg-bin` 125 MiB, `ripgrep/rg` 6.6 MiB, `git-ai/v2/git-ai` 7.3 MiB) and `0` bytes in `TMPDIR`.
  - Dynamic library check (`ldd`): `atlassian_cli_rovodev` requires only `libdl.so.2`, `libz.so.1`, `libpthread.so.0`, and `libc.so.6` (all present in `node:22-bookworm-slim`); `git-ai/v2/git-ai` runs cleanly (`1.27.0`), while legacy `git-ai/git-ai` links against `GLIBC_2.39` (absent in Debian Bookworm, not required by `atlassian_cli_rovodev`).
  - Additional directories created under `/hull-home`: `.cache/code-nautilus` (empty), `.cache/code-nemo` (empty), and `.nemo` (empty). None held credentials or large payloads.

## Goals / Non-Goals

**Goals:**
- Persist `.local/share/acli` as a private caller-owned shared directory so `acli rovodev` can download, store, and execute its 724 MiB plugin runtime across sessions in default shared-state mode.
- Preserve `AGENT_EXEC_TMP=0` so `/tmp`, `/var/tmp`, `/run`, and the ephemeral `/hull-home` tmpfs all remain `noexec`.
- Keep `.cache` (`code-nautilus`, `code-nemo`) and `.nemo` ephemeral on `/hull-home` tmpfs.
- Keep `agent/profile.json`, `agent/launcher.sh`, documentation, and tests fully aligned (`tests/test_alignment.py`, `tests/test_wrapper.py`, `tests/image-smoke.sh`, `tests/test_runtime.py`).

**Non-Goals:**
- Changing `hull-core` or any copied shared file in `hull-opal`.
- Pre-installing or pinning the Rovo Dev plugin tarball in `Containerfile` (authenticated download only).
- Adding authenticated Rovo Dev download/API destinations to `agent/policies/default.json` (separate follow-up once authenticated provider traffic is captured).
- Replacing `node:22-bookworm-slim` for legacy `git-ai/git-ai` (`GLIBC_2.39`), as `atlassian_cli_rovodev` and `git-ai/v2/git-ai` run on Bookworm.

## Decisions

### Decision 1: Add `.local/share/acli` to `shared_dirs` (`AGENT_SHARED_DIRS`) while keeping `AGENT_EXEC_TMP=0`

Update `agent/profile.json` (`"shared_dirs": [".config/acli", ".local/share/acli"]`) and `agent/launcher.sh` (`AGENT_SHARED_DIRS=(.config/acli .local/share/acli)`), retaining `private_shared_dirs: true` / `AGENT_PRIVATE_SHARED_DIRS=1` and `AGENT_EXEC_TMP=0`.

**Rationale:**
- Directly matches the sibling pattern established in `hull-slate` (`AGENT_SHARED_DIRS=(.local/share/opencode .cache/opencode .local/state/opencode)` with `AGENT_PRIVATE_SHARED_DIRS=1`).
- Solves all three failure causes at once: removes the 512 MiB tmpfs space cap, removes the `noexec` barrier for the downloaded ELF binaries and `_internal/*.so` libraries (host bind mounts are mounted `rw` without `noexec`, and the Landlock guard allows execution on mounted paths), and avoids re-downloading 724 MiB on every launch.
- Because `atlassian_cli_rovodev` is a PyInstaller `onedir` bundle (`TMPDIR` usage = `0`), `/tmp` and the ephemeral `/hull-home` tmpfs do not need `exec`.
- Works uniformly across shared-state, isolated-state (`HULL_OPAL_STATE_DIR`), and read-only-state (`HULL_OPAL_READONLY_STATE=1`) modes without modifying `launcher/core.sh`.

**Alternatives considered:**
- *Enable `AGENT_EXEC_TMP=1` and enlarge `/hull-home` tmpfs*: Rejected because it would weaken `noexec` on `/tmp` and `/hull-home`, require changing `hull-core`'s 512 MiB tmpfs contract, and still re-download 724 MiB on every session.
- *Persist `.cache` or `.nemo` as well*: Rejected because the probe showed only empty cache directories (`code-nautilus`, `code-nemo`, `.nemo`); keeping them ephemeral avoids creating unnecessary host state directories.

### Decision 2: Regenerate rendered docs and expand wrapper/smoke/runtime tests

- Update `docs/rovo-dev.md` and `AGENTS.md` to document `.local/share/acli` as the private ACLI plugin runtime path alongside `.rovodev` and `.config/acli`.
- Re-render family documentation (`docs/security.md` and any other rendered files affected by `agent/profile.json`) using `hull-core/tools/render-docs.py` (or keep them in exact agreement with `test_alignment.py` / `test_render_docs.py`).
- Update `tests/test_wrapper.py` (`test_help_has_no_engine_or_state_side_effects` and `test_shared_configuration_maps_the_discovered_acli_dir`) to assert `['.config/acli', '.local/share/acli']` and verify `--hull-help` creates neither directory.
- Extend `tests/image-smoke.sh` and `tests/test_runtime.py` to check that `/hull-home/.local/share/acli` is traversable, writable, and permits executing a synthetic script/executable in shared-state mode while `/tmp` and `/hull-home` remain `noexec`.

## Risks / Trade-offs

- **Risk: 724 MiB of small Python files on Windows WSL 9p/drvfs** -> Mitigation: Operator control test already ran on WSL2 9p/drvfs (`C:\Workspace\test-project`) and completed `acli rovodev --version` and `--help` cleanly; persisting `.local/share/acli` under `%USERPROFILE%\.config\hull\shared\.local\share\acli` avoids repeating the 724 MiB download on subsequent sessions.
- **Risk: Existing `hull-core` parity table checks** -> Mitigation: Check whether `hull-core/tests/test_alignment.py` tracks `hull-opal` in its sibling table; `hull-opal` is not yet in `hull-core`'s parity table, and `hull-opal/tests/test_alignment.py` validates `agent/profile.json` against `agent/launcher.sh` and `agent/policies/default.json` locally.
- **Risk: Runtime plugin updates in restricted `provider` mode** -> Mitigation: Out of scope for this change; `provider` egress hosts for authenticated plugin downloads/API calls remain a separate follow-up once captured.
