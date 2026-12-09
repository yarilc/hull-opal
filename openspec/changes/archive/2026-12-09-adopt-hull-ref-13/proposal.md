# Proposal

## Why

`hull-core` released the shared components as tag `hull-ref-13`
(commit `48971b7ecd5998328dcd66708fbf36cf75eba4d7`). This wrapper still
declares `hull-ref-12` in its shared-copy manifest and documentation. Adopting
the tag brings the new ACL, network log, family reserved-path table, expanded
management help and toolchain-state support. Two migrations are wrapper-owned:
the static-help hook removal and the removal of the bundled OpenSpec CLI.

## What Changes

- Adopt `hull-ref-13` with `tools/propagate.py`: shared files in `launcher/`,
  `network/`, `setup/` and the shared tests, the `tests/test_reference_copy.py`
  manifest, the current-state tag/commit references in `AGENTS.md` and
  `docs/network-contract.md`, the seven-row parity table and the rendered
  README and help files.
- Move the text of `agent_help()` verbatim into `agent/help.txt` (LF, ASCII),
  delete the hook from `agent/launcher.sh`, and re-render `help/` from the
  reference templates. The launcher no longer calls an agent help hook.
- Remove the OpenSpec packaging from `Containerfile`: no `OPENSPEC_VERSION`,
  no OpenSpec npm install and no OpenSpec build-time version check. The
  Debian HTTPS bootstrap, the pinned ACLI artifact and package list stay.
  Update `tests/test_image_pins.py`, `tests/image-smoke.sh` and
  `tests/test_runtime.py` to assert that `openspec` is absent instead of
  checking its pinned version.
- Keep the wrapper-owned `docs/network-contract.md` and `docs/setup.md` that
  were added on `main` before adoption; the parity table stays aligned with
  `hull-core` apart from the two current-state adoption cells.
- Leave the runner unchanged: no wrapper offers `--shared` any more. No change
  to `hull-core`, to another wrapper, or to the stashed planning change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rovo-dev-wrapper`:
  - the image installs no OpenSpec CLI and credential-free image checks reject
    any OpenSpec package or version argument;
  - help is rendered static text from `agent/help.txt` and `help/`, with no
    `agent_help` hook and no state or engine queries;
  - the wrapper's private state paths stay reserved when toolchain state is
    mounted into a session.

The reference changes `move-openspec-to-toolchain`, `expand-hull-help`,
`align-openspec-toolchain-docs` and `trim-wrapper-readme-notes` supply the
behavior recorded here. The other four changes in the range
(`add-project-egress-acls`, `prepare-hull-ref-13`,
`use-notmpcopyup-for-ephemeral-home` and
`use-powershell-toolchain-and-fix-pssa`) change shared capabilities that are
not in this wrapper's spec inventory, so they need no local delta.

## Impact

Files: the propagated shared tree, `agent/help.txt`, `agent/launcher.sh`,
`Containerfile`, `README.md`, `AGENTS.md`, the rendered docs and help, the
three image tests, this change, `openspec/specs/rovo-dev-wrapper/spec.md` and
`docs/validation.md`. Existing installations are untouched; images rebuild
under maintenance. Runner modes that need prepared images stay as documented
follow-up.
