# Proposal

## Why

During `hull-opal` image builds, `HOME` is set to `/hull-home` before running build-time checks (`acli --version`, `acli --help`, `acli rovodev auth login --help`) and `npm install` as `root`. `acli` creates `/hull-home/.config` owned by `root:root` with mode `0700` (`drwx------`) inside the image layer, and `npm` leaves `/hull-home/.npm`. At runtime in shared-state mode, Podman mounts an ephemeral tmpfs at `/hull-home` with default copy-up, copying that `0700 root:root` `/hull-home/.config` directory into the session before binding the caller's writable `.config/acli` underneath it. As a result, the non-root session user cannot traverse `/hull-home/.config`, and `acli rovodev auth login` fails immediately with `mkdir /hull-home/.config/acli: permission denied`.

## What Changes

- Clean and recreate `/hull-home` empty with mode `1777` (`rm -rf /hull-home && mkdir -m 1777 /hull-home`) in `Containerfile` after all build-time `acli` and `npm` steps, matching the pattern used by sibling wrappers (`hull-slate`, `hull-cobalt`, `hull-quartz`).
- Update the `rovo-dev-wrapper` specification (`Reproducible native CLI installation` and `Private Rovo Dev state`) to require an empty `/hull-home` in the built runtime image and non-root traversal/write access to both `.rovodev` and `.config/acli` in shared-state mode.
- Add regression checks to `tests/image-smoke.sh` and `tests/test_runtime.py` verifying that `/hull-home/.config/acli` is accessible and writable by the non-root container user in shared-state mode and that no root-owned build leftovers exist in `/hull-home`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper`: Require the runtime image build to leave `/hull-home` empty with no root-owned build artifacts, and require shared-state sessions to expose `.config/acli` as accessible and writable to the non-root caller alongside `.rovodev`.

## Impact

- **Wrapper-owned files:** `Containerfile`, `tests/image-smoke.sh`, `tests/test_runtime.py`, `openspec/specs/rovo-dev-wrapper/spec.md`, and `docs/validation.md`.
- **Shared files untouched:** `launcher/core.sh`, `network/`, `setup/`, and shared tests remain untouched in `hull-opal` (the complementary `notmpcopyup` defense-in-depth fix is tracked in `hull-core` and will arrive via standard reference propagation).
- **Operator impact:** Rebuilding the `hull-opal` image (`--hull-build` / `HULL_OPAL_MAINTENANCE=1`) immediately resolves `acli rovodev auth login` permission failures on Windows, macOS, and Linux in shared-state mode without changing host state layout.
- **Out of scope:** Removing `@fission-ai/openspec` from `hull-opal/Containerfile` (part of a separate OpenSpec-toolchain adoption) or editing copied `hull-core` files inside `hull-opal`.
