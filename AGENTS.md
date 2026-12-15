# Repository Guidelines

## Project Structure & Module Organization

`hull-opal` is a Podman wrapper for Atlassian Rovo Dev CLI. `hull-opal.sh` is
the thin entry script: on Linux/WSL it resolves its path and sources the shared
`launcher/core.sh` with this wrapper's `agent/launcher.sh`. On macOS it dispatches
to `launcher/macos/entry.py`. `hull-opal.ps1` invokes the shared Windows shim.
The core owns argument parsing, mounts, user mapping, engine checks and the
session lifecycle.

`agent/profile.json` is the single source of Rovo-specific values: wrapper and
variable names, images, labels, state paths, the native `acli` command, the
account login arguments and the exact provider hosts. `agent/launcher.sh` mirrors
it and adds the `acli rovodev` command prefix; the shared core owns the
read-only global-skills opt-in. `agent/policies/default.json` is the exact static network policy.
`Containerfile` pins the architecture-specific ACLI artifact and its checksum.

`network/`, `setup/`, `launcher/` and the shared tests are copied unchanged from
`hull-core` at tag `hull-ref-18`. Never edit them here. `tests/test_reference_copy.py`
holds the byte-identity manifest and `tests/test_alignment.py` checks that shared
files contain no wrapper identifiers and that the thin entry, profile, agent part,
help and image agree.

`tools/` holds the wrapper-owned, credential-free diagnostic spike. `docs/`
contains Rovo-specific notes, the rendered family documents, the spike guide and
`validation.md`. OpenSpec artifacts live under `openspec/`.

## Security & Configuration

Never copy credentials into the image or mount the host Podman socket into a
session. Keep `.rovodev` and `.config/acli` private and caller-owned; do not
repair their permissions automatically. The Rovo Dev plugin runtime in
`.local/share/acli` is a writable, exec-capable profile guest cache directory
(`native.cache_dirs`) on native Linux guest storage, never a host mount; `/tmp`
and the ephemeral guest-scratch `/hull-home` remain `noexec`. The shared core
mounts global skills only when `HULL_OPAL_AGENTS_DIR` is exactly `1`, and always
read-only.
Provider mode admits exactly `as.atlassian.com:443`, `api.atlassian.com:443`,
`api.statsig.com:443` and `mcp.atlassian.com:443` and never falls back to
unrestricted networking.
A missing or dynamic destination stops the launch for an explicit policy
decision. Authenticated checks belong to separately authorized operator
verification and never enter synthetic tests.

## Testing Guidelines

Run checks from the repository root with `HULL_TEST_TMPDIR` pointed at a
workspace-mounted private directory. Useful commands:

```bash
HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v
HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_alignment.py' -v
HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_image_pins.py' -v
bash ../../hull-core/tools/shellcheck.sh .
bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh
git diff --check
```

Real-engine modes are opt-in with `HULL_RUNTIME_TESTS=1` and require a supported
same-host Unix rootless engine. Checks the session cannot run are recorded in
`docs/validation.md`, not hidden.

## Change workflow

A spike may run before or during design to answer one specific question; its
question, environment, command and result belong in the change's `design.md`.
During a change, run every check the session supports; record unavailable checks
with their reason in `docs/validation.md`. After closure, host runner modes and
operator account checks are follow-up. Write documentation and user-facing text
in English.
