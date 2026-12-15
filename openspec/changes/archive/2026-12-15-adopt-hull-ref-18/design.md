# Design

## Decisions

1. **Shared code stays byte-identical to `hull-ref-18`:**
   - `python3 -I tools/propagate.py --apply ../hull-opal hull-ref-17 hull-ref-18` creates `adopt-hull-ref-18`, copies the shared files, adds `setup/cache.py`, `tests/test_cache.py` and the fixture `help/cache.txt` files, updates the manifest, and re-renders the guides and help.
   - The first triad run on the tag's original commit `6f3611f` failed `LauncherConsistency.test_agent_part_mismatch_is_detected`: the shared case replaced the literal `AGENT_CACHE_DIRS=()`, which this wrapper no longer declares. The case was fixed in `hull-core` before anything was pushed, `hull-ref-18` moved to `93259e4`, and this wrapper took the corrected `tests/test_alignment.py` with its manifest entry.
2. **The plugin runtime becomes an executable guest cache directory:**
   - `.local/share/acli` holds the downloaded Rovo Dev plugin runtime: native binaries and Python shared libraries that Rovo Dev can fetch again. It moves from `native.shared_dirs` to `native.cache_dirs` with `exec: true`, so the core backs it with the project's native guest cache for the current state scope, mounted `rw,nosuid,nodev` without `noexec`, and with per-session scratch under `HULL_OPAL_READONLY_STATE=1`.
   - `.rovodev` and `.config/acli` hold the account and stay private shared host state (`private_shared_dirs: true`).
   - The profile declares no `native.scratch_dirs` and still no `native.exec_tmp`, so `/tmp` and the guest-scratch `/hull-home` stay `noexec`.
   - The values match the `hull-opal` entry of the tag's `setup/family-paths.json`, so the family table check passes without the `hull-ref-17` gated entries.
3. **The core owns the global skills opt-in:**
   - The agent part drops `rovodev_agents_dir`, `rovodev_opt_in`, `agent_validate` and `agent_mounts`. The core resolves `~/.agents`, or `<host_root>/shared/.agents` on Podman Machine hosts, for the exact `HULL_OPAL_AGENTS_DIR=1`, refuses a missing or inaccessible directory before any engine query, and mounts it `ro,nosuid,nodev`.
   - `agent/help.txt` drops its two opt-in lines; the rendered `help/main.txt` lists `HULL_OPAL_AGENTS_DIR` once, among the common variables, before the agent lines.
   - `migration_notes()` of `tools/propagate.py` returns `[]` after the change.
4. **Wrapper-owned guides and tests follow the migration:**
   - `docs/rovo-dev.md` and `docs/setup.md` describe the plugin runtime on the guest cache, the note for upgrades from the host `~/.local/share/acli`, and the core's opt-in. `docs/setup.md` takes the reference's SELinux labeling paragraph and names the plugin cache among the shared project caches.
   - `tests/test_wrapper.py` checks the profile fields, a single `/hull-home/.local/share/acli` mount from the guest project cache without `noexec` in shared and isolated state, no host `~/.local/share/acli`, the help order and the `ro,nosuid,nodev` `.agents` mount. Like the reference's `tests/test_wrapper.py`, it points `XDG_CACHE_HOME` and `XDG_STATE_HOME` at a native temporary directory when its base lies on `virtiofs`, `drvfs`, `9p`, `vboxsf` or `fuse.osxfs`.
   - `tests/test_runtime.py` checks that the plugin runtime executes, lands in the project's guest cache instead of the host home, and stays warm for the next session, and that `/hull-home` is `noexec` and not a `tmpfs`. `tests/image-smoke.sh` keeps its checks; its comments name the guest cache.
5. **Delta specs merge the reference changes into the wrapper's requirements:**
   - Each requirement that `storage-classes-foundation`, `trusted-mirror-cache` or `guest-storage-hygiene` touched is merged three ways: base is the reference at `hull-ref-17`, ours is this wrapper, theirs is the reference at `hull-ref-18`. Every merge was clean, because this wrapper's shared requirements match the reference at `hull-ref-17`.
   - `rovo-dev-wrapper` is edited by hand: `Private Rovo Dev state`, `Skills integration` and `Static rendered management help`.
   - The new `storage-classes` and `guest-cache-management` specs copy the reference's requirements, and `storage-classes` keeps the reference's `<P>` placeholder for the variable prefix, explained in its Purpose. `shared-launcher` and `windows-launcher` already define the placeholder; elsewhere `<P>_` becomes `HULL_OPAL_`.
   - No requirement added or modified here exceeds OpenSpec's 500-character text limit unless the wrapper's version already did.
6. **Session-limited checks and packaging dry-run:**
   - `localhost/hull-opal:latest` is absent in this session, so the runner modes are probed and recorded as unavailable. The reference's `hull-ref-18` record holds the shared fixture evidence.
   - `tests/test_wrapper.py` also runs in `localhost/docgen:1.0.0` with `HULL_TEST_TMPDIR` on the container's native root filesystem, where the provider case is not blocked by the session's `AF_UNIX` denial. The wrapper's `main` at `hull-ref-17` runs the same way as the baseline.
   - Because shipped guides and help change, the CI-equivalent release packaging dry-run (`--verify-archives`) runs on the adoption commit.
