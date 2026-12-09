# Design

## Context

See `proposal.md` for motivation. In `hull-opal/Containerfile`:
- Line 17 sets `ENV HOME=/hull-home`.
- Lines 63-64 create `/hull-home` (`mkdir -p /hull-home /workspace && chmod 1777 /hull-home`).
- Lines 80-82 run `/usr/local/bin/acli --version`, `--help`, and `rovodev auth login --help` as `root`, causing `acli` to create `/hull-home/.config` (`0700 root:root`) and `/hull-home/.config/acli` in the image layer.
- Line 84 runs `npm install --global --omit=dev --ignore-scripts "@fission-ai/openspec@${OPENSPEC_VERSION}"` as `root`, leaving `/hull-home/.npm` (`root:root`) in the image layer.

Sibling wrappers (`hull-slate`, `hull-cobalt`, `hull-quartz`) already avoid this failure by recreating `/hull-home` empty (`rm -rf /hull-home && mkdir -m 1777 /hull-home`) at the end of the build steps that invoke tools under `HOME=/hull-home`. Meanwhile, `launcher/core.sh` in `hull-opal` is copied verbatim from `hull-core` and must not be edited directly here (`AGENTS.md`).

### Diagnostic evidence (Windows Podman Machine / WSL)

Observed inside `hull-opal --hull-shell` with `HULL_OPAL_NETWORK=unrestricted` in default shared-state mode:
- `id`: `uid=1000(node) gid=1000(node) groups=1000(node)`
- `ls -ld /hull-home /hull-home/.config /hull-home/.config/acli /hull-home/.rovodev`:
  - `/hull-home`: `drwxrwxrwt 6 root root`
  - `/hull-home/.config`: `drwx------ 3 root root` (copied up from the image layer)
  - `/hull-home/.config/acli`: `ls: cannot access '/hull-home/.config/acli': Permission denied`
  - `/hull-home/.rovodev`: `drwxrwxrwx 1 node node`
- `mount | grep hull-home`: confirmed both `/hull-home/.rovodev` and `/hull-home/.config/acli` were mounted rw via WSL 9p/drvfs with `uid=1000;gid=1000`, over the `/hull-home` tmpfs.
- `acli rovodev auth login` failed with `mkdir /hull-home/.config/acli: permission denied` because `uid=1000` could not traverse the copied-up `0700 root:root` `/hull-home/.config`.

## Goals / Non-Goals

**Goals:**
- Ensure the built `hull-opal` image always ends with an empty `/hull-home` directory (`mode 1777`) and zero root-owned build leftovers.
- Ensure `tests/image-smoke.sh` and `tests/test_runtime.py` catch regressions in `/hull-home/.config/acli` accessibility and writability in shared-state mode.
- Keep `hull-opal` fully compliant with `tests/test_reference_copy.py` and `tests/test_alignment.py` without modifying copied `hull-core` files.

**Non-Goals:**
- Modifying `launcher/core.sh` inside `hull-opal` (the complementary `notmpcopyup` fix is tracked in `hull-core` change `use-notmpcopyup-for-ephemeral-home` and arrives via standard propagation).
- Removing `@fission-ai/openspec` from `Containerfile` or adopting newer `hull-core` reference tags in this change.

## Decisions

### Decision 1: Clean and recreate `/hull-home` after all build-time tool invocations in `Containerfile`

In `hull-opal/Containerfile`, clean `/hull-home` in the same `RUN` layers that invoke `acli` and `npm` (or combine the cleanup right after `npm install` so no layer leaves stale state, and ideally also run the `acli` smoke commands with `HOME=/tmp` or reset `/hull-home` in the `acli` layer and after `npm install`). Specifically:
- Reset `/hull-home` (`rm -rf /hull-home && mkdir -m 1777 /hull-home`) at the end of the `acli` install layer AND at the end of the `npm install` layer (or set `HOME=/tmp` for the temporary `acli` build check and clean `/tmp/.config` + reset `/hull-home` after `npm install`).
- Resetting `/hull-home` with `rm -rf /hull-home && mkdir -m 1777 /hull-home` at the end of the final build `RUN` step (matching `hull-slate`, `hull-cobalt`, and `hull-quartz`) guarantees the final image filesystem has an empty `1777` `/hull-home` even if earlier steps touched `$HOME`. Doing it in each `RUN` layer that writes `$HOME` also avoids carrying wasted files in intermediate layers.

**Alternatives considered:**
- *Only setting `chmod 0755 /hull-home/.config` in the image*: Leaves root-owned `.config`, `.config/acli`, and `.npm` artifacts baked into the image layer and still deviates from sibling wrappers.
- *Editing `hull-opal/launcher/core.sh` directly to add `notmpcopyup`*: Violates `AGENTS.md` and fails `tests/test_reference_copy.py`.

### Decision 2: Verify `/hull-home/.config/acli` writability and clean home in tests

1. In `tests/image-smoke.sh`:
   - Check that `/hull-home/.config/acli` exists, is a directory, and is writable (`[[ -d /hull-home/.config/acli && -w /hull-home/.config/acli ]]`), and test creating and removing a temporary sentinel file inside `/hull-home/.config/acli` (not just checking `$HULL_OPAL_CONFIG_DIR`).
   - Check that no root-owned `.npm` directory was copied into `/hull-home` (`[[ ! -e /hull-home/.npm ]]`).
2. In `tests/test_runtime.py`:
   - Extend `test_both_state_modes` (or add a dedicated test method) to verify in shared-state mode via `--hull-shell` that `/hull-home/.config/acli` is traversable and writable by the non-root caller and persists to the host's synthetic `$HOME/.config/acli`, while `/hull-home/.npm` is absent.
3. In `tests/test_image_pins.py` (optional static check):
   - Verify `Containerfile` recreates `/hull-home` with `mkdir -m 1777 /hull-home` after the `acli` and `npm` install steps (or inspect the built image in `tests/test_runtime.py` if appropriate; keeping `test_image_pins.py` focused on pins and putting runtime verification in `tests/image-smoke.sh` + `tests/test_runtime.py` keeps test responsibilities clean).

## Risks / Trade-offs

- **Risk: Existing operators still have the previously built `localhost/hull-opal:latest` image** -> Mitigation: Operators rebuild the image with `HULL_OPAL_MAINTENANCE=1 hull-opal --hull-build` (or rerun `--hull-setup` / `--hull-install`). Document the rebuild step clearly when closing the change.
- **Risk: Future `Containerfile` additions reintroduce writes to `/hull-home`** -> Mitigation: Paired with `hull-core`'s `use-notmpcopyup-for-ephemeral-home` change (once propagated) and the new `tests/image-smoke.sh` / `tests/test_runtime.py` assertions, any regression is both prevented at runtime and caught in smoke/runtime testing.
