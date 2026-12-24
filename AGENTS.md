# Repository Guidelines

## Family workspace

<!-- family-workspace:start -->
The Hull repositories are developed as sibling checkouts in one workspace:
`hull-core` (the reference), the six wrappers and the ten toolchain kits. The
workspace root is not a Git repository: nothing kept there is versioned or
safe from cleanup.

- Family-wide OpenSpec changes and specs live in `hull-core/openspec/`, even
  when a change touches every wrapper or kit. The root `openspec/` only points
  there.
- Artifacts with historical or shared value that cannot be a spec or change of
  `hull-core` go to `hull-core/openspec/workspace-history/`, through a
  `hull-core` commit.
- Shared agent memory lives in `hull-core/openspec/workspace-history/memory/`.
  Read its `README.md` when a session starts. Record there, through a
  `hull-core` commit, what later sessions need and no repository records.
  Agents keep no harness-private memory. Keep every instruction and note
  for agents in `AGENTS.md` or in the shared memory.
- Pinned upstream inputs (agent CLIs, images, kit components, locked
  packages, GitHub Actions) change only to a release that the update
  admission policy admits: see "Updating pinned upstream inputs" in
  `hull-core/docs/propagation.md`.
- Session scratch (logs, check scripts, test temporary directories, disposable
  clones) goes under `.scratch/<topic>/` in the workspace root, never in a
  repository or in a new directory at the root, and is removed once its
  results are recorded.
- An agent that delegates checks to subagents gives each one a prepared script
  with its own scratch directory and log, and checks every report against its
  log.
- Write documentation in English, and talk with the user in Italian.
- On a pushing clone, explicitly enable the reviewed privacy hooks with
  `python3 -I .github/scripts/privacy.py hooks install`. If hooks are absent
  or use a custom path, run `python3 -I .github/scripts/privacy.py check --ref <ref>`
  for every proposed branch and tag. See `hull-core/docs/propagation.md` for
  activation, updates and manual integration.
- Commit and merge locally; push only when the user asks.
<!-- family-workspace:end -->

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
`hull-core` at tag `hull-ref-23`. Never edit them here. `tests/test_reference_copy.py`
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
`api.statsig.com:443`, `mcp.atlassian.com:443` and `acli.atlassian.com:443` (the
Rovo Dev plugin download) and never falls back to unrestricted networking.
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

## Change workflow and validation environments

Validate and close work in the session where it is developed, whether it is
a planned change or a maintenance update. Checks on other hosts, a real
installation or with the operator belong to the follow-up after closure.

- **Two cycles:** the continuous cycle takes planned changes and maintenance
  updates to `main`. The periodic cycle publishes a product release when
  the user asks. Use `hull-core` `docs/release-cycles.md` to choose the kind
  of work and follow the steps for each cycle.
- **Before the change starts:** while exploring, proposing or designing, a
  spike may run on another environment to answer one specific question. The
  design records the question, the environment, the command and the result.
  A spike is never a task.
- **During the change:** run every check the session supports. A check the
  session cannot run, or one that fails because of the session's
  environment, is recorded in `docs/validation.md` as unavailable in the
  session, with its reason. It moves to the follow-up and does not block
  closure. A failure caused by the change is fixed in the change.
- **Choosing the checks:** in `hull-core`, a change runs what
  `python3 -I tools/select-tests.py` prints for its files, and its record
  keeps that output with its `map sha256`. A wrapper adoption runs the
  checklist that `tools/propagate.py` prints for it, which covers only the
  wrapper's own image, profile and tests; the reference's record is the
  evidence for the shared tests that use only the fixture profiles.
- **Parallel checks:** an agent that can start subagents runs independent
  checks in parallel on a faster model: separate runner modes, unit runs in
  different images, log summaries. It checks each report against the logs
  before recording it, and the record names the checks that shared an
  engine. A check that failed because of another suite on the same engine
  runs again alone, and the record names both results. An agent without
  subagents runs the checks itself, in parallel processes where the tools
  allow.
- **Test storage in a session:** `$HOME`, `/tmp` and `/var/tmp` are `noexec`
  there. Point `HULL_TEST_TMPDIR` at a new directory on the workspace
  mount, and remove it afterwards, or tests with stubs fail for the
  session's reasons.
- **After closure:** runs on other environments are follow-up verification:
  runner modes on WSL and on the macOS Podman Machine, `tools/adoption-run.sh`,
  `tools/windows-validate.ps1` on Windows PowerShell 5.1, sessions opened on
  another host, and operator checks with real accounts. `tasks.md` lists
  them as plain bullets under "Follow-up after closure", never as
  checkboxes. `docs/validation.md` lists them as pending, then their results.
  Host runner modes run once per product release, after its `vX.Y.Z` tags,
  at the reference tag every wrapper pins. Its runs cover the reference
  tags since the previous product release. Their host follow-ups resolve to
  the product release record. Fix defects through the continuous cycle.

`CLAUDE.md` imports this file for Claude Code and holds nothing else: edit
only `AGENTS.md`.
