# Validation record

## Adoption of `hull-ref-23`: 2026-12-24

**Adopted.** `hull-core` tag `hull-ref-23`, commit `b9ec8a27b70bf455a633b19f6da928484fff8e1b`, from `hull-ref-22`. The [reference validation](https://github.com/yarilc/hull-core/blob/b9ec8a27b70bf455a633b19f6da928484fff8e1b/docs/validation.md#tag-hull-ref-23-2026-12-24) holds the reference's checks. The adoption checklist used map SHA-256 `cb047a9eefdcef2cdc775d60e9a3c0f0b225b730ad78e720bc8b85a438baa66b`.

`tools/propagate.py --apply` modified seven shared files — `launcher/engine/containers.conf`, `tests/fake_podman.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/windows/shim_tests.ps1` — and added `tests/common_runtime_cases.py`, `tests/engine_runtime_cases.py`, `tests/spec_alignment.py` and `tests/systemd-sample.{aarch64,x86_64}.Containerfile`. It re-rendered `README.md`, `docs/security.md` and `docs/toolchains.md`, moved the `tests/test_reference_copy.py` manifest and the tag and commit references in `AGENTS.md`, `README.md` and `docs/network-contract.md`, and wrote `openspec/reference-requirements.json` for `hull-ref-23`.

**Review audit.** All 7 `review:` lines were checked and are references in prose or fixture code, not hand-written lists of `tests/` files: `AGENTS.md:60`; `agent/launcher.sh:2`; `docs/network-contract.md:35,38`; `tests/test_setup_wrapper.py:7`; `tests/test_wrapper.py:3,21`. No review line needed an edit.

**Wrapper edits.**

- `tests/test_runtime.py`: removed every `RuntimeTests` case marked `dropped` for `hull-opal` in `docs/launcher-test-map.md#runtime-cases` (6 cases: `test_shell_mode_is_independent_of_the_application`, `test_openspec_is_not_bundled_in_the_image`, `test_shared_acli_config_is_writable_and_image_home_is_clean`, `test_acli_plugin_guest_cache_is_writable_executable_and_warm`, `test_global_skills_are_read_only_only_on_exact_opt_in`, `test_owned_cleanup_leaves_no_session`) and unused helpers/imports. Kept the two `kept` cases `test_unauthenticated_version_and_argument_boundaries` and `test_both_state_modes` (the ACLI login gate in both state modes). The wrapper had no `SessionEngineTests` class; added the two shared imports on their own lines, which brings in all 10 shared session engine cases:
  `from engine_runtime_cases import SessionEngineTests` and
  `from common_runtime_cases import CommonRuntimeTests`.
- `tests/run-runtime.sh`: added the `sample_environment` loop forwarding `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE` when set, and passed `"${sample_environment[@]}"` to `podman run` beside `"${guard_environment[@]}"`.
- `CHANGELOG.md`: added the `hull-ref-23` adoption bullet under `### Changed`, keeping the existing `hull-ref-21` note and the existing unreleased entries, and the two `hull-ref-23` Fixed entries: **Nested task limits** and **Image tools in the security guide**, keeping **ARM64 nested systemd check** and all earlier entries.

**Specs.** By rule D4 of `define-two-cycle-process`, `align-nested-task-limit` was transcribed into `openspec/specs/session-container-engine/spec.md` with no wrapper OpenSpec change: replaced the `<pids_limit (512)>` sentence in `Nested engine defaults and PID-namespace-safe reconciliation` with the verbatim `hull-ref-23` text while keeping its 2 scenarios verbatim, and added `Nested containers have no default task limit` (3 scenarios) verbatim. `tests.test_alignment` reports no spec departures and no stale exceptions against `openspec/reference-requirements.json`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python 3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1 over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`), without registry access. Subagents on a cheaper, faster model ran prepared scripts with short private `TMPDIR` and `HULL_TEST_TMPDIR` directories under the scratch directory; reports were checked against the logs.

| Check | Result |
| --- | --- |
| Post-edit migration and requirement check | `migration_notes()` returned 0 lines; `tests.test_alignment` passed with the spec alignment check green (included in the checklist run below). |
| `HULL_TEST_TMPDIR=<private directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins` | Passed: 89 tests, OK. |
| Beyond the checklist: `python3 -B -m unittest -v tests.test_setup_wrapper tests.test_release_packaging` | Passed: 43 tests, OK. |
| Isolated runtime discovery: `python3 -I -m unittest discover -s tests -p test_runtime.py` | Passed: 37 tests skipped (25 `CommonRuntimeTests`, 10 `SessionEngineTests`, 2 `RuntimeTests`). |
| `openspec validate --specs` | Passed: 23 specs, 0 failed. |
| Reference renderer: `python3 -I ../hull-core/tools/render_docs.py --check --target . --tag hull-ref-23` | Passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash -n tests/run-runtime.sh` | Passed. |
| Compilation, host and Python 3.9 | `COMPILE_OK` on host `python3 -I` and in cached Rocky Linux 9 image `459155a169a0` with `--interactive --network=none --read-only` for `tests/test_runtime.py`. |
| Runtime and engine modes | Unavailable: `localhost/hull-opal:latest`, `localhost/hull-opal-engine:latest`, `localhost/hull-opal-guard-toolchain:development` and `quay.io/podman/stable` are absent from the session engine (`podman image exists` exit 1), which has no registry access, and the session cannot start a nested engine (`newuidmap`). `--qualification`, `--wrapper`, the default mode and `--network` are pending host runs. |
| CI-equivalent packaging dry-run at Commit 1 `b3a44a65b19058543caf7472e0ae7deedbb85459` | Passed with `--source-repository yarilc/hull-opal`, `--source-revision b3a44a65b19058543caf7472e0ae7deedbb85459`, `SOURCE_DATE_EPOCH=1798145685`. `sha256sum -c SHA256SUMS`: both archives OK. `--verify-archives`: `Verified hull-opal-v1.2.0.tar.gz and hull-opal-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. Temporary archives were removed. |
| `git diff --check main HEAD` | Passed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-23` | Passed. |

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-opal hull-ref-15 <new reference>` (pending). It runs the runner modes in full, including the modes unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- Check hosted CI after the operator pushes the merge.

## Spec alignment with the reference (2026-12-23)

**Change:** `align-wrapper-specs` in `hull-core`.

**Plan counts.** Before: 18 `before` items (10 different, 1 missing, 1 extra, 6 missing capabilities) and 2 `range` items. After: no `before` items and only the two `range` items of `align-nested-task-limit` (`session-container-engine` "Nested containers have no default task limit" missing and "Nested engine defaults and PID-namespace-safe reconciliation" different).

**Capabilities created:** `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`, each from the reference Purpose and requirements with the wrapper's names.

**Exceptions (`openspec/reference-exceptions.json`):**
- `container-launcher` "Offline is the default runtime mode" - `omitted`: Rovo Dev declares an authentication method, so the shared rule defaults to provider mode and `Runtime modes with an offline default` states it.
- `network-egress` "Destination-binding acceptance evidence" - `omitted`: the requirement states the reference repository's acceptance evidence; wrapper adoptions carry their own validation records.
- `runtime-image` "The runtime image starts Bash" - `omitted`: the Rovo Dev runtime image starts the agent CLI; `rovo-dev-wrapper` states its entrypoint and home.
- `persistent-state` "Explicit isolated application home", "Private credential directories", "Resolved state paths and isolation scope" and "Shared state by default" - `variant`: the wrapper's native configuration directory is `.rovodev`, and its requirement text names that directory.

**Deleted or moved extras:** "Runtime image entrypoint and home" moved from `runtime-image` to `rovo-dev-wrapper`. The stale `container-isolation` shell-title copy and `windows-launcher` Bash-title copy were replaced by their renamed titles.

**Copies removed from own capabilities:** None; `rovo-dev-wrapper` held no requirement with a product requirement's title or normalized digest.

**Product Purposes:** Every product capability has the reference Purpose with the wrapper's names.

**Defects found:** `tools/legacy-names.py` allowed the old-option citation only with the literal `hull-core` wrapper name, so a wrapper's corrected `hull-opal --container-setup` line failed the check; fixed in `hull-core` commit `90397ea`.

**Checks:**
- `python3 -I tools/propagate.py ../hull-opal hull-ref-22 HEAD` from `hull-core`: 2 requirement work items, both `range`; exit 0.
- `openspec validate --specs` in `hull-opal`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and `git diff` title search: passed. The shared `tests/windows/shim_tests.ps1` keeps the pre-`hull-ref-23` test labels until the adoption copies the reference's updated shared file.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs`: passed.

No runner mode covers these specification and document changes.

### Fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-fixes` from `main`. Product specs take the reference texts of group 10: "Transparent invocation and terminal handling", the renamed "Runtime modes with a profile default", and the seven requirements added to `container-launcher`, `network-egress` and `shared-launcher` ("Approval bypass preference validation", "Launch verification boundaries are documented", "Workspace-index container names", "Owned container identity evidence", "Interrupted creation reconciliation", "Agent session settings win over toolchain variables" and "Other provider upstreams need named profiles").

**Own-capability decisions.**
- **Removed restatements:** "Skills integration" (`storage-classes/Centralized read-only global skills opt-in`, `workspace-mounts/Default workspace mount`); "Shared isolation boundary" (`container-isolation/Agent containers drop all capabilities and privilege gains`, `container-isolation/Read-only system and caller identity`, `container-launcher/Owned container lifecycle`); "Static rendered management help" (`wrapper-help/Single rendered help source`, `wrapper-help/Help without prerequisites`, `shared-launcher/Static agent help text`, `container-launcher/Side effect free wrapper help`).
- **Split:** "Managed Rovo Dev approval preference" keeps `HULL_OPAL_YOLO` control of Rovo Dev's `--yolo` flag and the direct-launch native-approval rule; its setup default, preference precedence and boolean validation are in `container-setup/Optional authority requires deliberate selection`, `container-setup/Persistent non-secret managed launch preferences` and `container-launcher/Approval bypass preference validation`. "Scope of Rovo Dev YOLO mode" keeps the native permission-flag scope; the outer boundary is in `container-isolation/Shell options do not weaken the network boundary`.
- **Agent rules kept:** "Rovo Dev command dispatch", "Reproducible native CLI installation", "Private Rovo Dev state", "Restricted provider networking", "Diagnostic spike confidentiality" and "Runtime image entrypoint and home".

**Exception reasons edited.** `container-launcher` "Offline is the default runtime mode" names "Runtime modes with a profile default". `runtime-image` "The runtime image starts Bash" names `rovo-dev-wrapper` "Runtime image entrypoint and home", which states the `acli` entrypoint and `/hull-home`; the requirement already held and was reviewed.

**Checks.**
- `python3 -I tools/propagate.py ../hull-opal hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" missing and "Nested engine defaults and PID-namespace-safe reconciliation" different).
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title search outside archive and validation record: passed.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-fixes`: passed.
- Own-capability check: no restatement remains; each split states only the agent's part; an own requirement states the `acli` entrypoint of `Containerfile`.

No runner mode covers these specification and document changes.

### Warning fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-warnings` from `main`. Product specs take the reference texts of group 13: `runtime-image` "The runtime image home and working directory" and "The runtime image provides the common toolset" added, "The runtime image sets the default editor" removed, and `container-launcher` "Session containers carry one ownership label" added with `io.hull-opal` names.

**Revised own-capability decisions.**
- `rovo-dev-wrapper` "Private Rovo Dev state" supersedes the 10.2 decision `agent rule` with `split`: the state-path rules of `persistent-state` and `toolchain-state` "Launch-time conflicts stop the session" apply; the requirement keeps Rovo Dev's `.rovodev`, `.config/acli` and executable `.local/share/acli` guest-cache paths and plugin runtime behavior.
- `rovo-dev-wrapper` "Runtime image entrypoint and home" is renamed "Runtime image entrypoint" (supersedes the 10.2 decision `agent rule`): it states the `acli` entrypoint and `HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev`; `runtime-image` "The runtime image home and working directory" states the home and working directory.

**Exceptions edited.** `runtime-image` "The runtime image starts Bash" carries the new digest `f35bfa64762ef87e6b6ba51e443bcbd08c8c2741ce2171fbb33c13501cc1c855` and names `rovo-dev-wrapper` "Runtime image entrypoint".

**Checks.**
- `python3 -I tools/propagate.py ../hull-opal hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" missing and "Nested engine defaults and PID-namespace-safe reconciliation" different); no stale, unknown or unneeded exception.
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title and sentence search outside archive and validation record: passed.
- Image check: each `runtime-image` product requirement that names an image fact and the own entrypoint requirement match `Containerfile`; "The runtime image starts Bash" is declared `omitted`.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-warnings`: passed.

No runner mode covers these specification and document changes.

## Nested systemd guide (2026-12-23)

The [`hull-ref-22` adoption](#adoption-of-hull-ref-22-2026-12-23) found that the "ARM64 nested systemd check" section of `docs/setup.md` runs `test_systemd_runs_in_nested_containers`, which this wrapper's `tests/test_runtime.py` does not define. The section came with the reference's setup guide, the baseline of `align-opal-docs-and-specs` (design D1), and still held the Rocky Linux sample digest and wording from before the reference's `refresh-rocky-test-sample`. No other wrapper's setup guide has it. This maintenance update removes the section:

- The systemd runtime cases stay in the reference, as in the other wrappers. The reference's runs are the evidence for the requirement "Systemd in nested containers" of `session-container-engine`, and its release run on the macOS Podman Machine covers Linux ARM64.
- The container-tests section of `docs/toolchains.md` shows how to run a systemd container from a session, as the scenario "Systemd containers documented" states.
- No document linked to the removed heading.

`CHANGELOG.md` gains a `Fixed` entry under `[Unreleased]` for the setup guide.

No code, test or spec changes. The reference's setup guide keeps its section, because the reference defines the test.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`. Two subagents on a cheaper, faster model ran the checks in parallel from prepared scripts, each with its own scratch directory and log. Their reports were checked against the logs. None of these checks used the container engine.

| Check | Result |
| --- | --- |
| `git diff --check main HEAD`, and the reference's `tools/legacy-names.py` on the wrapper | Passed. |
| `git grep` at `HEAD` for the test name, `HULL_TEST_SYSTEMD_SAMPLE`, "ARM64 nested systemd" and the section's anchor, outside `docs/validation.md` and archived changes | Passed: only the new changelog entry names them. |
| `HULL_TEST_TMPDIR=<scratch directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_release_packaging`: the host unit modules of the adoption checklist, and the changelog tests | Passed: 92 tests, none skipped. |
| `package_release.py --output-dir <scratch directory> --source-repository yarilc/hull-opal --source-revision <HEAD>`, `sha256sum -c SHA256SUMS`, then `package_release.py --verify-archives <scratch directory>` | Passed: `hull-opal-v1.2.0.tar.gz` and `hull-opal-v1.2.0.zip`, 90 files, identical trees with a complete manifest and resolved local links and headings; `--hull-version` and `--hull-help` of the extracted product passed. |
| `privacy.py staged` before each commit, and `privacy.py check --ref refs/heads/remove-opal-nested-systemd-guide` | Passed. |

No runner mode or other check covers these files, so none is unavailable.

### Follow-up after closure

- Check hosted CI after the operator pushes `main`.

### Hosted CI after the push (2026-12-23)

The user pushed `main` at the merge `38e475a` (`38e475a0f00575ea898476c1f208f07928b8727f`) of this update. On 2026-12-23, `git ls-remote` over HTTPS showed the published `main` equal to the local one, and only `main` on the remote. Through the public GitHub API, `actions/runs?head_sha=<commit>` and `actions/runs/<id>/jobs` show the `CI` run [`51364178603`](https://github.com/yarilc/hull-opal/actions/runs/51364178603) (`push` event). It passed on attempt 1: its `verify` job completed with success at 2026-12-23T15:11:43Z, with all 12 steps passed and none skipped, including the privacy check, `Host unit tests` and `Release packaging dry-run`.

The merged local branch `remove-opal-nested-systemd-guide` was deleted after the run passed.

## Real-account checks (2026-12-23)

The operator reported that they tested every version of `hull-opal` pushed
to GitHub with a real account, in provider mode, on the Mac and on Windows.
That covers `v1.2.0` and `main` as pushed on 2026-12-23, both with ACLI
1.3.43. It includes the authenticated Rovo Dev use in provider mode that
[Change: allow-opal-acli-plugin-download (2026-12-18)](#change-allow-opal-acli-plugin-download-2026-12-18)
left to the operator.

That record's two pending Windows checks close too. On 2026-12-23 the
operator ran `hull-opal --hull-netlog --follow` from PowerShell during a
provider session on Windows. The report does not name the installed
release. The excerpt, from 12:17:23 to 12:18:55 local time, lists 13
connections, each opened and closed, and no denial:

| Destination | Connections | Admitted by |
| --- | --- | --- |
| `api.statsig.com:443` | 2 | `rovodev-account` profile |
| `api.atlassian.com:443` | 4 | `rovodev-account` profile |
| `mcp.atlassian.com:443` | 5 | `rovodev-account` profile |
| `as.atlassian.com:443` | 1 | `rovodev-account` profile |
| `raw.githubusercontent.com:443` | 1 (355,874 bytes in) | Tunnel grant `0f2fb851` |

`hull-opal --hull-acl list` for the same project lists `0f2fb851` as the
tunnel grant for `raw.githubusercontent.com:443`, with its full-access
warning. The id is what `tunnel_entry()` in `network/mirror_policy.py`
gives that grant: the first eight hex digits of the SHA-256 of
`tunnel:raw.githubusercontent.com`. The operator
granted it because Rovo Dev tries to reach that host, as almost every agent
CLI does. The shipped policy still leaves it out.

The log has no `acli.atlassian.com` connection, so the session downloaded
no plugin. The operator confirmed that a new session reuses the downloaded
plugin: the cache reuse check passed. Only a download reaches
`acli.atlassian.com:443`; the operator smoke test of 2026-12-18 shows one,
through the proxy, with no denied Atlassian host. `--hull-netlog --follow`
itself works from the Windows entry.

This also resolves the real-account follow-up of
[Agent CLI update (2026-12-20)](#agent-cli-update-2026-12-20).
Authenticated checks that older records list as not yet covered stay as
they are.

## Stale engine wording (2026-12-23)

The [`hull-ref-21` adoption](#adoption-of-hull-ref-21-2026-12-22) of the reference found text that still tied the session engine to the images of the toolchain library. A search of the family's current documents and specs by this update found the rest. Since `always-start-session-engine`, every session starts the engine unless `HULL_OPAL_ENGINE=0`. This maintenance update corrects:

- `docs/setup.md`: the engine image paragraph said that sessions run the engine when the toolchain library holds image toolchains.
- `docs/setup.md`: the sentence on sessions before the one-time image store rebuild. They start their engine without the library's image store and warn, as the scenario "Store written for fuse-overlayfs" of `session-container-engine` states, instead of starting without an engine.

`CHANGELOG.md` gains a `Fixed` entry under `[Unreleased]` for the setup guide.

No code or test changes. The behavior is the one `hull-ref-21` brought.

A subagent on a cheaper, faster model ran the unit command from a prepared script, with its own scratch directory and one log per wrapper. Its report was checked against the logs. The other checks ran in the working session. None used the container engine.

| Check | Result |
| --- | --- |
| Reference `tools/legacy-names.py` on the wrapper, and `git diff --check main HEAD` | Passed. |
| `render_docs.py --check --target ../hull-opal --tag hull-ref-22`, with the renderer of `hull-ref-22` | Passed. The renderer of `hull-core` `main` reports `docs/toolchains.md` as out of date, because `align-nested-task-limit` changed its template after the tag; the next adoption brings it. |
| `HULL_TEST_TMPDIR=<scratch directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_release_packaging`: the host unit modules of the adoption checklist, and the changelog tests | Passed: 92 tests, none skipped. |
| `privacy.py staged` before each commit, and `privacy.py check --ref refs/heads/fix-stale-engine-wording` | Passed. |

No runner mode or other check covers these files, so none is unavailable.

### Follow-up after closure

- Check hosted CI after the operator pushes `main`.

## Adoption of `hull-ref-22`: 2026-12-23

**Adopted.** `hull-core` tag `hull-ref-22`, commit `439f7409ac242912037f36332bb44010534fdf12`, from `hull-ref-21`. `tools/propagate.py` copied three changed shared files, with none added or removed: `tests/guard_runtime_fixture.py`, `tests/test_session.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and the tag and commit moved in `AGENTS.md`, `README.md` and `docs/network-contract.md`. The plan printed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/a0bd1ece3745ae9e3ceeb2b08eb60c03f32c9821/docs/validation.md#tag-hull-ref-22-2026-12-22) holds the reference's checks of the shared files. Its one reference change, `host-runs-on-wsl-and-macos`, has no spec in this wrapper, and its changelog entry concerns only the reference's setup guide. The adoption checklist used map SHA-256 `d520288993127d23a4577539550c30a9d13c40e711ac65e60a59bc68d6653e56`.

**Found during the adoption.** The "ARM64 nested systemd check" section of `docs/setup.md` runs `test_systemd_runs_in_nested_containers`, which this wrapper's `tests/test_runtime.py` does not define. The adoption does not cause it; the shared memory lists it as open.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`, and a rootless Podman 6.2.1 engine over TCP without registry access. A subagent on a cheaper, faster model ran a prepared script with private workspace `HULL_TEST_TMPDIR` and `TMPDIR` directories and one log per command. Its report was checked against the logs. None of these checks used the container engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 62 tests. |
| Beyond the checklist: `python3 -m unittest tests.test_setup_wrapper`, which imports the copied `tests/test_setup.py` | Passed: 13 tests. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-22` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable: `localhost/hull-opal:latest` is absent, and the session engine cannot resolve the image registry to build it. |
| CI-equivalent packaging dry-run at adoption commit `82d2265c159b533b6861ac4351b50b8cd01927a6` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision 82d2265c159b533b6861ac4351b50b8cd01927a6`, `SOURCE_DATE_EPOCH=1797984825`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.2.0.tar.gz and hull-opal-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py staged` and `check --ref refs/heads/adopt-hull-ref-22` | Passed. |

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-opal hull-ref-15 <new reference>` (pending). It runs `--setup-runtime` and the other runner modes in full.
- Check hosted CI after the operator pushes the merge.

## Change: host-runs-on-wsl-and-macos (2026-12-22)

On SELinux engines, the runtime runner disables labels for the container
that mounts the engine socket. The containers it starts retain their labels.
Setup acceptance compares the stable
fields and permissions of reports that require requalification. Reusable reports still
require identical bytes.

The working session used Linux `aarch64`, Python 3.11 and a rootless session
Podman engine. The unit runs used separate private workspace directories.

| Check | Result |
| --- | --- |
| Adoption unit command (`test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_image_pins`, `test_setup_wrapper`) | 77 passed on both this branch and `main`. |
| `bash -n tests/run-runtime.sh`, Python compile, legacy-name and diff checks | Passed. The old Alpine pin is absent from `tests/`. |
| Stubbed Podman and synthetic qualification reports | Passed. The six combinations verified SELinux on and off with populated, unset and empty sample overrides. The report checks accepted refreshed measurement fields and rejected changes to the identity, permissions and reusable bytes. |
| CI-equivalent packaging of `3859ca8424092d530bffc24226851e47c5d58347` | Passed with `--source-repository yarilc/hull-opal`, `--source-revision 3859ca8424092d530bffc24226851e47c5d58347` and `SOURCE_DATE_EPOCH=1797981469`. `sha256sum -c SHA256SUMS` passed. `Verified hull-opal-v1.2.0.tar.gz and hull-opal-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |
| `privacy.py staged` and `privacy.py check --ref refs/heads/host-runs-on-wsl-and-macos` | Passed. |
| ShellCheck, `--setup-runtime` and the default runtime mode | Unavailable. The pinned ShellCheck and wrapper runtime images were absent. The session engine could not resolve the image registry. |

### Follow-up after closure

- Run this wrapper's adoption checklist on WSL or the macOS Podman Machine
  at the next product release. Include the runtime checks listed as unavailable.
- Check hosted CI after the operator pushes the merge.

## Adoption of `hull-ref-21`: 2026-12-22

**Adopted.** `hull-core` tag `hull-ref-21`, commit `ac7cbfe45377ed8ba2e18351204abb052e6a5100`, from `hull-ref-20`. `tools/propagate.py` copied 46 changed shared files, with none added or removed: `.github/scripts/package_release.py`, `.github/scripts/privacy.py`, `launcher/core.sh`, `launcher/engine/containers.conf`, `network/README.md`, `network/agent_profile.py`, `network/control.py`, `network/hull-fetch`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_probe.py`, `network/qualification_proxy.py`, `network/qualification_records.py`, `network/qualify.py`, `network/relay.py`, `network/session.py`, `setup/acl.py`, `setup/common.py`, `setup/engine.py`, `setup/netlog.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/fake_podman.py`, the eight fixture help files `tests/fixtures/{agent,shell-agent}/help/{acl,main,netlog,toolchain}.txt`, `tests/test_acl.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_netlog.py`, `tests/test_network_policy.py`, `tests/test_qualification.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py` and `tests/windows/shim_tests.ps1`. The `tests/test_reference_copy.py` manifest moved to the tag. `README.md`, `docs/{mirrors,security,toolchains,windows}.md` and `help/{acl,main,netlog,toolchain}.txt` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md` and `docs/network-contract.md` moved to `hull-ref-21`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged. The plan listed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/ac7cbfe45377ed8ba2e18351204abb052e6a5100/docs/validation.md#release-hull-ref-21-2026-12-22) lists the 13 reference changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8219f96c605262d19e594a56823e48a248eb02e950c80f8467145236d72efea9`.

**Wrapper edits:**

- The `[Unreleased]` section of `CHANGELOG.md` carries the reference's entries since `hull-ref-20`, worded for this wrapper: tunnel grants, `--hull-netlog --denied`, `HULL_OPAL_ENGINE`, the engine's CPU budget and exec cleanup, the engine in every session, `HULL_OPAL_TOOLCHAINS=0` keeping the engine (breaking) and the mirror sessions' CONNECT frontend.
- `tests/test_wrapper.py`, `tests/test_runtime.py` and `tests/test_network_runtime.py` set `HULL_OPAL_ENGINE=0` by default, as the reference's harnesses do (design D8 of `always-start-session-engine`). They already set `HULL_OPAL_TOOLCHAINS=0`, which now keeps the engine. This wrapper has no session engine cases.

**Specs.** By rule D4 of `define-two-cycle-process`, the reference deltas were applied directly to this wrapper's main specs, with no wrapper OpenSpec change. Each requirement is a three-way merge of this wrapper's text, the reference's `hull-ref-20` text and its `hull-ref-21` text, with this wrapper's names:

- `network-egress`, from `add-acl-tunnel-grants`: "Restricted sessions have no direct external path" replaced, because this wrapper held the old reference text; "Client compatibility does not establish enforcement" replaced, because this wrapper held the old reference text; "Credential-free local enforcement qualification" replaced, because this wrapper held the old reference text.
- `session-container-engine`, from `always-start-session-engine` and `tune-session-engine-capacity`: "Engine for sessions with library images" was renamed "Engine in every session". "Engine in every session" replaced, because this wrapper held the old reference text; "Engine mounts only the workspace and the image store" replaced, because this wrapper held the old reference text; "Engine documentation" replaced, because this wrapper held the old reference text. "Engine storage on kernel overlay" and "Engine budgets" were replaced, because this wrapper held the old reference text. "Empty image store at launch", "Engine errors name the opt-out", "Engine setting in wrapper help" and "Prompt cleanup of finished exec sessions" were added.
- `toolchain-library`, from `always-start-session-engine`: "Self-describing library for the agent" replaced, because this wrapper held the old reference text; "Image removal waits for idle engines" replaced, because this wrapper held the old reference text.
- `container-setup`, from `fix-hull-ref-20-adoption-defects`: "State mode explanation names the shared directories" was added.

The other reference changes carry no delta for a capability of this wrapper.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`. The session reached a shared rootless Podman 6.2.1 engine over TCP (client 4.3.1, `crun`, `cgroupfs`), and could not start a session container engine there (`newuidmap`), as the reference's record states.

- Claude Haiku subagents ran a prepared script with its own log: the checklist's unit command with a private workspace `HULL_TEST_TMPDIR`, then `tests/test_wrapper.py` with a native `TMPDIR`. A first run used a longer fixture path. Each report was checked against its log, and none of these checks used the container engine.
- `--hull-build` refuses a TCP engine, so `localhost/hull-opal:latest` was built with `podman build --format docker`, the `build-ca` secret and the launcher's `build-inputs-hash` label `08946ca02be3711ddefcb7f88eeda2fd323ee8ab79cdac689e68fdde804c8622`: image `dac9b51a4dd806a52a5f9c30b9d01fa05907cc13f80739bf550a4ba35792ab29`, `arm64`. `localhost/hull-opal-engine:latest` (`podman build --pull=never launcher/engine`) is image `7721eb39db932ce7a4326272579d8abdae8225607414264e20beb960d53cf177`, and `localhost/hull-opal-guard-toolchain:development` is image `0af81efbad8d0c3dd46ca63c960248424aa313e32712e5d94db861ae7fbaa05d`, both the reference's images.
- The runner modes ran serially in the main session, on the working tree that became the adoption commit. A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. No other line changed.
- A sampler counted the running containers every second. No run had more than two.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_setup_wrapper` | Passed: 77 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Beyond the checklist: `python3 -m unittest tests.test_wrapper` on the host | Passed: 22 tests. |
| `bash tests/run-runtime.sh --setup-runtime`, `test_unrestricted_fresh_setup_and_shell` | Failed for the session's reason: setup's smoke session now starts the container engine (`always-start-session-engine`), and the engine did not start in this session: it did not answer as a rootless engine, or it was gone before its budget inspection (`no such container`). The reference's `--setup-runtime` failed the same way. |
| `bash tests/run-runtime.sh --qualification`, 56 of 62 cases | Passed, none skipped: the 54 `QualificationContracts` cases, `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 22 tests, none skipped. |
| `bash tests/run-runtime.sh`, the 8 `RuntimeTests` cases of the mode | Passed, none skipped. At `hull-ref-20` all eight failed; `fix-hull-ref-20-adoption-defects` fixed them. |
| `bash tests/run-runtime.sh --network` | Both `NetworkRuntimeTests` cases, `test_provider_mode_without_prepared_policy_stops_before_application` and `test_undeclared_destination_has_no_unrestricted_fallback`, passed. |
| Unavailable in the session | the other `--setup-runtime` cases (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`) and the other six `QualificationRuntime` cases of `--qualification`. They need at least three containers at once, and the session runs at most two; the session engine also cannot start here. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-21` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `openspec validate --specs --strict` (OpenSpec 2.4.1) | No errors. 27 warnings in 11 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `48018aa2b3a90bea10b0e8eef85dfcc7b5cb90f8` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision 48018aa2b3a90bea10b0e8eef85dfcc7b5cb90f8`, `SOURCE_DATE_EPOCH=1797973545`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.2.0.tar.gz and hull-opal-v1.2.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-21` | Passed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-opal hull-ref-20 hull-ref-21` (pending). It runs the runner modes in full, including those unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the engine image and the shared setup change, then open a session and confirm that its container engine starts.

## Change: fix-hull-ref-20-adoption-defects (2026-12-22)

Credential-free tests now assert the ACLI login request in both state modes
and after unrestricted setup. They check the ACLI pin from a shell session,
clear inherited wrapper and authentication settings, and check cleanup only
for sessions owned by the test project. The guide documents the login request
and the wrapper's `--hull-version` command.

The baseline at `826193d` and the fix at `6a18108` used the same `linux/arm64`
image, `a826f4592f4610a851ff5ab6ed6ac9cd977c20e6fe994295a4303767a34fe5c0`.
It was built as `localhost/hull-opal:latest` in Docker format with
`build-inputs-hash` `37fc1a375ec40413db396e54473979041560ce8c7ceffa8e7f702cf5555dafdc`.
The scratch runner used engine UID and GID 1000 and the engine's Unix socket.
The session ran Linux `aarch64`, Python 3.11.2 and rootless Podman 6.2.1
(client 4.3.1, cgroupfs). The setup cases built their disposable proxy image
from Python base digest `239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254`.

In a container with no network and an empty home for each probe,
`acli --version` exited 0 with first line `acli version 1.3.43-stable`.
`acli rovodev --version` and `acli rovodev --help` both exited 1 and
printed the same first line. The wrapper's help case therefore also
expects the login request.

```text
✗ Error: to get started, authenticate your Atlassian account: 1. Create a Rovo Dev scoped API token: https://go.atlassian.com/rovo-dev-api-token 2. Authenticate with: 'acli rovodev auth login' 3. Start using 'acli rovodev run'
```

| Runtime case | Baseline | Fix |
| --- | --- | --- |
| `test_acli_plugin_guest_cache_is_writable_executable_and_warm` | `statfs /hull-home/.rovodev` | Passed |
| `test_both_state_modes` | `statfs /hull-home/.rovodev` | Passed |
| `test_global_skills_are_read_only_only_on_exact_opt_in` | `statfs /hull-home/.rovodev` | Passed |
| `test_openspec_is_not_bundled_in_the_image` | `statfs /hull-home/.rovodev` | Passed |
| `test_owned_cleanup_leaves_no_session` | Counted the runner container | Passed |
| `test_shared_acli_config_is_writable_and_image_home_is_clean` | `statfs /hull-home/.rovodev` | Passed |
| `test_shell_mode_is_independent_of_the_application` | `statfs /hull-home/.rovodev` | Passed |
| `test_unauthenticated_version_and_argument_boundaries` | `statfs /hull-home/.rovodev` | Passed |
| `test_provider_mode_without_prepared_policy_stops_before_application` | Passed | Passed, including absence of the ACLI login request |
| `test_undeclared_destination_has_no_unrestricted_fallback` | Passed | Passed |
| `test_unrestricted_fresh_setup_and_shell` | Relocated `--version` reached the login request and failed the old expectation | Passed |

The intermediate default run passed six of eight cases, including cleanup.
Both remaining cases reached the login request and failed the old `--version`
expectation. All three edited test modules compiled. Two Codex Luna subagents
ran independent checks with private scratch directories. The unit triad passed
63 cases. `legacy-names.py`, `git diff --check` and the branch privacy check
passed. The CI-equivalent packaging dry-run at
`6a18108beda7d8535da86ee08ea5eb9d03716fbf` passed with `--source-repository
yarilc/hull-opal` and `SOURCE_DATE_EPOCH=1797899489`. `sha256sum -c SHA256SUMS`
passed for both v1.2.0 archives. `--verify-archives` found identical trees,
90 manifest files and passing `--hull-version` and `--hull-help` smoke checks.

**Follow-up after closure.** Pushed on 2026-12-22 at `9753efc`
(`9753efc331feb32b4b95d91eacf8176d990ae2d8`). [Hosted CI passed](https://github.com/yarilc/hull-opal/actions/runs/50938926093)
(`verify`, attempt 1, completed 2026-12-22T00:56:35Z). The updated provider
setup case compiled; its runtime check needs three containers and remains
pending for the full adoption run on WSL or native Linux.

## Node.js 24 runtime base (2026-12-20)

This wrapper's part of the `hull-core` planned change
`migrate-hull-runtime-node24`, shipped in product release `v1.2.0`. The
admission, the Node.js 22 to 24 notes and the CLI engine constraints are in
`hull-core` `docs/validation.md`, "Change `migrate-hull-runtime-node24`".
The `hull-core` recheck at 2026-12-20T23:19Z admitted the Node.js 24 index
below: Docker Hub still served it, with no push after 2026-12-19T08:40:29Z,
and nodejs.org listed no Node.js 24.x newer than v24.24.0. The wrapper keeps
`hull-ref-20`.

- **Change:** the root `Containerfile` `FROM` line moves from
  `node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`
  to
  `node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`,
  the digest `hull-core` pins. Also edited: `Containerfile` and the `Containerfile` row of `docs/network-contract.md`. `CHANGELOG.md`
  names the previous and new lines. No other pin changes.
- **Image:** `podman build --pull=never` on the session's aarch64 engine
  passed, with the Debian packages fetched over verified HTTPS. In the
  image (`b2a3e29eedec`): Node.js v24.24.0, npm 11.21.3, Debian 12.15,
  `libc6` 2.36-9+deb12u15, no `openspec`; `acli --version` printed `acli version 1.3.43-stable`.
- **Unit tests on the session host** (`HULL_TEST_TMPDIR` on the workspace
  mount): `test_image_pins`, `test_agent_profile`, `test_network_policy`,
  `test_alignment` and `test_reference_copy` ran 82 tests, OK.
  `legacy-names.py` of `hull-core` and `git diff --check` passed.
- **`test_wrapper`** in `localhost/docgen:1.0.0`, because the session host
  denies Unix sockets: 22 tests, OK.
- **Unavailable in the session:** the runner modes of the adoption checklist
  (`--setup-runtime`, `--qualification`, `--wrapper`,
  `-k SessionEngineTests` and `--network`), the session engine and guard
  toolchain images they use, and a maintenance rebuild through the wrapper,
  because the session's Podman service is reached over TCP and the launcher
  accepts only a same-host Unix launch service; the amd64 image. They move to
  the host runs of product release `v1.2.0`.

## Reference changelog entries for v1.2.0 (2026-12-20)

A maintenance update before step 3 of the product release (`hull-core`
`docs/release-cycles.md`). This wrapper shipped `hull-ref-15` in `v1.1.0` and
adopted `hull-ref-16` to `hull-ref-20` without changelog entries. The
`## [Unreleased]` section now carries the reference's unreleased entries, as
completed in `hull-core` ("Changelog completion for v1.2.0"), with the
reference's variable prefix replaced by this wrapper's. An adoption line names
the reference range, and this wrapper's own entries stay in place.
`git diff --check` passed.

## Tests read the agent CLI pin (2026-12-20)

The version assertions read the `Containerfile` pin `1.3.43-stable`. The 82 host unit tests
passed on `main`, the change branch, and a disposable copy with pin
`1.3.44-stable`. The runtime expectations matched the version evidence and the
changed Python modules passed `py_compile`. Both release archives passed
the packaging dry-run, checksum and extracted-tree checks. The legacy
name scan and branch diff check passed.

Pending after the next product release: the default runtime mode via
`tools/adoption-run.sh` on WSL or the native Linux host. The session
had a TCP Podman service and lacked the wrapper runtime image. See the
[family validation record](https://github.com/yarilc/hull-core/blob/b598dc2b46b721ca6600df147e8d2928caafa777/docs/validation.md#change-define-two-cycle-process-2026-12-20).

## Agent CLI update (2026-12-20)

One update check at 2026-12-20T01:29Z covered the six agent CLIs of the family,
under the admission policy in `hull-core` `docs/propagation.md` ("Updating pinned
upstream inputs"). This record holds this wrapper's input. OpenCode
(`hull-slate`) and Antigravity (`hull-cobalt`) were held: each has a younger
release under 36 hours whose fixes may touch the candidate.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| ACLI | `1.3.42-stable` | `1.3.43-stable` (12-17T03:19Z, artifact `Last-Modified`; the floating `latest` serves it) | none | admit `1.3.43-stable` | none |

- **Review:** Atlassian publishes no notes for this release. The family-wide
  check of 2026-12-18 held it until this wrapper's own comparison admitted it
  ("Family-wide update check" in `hull-core` `docs/validation.md`).
- **Startup spike:** `bash tools/spike-rovo-dev.sh --observe-startup` ran with
  both `linux-arm64` binaries (`HULL_SPIKE_ACLI_BIN`). The version, startup and
  `rovodev`, `auth`, `login` and `config` help results are identical. The root
  help adds one notice: the Teamwork Graph CLI (`twg`) is now Atlassian's
  recommended CLI, and ACLI will be deprecated later, with timelines announced
  in advance.
- **Static inventory:** `1.3.43-stable` adds `teamwork-graph.atlassian.com`
  and `ecosystem.atlassian.net`. Rovo Dev does not use them and the profile does
  not allow them; the policy revision stays `rovodev-2026-12-18-v4`.
- **Checksums:** both new archives were hashed after download. The
  `1.3.42-stable` archives from the same URLs still match the previous pins.

- **Session checks** (Linux `aarch64`, Python 3.11.2, session engine Podman
  6.2.0): The modules `test_image_pins`, `test_agent_profile`,
  `test_network_policy`, `test_alignment`, `test_reference_copy`,
  `test_release_packaging`, `test_wrapper` and `test_setup_wrapper` ran 145
  tests, all passed, on the branch and on `main`. The first branch run failed
  three of them: the new `tested.cli` text was longer than the policy's
  120-character limit. The text was shortened before the commit, and the rerun
  passed. The runtime test modules compile. `git diff --check`, the legacy-name
  check and the branch privacy check passed.
- **Image build:** `podman build --pull=never` from the pinned base built image
  `800edfbe6f59` at the first pin commit, whose `Containerfile` is the final one. In a container with no network, a read-only root, all
  capabilities dropped and user 1000, the CLI reported `acli version 1.3.43-stable`.
- **Packaging:** the release packaging dry-run and `--verify-archives` passed
  at the record commit.
- **Unavailable in the session:** the runner modes, which need a protected
  installation, the guard and more than two containers.

Follow-up after closure:

- On each host, rebuild with `HULL_OPAL_MAINTENANCE=1 --hull-build` and rerun
  `--hull-setup`, because the runtime image identity changes.
- A provider session with a real account, separately authorized by the
  operator: passed, see "Real-account checks (2026-12-23)" above.

## Adoption of `hull-ref-20`: 2026-12-19

**Adopted.** `hull-core` tag `hull-ref-20`, commit `1c2859840711160633d319274258df359e025ba0`, from `hull-ref-19`. `tools/propagate.py` copied 15 shared files: `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `launcher/engine/Containerfile`, `network/Containerfile`, `network/README.md`, `network/control.py`, `network/guard-build.Containerfile`, `tests/test_alignment.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_platform.py`, `tests/test_release_packaging.py`, `tests/test_setup.py` and `.github/scripts/privacy.py`. The privacy gate `.github/scripts/privacy.py` is new in this wrapper. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` was re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md` and `docs/network-contract.md` moved to `hull-ref-20`. The 39 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/1c2859840711160633d319274258df359e025ba0/docs/validation.md#release-hull-ref-20-2026-12-19) lists the changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.

**Wrapper edits.** None. The two `AGENTS.md` lines that name `.github/scripts/privacy.py` belong to the family block, and they are correct now that the file exists. `migration_notes()` returns `[]`.

**Specs.** The archived change `2026-12-19-adopt-hull-ref-20` synced `network-egress` with `fix-non-dumpable-guard-tests`. In "Restricted sessions run the application under a confined init", the waiting guard is non-dumpable, and the "Confined supervisor" scenario adds that the application cannot list the waiting guard's descriptors or open its memory. The block starts from this wrapper's text, which already carried the reference's wording, and keeps every scenario.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (`/tmp` is `noexec`). One Claude Haiku subagent ran a prepared script with its own log: the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check, `openspec validate --specs --strict` against `main`'s warnings, the packaging dry-run at the adoption commit and the privacy check of the branch. Its report was checked against its log, and none of these checks used the container engine.

The runner modes ran serially in the main session, on the session's TCP-connected Podman 6.2.0 engine, by the method of the reference's "Release `hull-ref-20`" record:

- `--hull-build` refuses a TCP engine, so `localhost/hull-opal:latest` was built with `podman build --format docker` and the launcher's `build-inputs-hash` label `7126a9061ea7b2e30c0b92d02a24fbc5ecf0aa171e2dde47ebd4c2ae4996a604`: image `87992c444072e658ca35f8bb3174c6c885c6fffb2808d422fe65afcb1d678a99`, `arm64`. The guard toolchain `localhost/hull-opal-guard-toolchain:development` was built from `network/guard-build.Containerfile` on Alpine 3.25.1: image `4dcdcb7b36995d7e7bf69f8de738ec627599fac002081496fe102d461f7c0964`.
- A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. No other line changed.
- A sampler counted the running containers every second. No run had more than two: the runner and one test container.

**Failures not caused by the adoption.** The runner modes found three defects in this wrapper or its runtime tests. Each failure below also fails on a worktree of `main` (`554cba2`, before the adoption) with the same runtime image: the adoption changes no image input and no wrapper test. For the setup case on `main`, its proxy base `docker.io/library/python@sha256:94a8fee35252d06ab75856f15f12c7bae67b10e8a6da93c7fded82b2610926cd` was pulled first.

- `hull-opal --version` exits 1, because ACLI `1.3.42-stable` asks for Atlassian authentication ("to get started, authenticate your Atlassian account").
- The runtime image sets `HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev`, and `tests/run-runtime.sh` runs the tests in that image. `test_runtime.py` passes the variable on to the wrapper, so the engine looks for `/hull-home/.rovodev` on the host (`statfs /hull-home/.rovodev: no such file or directory`).
- `test_owned_cleanup_leaves_no_session` expects `podman ps --all` to list no container, but it lists the runner's own container.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime`, `test_unrestricted_fresh_setup_and_shell` | Failed, not caused by the adoption. Both setups and `--hull-shell` passed, then the relocated command's `--version` exited 1 on ACLI's authentication request. |
| `bash tests/run-runtime.sh --qualification`, 50 of 56 cases | Passed, none skipped: the 48 `QualificationContracts` cases, and `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`, the two `QualificationRuntime` cases the reference ran. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 22 tests, none skipped. |
| `bash tests/run-runtime.sh`, the 8 `RuntimeTests` cases of the mode | Failed, not caused by the adoption: all 8 failed. Seven stopped at `statfs /hull-home/.rovodev`, and `test_owned_cleanup_leaves_no_session` listed the runner's container. A diagnostic run added `--env HULL_OPAL_CONFIG_DIR=` to the scratch runner, and 5 cases passed. `test_unauthenticated_version_and_argument_boundaries` and `test_both_state_modes` failed on ACLI's authentication request, and `test_owned_cleanup_leaves_no_session` again listed the runner. |
| `bash tests/run-runtime.sh --network`, the 2 `NetworkRuntimeTests` cases of the mode | `test_provider_mode_without_prepared_policy_stops_before_application` and `test_undeclared_destination_has_no_unrestricted_fallback` passed. |
| Unavailable in the session | The other `--setup-runtime` case (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`) and the other six `QualificationRuntime` cases of `--qualification`. They need at least three containers at once, and the session runs at most two: the restricted setup's qualification, and the qualification peer and probe beside the runner. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-20` | Passed. |
| `git diff --check` | Passed, between `main` and the adoption commit, and on the working tree. |
| Strict validation of `adopt-hull-ref-20` | Valid, with no warnings. The archive's proposal check warned that the Why section exceeded 1000 characters, and it was shortened to 745 characters before the commit. |
| `openspec validate --specs --strict` after the archive | No errors. 27 warnings in 11 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `cc33b8e7c6889d5df94507b4cb3911d401c480cc` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision cc33b8e7c6889d5df94507b4cb3911d401c480cc`, `SOURCE_DATE_EPOCH=1797715841`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.1.0.tar.gz and hull-opal-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-20` | Passed. |

Follow-up after closure:

- Pushed on 2026-12-19 at `7080f1f`. [Hosted CI passed](https://github.com/yarilc/hull-opal/actions/runs/50550956671). The fix-wrapper-image-pin-tests change records this result.
- The three test defects were addressed and the available runner cases rerun. [Change validation](#change-fix-hull-ref-20-adoption-defects-2026-12-22).
- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-19 hull-ref-20` (pending). It runs the runner modes in full, including those unavailable here.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the proxy, engine and guard images change, then confirm restricted qualification.

## Change: allow-opal-acli-plugin-download (2026-12-18)

**Why.** An operator's first provider session in a new project on Windows failed with `Downloading new Rovo Dev version...` and `error while fetching plugin details`, after four `policy-denied` attempts to reach `acli.atlassian.com:443`. Since `hull-ref-18`, the plugin runtime lives in the executable guest cache of each project and state scope, so every new project starts with an empty cache, and the four-host policy did not admit the package host. This was the outcome of the pending `hull-ref-18` follow-up below.

**Policy.** The shipped `rovodev-account` profile and protected policy now admit exactly `as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443`, `mcp.atlassian.com:443` and `acli.atlassian.com:443`. The revision advanced to `rovodev-2026-12-18-v4`; its identity, from the shared helper `network/policy.py` (`revision()`), is `rovodev-2026-12-18-v4 0b5c9b4b95e5208acc67695fa12911535a9b23df922c6e19f38500b36b7ada21`. The previous identity `rovodev-2026-12-09-v3 df98abccc7f65cdea4cf318888e0edbf02751e5010f8519a7b79175a61da4904` matches the operator's failing session. A protected policy carried forward from the four-host or three-host release now fails validation before the application starts.

**Spike evidence.** The change's `design.md` (change `allow-opal-acli-plugin-download`, archived under `openspec/changes/archive/`) records the plugin download spike of 2026-12-18 on WSL2 x86_64 with the pinned ACLI `1.3.42-stable` (digest checked), a disposable home and a synthetic login. ACLI asked `api.atlassian.com/acli/api/v1/plugin/rovodev` for the plugin version without credentials and downloaded `rovodev.zip` (198,471,124 bytes, plugin `202612.18.1`) from `acli.atlassian.com` without credentials or redirect. No further host was needed. With the four-host policy the run reproduced the operator's error; with `acli.atlassian.com:443` admitted, the cold download took 79 s. ACLI checks for a new plugin at most about once an hour, and falls back to a cached runtime when the check or the download fails. Real-account traffic was not observed.

**Session.** Linux `x86_64` (WSL2, kernel 6.18.58.1), Python 3.11.2, rootless Podman 6.2.0 server reached over TCP (`tcp://127.0.0.1:2375`). `HULL_TEST_TMPDIR` pointed at private `0700` directories under `/hull-scratch`, the session's native executable scratch, because the workspace mount here (`9p`, `drvfs`) does not enforce file modes. A first host run of `tests.test_wrapper` with `HULL_TEST_TMPDIR` on the workspace mount failed 34 subtests and one error with `state directory must be private ... (chmod 700; use native Linux storage if permissions are not enforced)`, which is the session's storage, not this change; the same suite passed in full on `/hull-scratch`. Parallel Claude Haiku sub-agents ran seven check groups from prepared scripts, each with its own scratch directory and log, and every report was checked against its log. The Docgen unit run and the ShellCheck container shared the engine at the same time; neither failed.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_rovo_policy` | Passed: 8 tests. The five exact pairs are accepted in order; the three-host `rovodev-2026-12-09-v2` and four-host `rovodev-2026-12-09-v3` destination sets fail with `required authentication hosts`; ports 80 and 8443 fail on `api.atlassian.com` and `acli.atlassian.com`; undeclared, wildcard, IP and fallback cases are still rejected. |
| `python3 -B -m unittest tests.test_wrapper`, session host | Passed: 22 tests, none skipped. The provider cases, including the two YOLO cases that earlier sessions skipped, run here because the synthetic proxy socket binds; the stale-policy preflight rejects both the `v2` and the `v3` policy before any application container is created. |
| `python3 -B -m unittest tests.test_wrapper`, `localhost/docgen:1.0.0` | Passed: 22 tests (Python 3.12.3, as root, `--network=none`, checkout mounted read-only, `HULL_TEST_TMPDIR` on the container's root filesystem). |
| `python3 -B -m unittest tests.test_alignment` | Passed: 31 tests. |
| `python3 -B -m unittest tests.test_agent_profile` | Passed: 27 tests, none skipped (`test_protected_path_and_writable_overlap` runs on native storage). |
| `python3 -B -m unittest tests.test_reference_copy` | Passed: 5 tests; shared files stay byte-identical to `hull-ref-19`. |
| `python3 -B -m unittest tests.test_image_pins` | Passed: 2 tests; `tested.cli` still names the pinned `1.3.42-stable`. |
| `python3 -B -m unittest tests.test_network_policy` | Passed: 17 tests. |
| `python3 -B -m unittest tests.test_tls_proxy` | Passed: 13 tests. |
| `python3 -B -m unittest tests.test_setup_wrapper` | Passed: 13 tests. |
| `render_docs.py --target ../hull-opal --tag hull-ref-19 --check`, from a `git archive` of `hull-ref-19` (`7d06d4e`) | Passed. Rendering changed only `README.md` and `help/main.txt`. |
| `bash hull-opal.sh --hull-help` | Lists `rovodev-account: as.atlassian.com, api.atlassian.com, api.statsig.com, mcp.atlassian.com, acli.atlassian.com`. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash ../hull-core/tools/shellcheck.sh .` | Passed (the pinned ShellCheck image was pulled by the session engine). |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | Passed. |
| `git diff --check` | Passed. The untracked change artifacts have no trailing whitespace or CR; the first scan reported every line because its `grep -E` pattern read `\r` as a literal `r`, and a PCRE rescan found nothing. |
| `openspec validate allow-opal-acli-plugin-download --strict` | Valid. The modified requirement text is 461 characters. |
| `openspec validate --specs --strict` after the archive and sync | No errors. 27 warnings in 11 of 17 specs, the same specs and counts as on `main`, all for requirement text that already exceeded 500 characters; `rovo-dev-wrapper` passes. |
| CI-equivalent packaging dry-run on the working tree (`.github/workflows/ci.yml` steps) | Passed: `--check-version` (`hull-opal 1.1.0`), `--report-smoke` (no `release-smoke.json`, informational), `--output-dir`, `sha256sum -c SHA256SUMS`, and `--verify-archives`: `Verified hull-opal-v1.1.0.tar.gz and hull-opal-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The offline link check covers the edited guides. |

Unavailable in this session:

- `bash tests/run-runtime.sh --qualification` and `--network`, and `./hull-opal.sh --hull-qualify`: `localhost/hull-opal` is not in the engine's image store, and the only engine is the TCP service, which the wrapper refuses. Qualification of the new policy identity therefore moves to follow-up.
- Authenticated Rovo Dev use with a real account remains separately authorized operator verification.

Follow-up after closure:

- On the Windows host (smoke test passed 2026-12-18; two checks closed 2026-12-23): rerun setup from the updated checkout, so the managed installation activates `rovodev-2026-12-18-v4` and qualifies its identity. Then start a provider session in a project with an empty plugin cache, confirm that the plugin downloads into the guest cache and that `--hull-netlog` shows `acli.atlassian.com:443` allowed, and confirm that a second session reuses the cache.
  - Operator smoke test (2026-12-18, Windows Podman Machine, real account): the managed installation reported `status=locally-qualified` with `policy=rovodev-2026-12-18-v4 0b5c9b4b95e5208acc67695fa12911535a9b23df922c6e19f38500b36b7ada21`. A provider session in a project with an empty plugin cache printed `Downloading new Rovo Dev version...`, then the Rovo Dev session started and ended normally with its `--restore` hint. The sanitized egress diagnostics listed one `policy-denied` connection to `raw.githubusercontent.com:443` and the closing `transport-closed` record, and no denial for an Atlassian host. The plugin `202612.18.1` names that host in its bundled `genai_prices` package (optional price data refresh) and `git-ai` binary (self-update through `install.sh`). The caller was not identified; the destination stays denied as optional traffic, like Sentry.
  - Closed on 2026-12-23: a second session reuses the cache without a download (operator-confirmed; its `--hull-netlog` lists no `acli.atlassian.com` connection). The `acli.atlassian.com:443` line appears only with a download, which the smoke test above shows. See "Real-account checks (2026-12-23)" above.
- On WSL or the native Linux host (pending): `bash tests/run-runtime.sh --qualification` and `bash tests/run-runtime.sh --network` with the wrapper image, against the new policy identity.
- With separate operator authorization: authenticated Rovo Dev use in provider mode: passed, see "Real-account checks (2026-12-23)" above.

## Adoption of `hull-ref-19`: 2026-12-17

**Adopted.** `hull-core` tag `hull-ref-19`, commit `7d06d4ec04ba8ab26c66ad04331ae48375f28502`, from `hull-ref-18`. `tools/propagate.py` copied 10 shared files: `launcher/engine/Containerfile`, `launcher/engine/storage.conf`, `network/qualify.py`, `setup/engine.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_engine.py`, `tests/test_qualification.py`, `tests/test_setup.py` and `tests/test_toolchains.py`. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` and `docs/toolchains.md` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md` and `docs/network-contract.md` moved to `hull-ref-19`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/7d06d4ec04ba8ab26c66ad04331ae48375f28502/docs/validation.md#release-hull-ref-19-2026-12-17) holds the shared fixture unit results, Python 3.9 compilation and the packaging dry-run, and cites the macOS runtime evidence for the kernel-overlay engine. The adoption checklist used map SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`.

**Wrapper edits:**

- `docs/setup.md` carries the reference's one-time image store rebuild, after its shared-store paragraph and before "The previous release is retained.": setup checks `.images/storage/overlay/.has-mount-program`, deletes an old-format store without image toolchains after consent, and otherwise stops with the steps for macOS and Windows (recreate the machine, restore, and rebuild the local images with their kits) and for native Linux (remove, rerun setup, add again).

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`).

**Specs.** The archived change `2026-12-17-adopt-hull-ref-19` synced `session-container-engine`, `toolchain-library` and `container-setup` with `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`. It added `Engine storage on kernel overlay`, `Old-format image store is refused`, `Restore reports local images lost with the machine`, `Setup deletes an empty old-format image store` and `Setup stops on an old-format store with image toolchains`; it updated `Local images on machine hosts are documented` to the reference's final text. The modified requirements start from this wrapper's own text and carry only the reference's edits.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `fuseblk`; `/tmp` is `noexec`). One Claude Haiku sub-agent per wrapper ran the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check and strict OpenSpec validation on the uncommitted adoption, each report checked against its log; none of them used the container engine. The serial runner probes and the packaging dry-run ran in the main session, on the session's TCP-connected Podman 6.2.0 engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `default`, `--network` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-19` | Passed. |
| `git diff --check` | Passed, against `main`, on the uncommitted adoption (untracked files included) and again on the adoption commit. |
| Strict validation of `adopt-hull-ref-19` | Valid, with no warnings. |
| `openspec validate --specs --strict` after the archive | No errors. 27 warnings in 11 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. No added or modified requirement crosses the limit. |
| CI-equivalent packaging dry-run at adoption commit `8f713315d7d027161ed210d3d55af49819b9ffd4` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision 8f713315d7d027161ed210d3d55af49819b9ffd4`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.1.0.tar.gz and hull-opal-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-18 hull-ref-19` (pending). It covers the runner modes that need the wrapper's image.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, rebuild an old-format image store once as `docs/setup.md` describes, then open a Rovo Dev session with a library image and confirm that its engine runs on kernel overlay.

## Align documentation and shared OpenSpec baseline (`align-opal-docs-and-specs`, 2026-12-14)

**Scope.** Aligned `hull-opal` with the five sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) without modifying shared code, `agent/`, or the `hull-ref-17` (`6d60f4a`) manifest pin:

- Imported the 14 shared OpenSpec specifications from `hull-core@hull-ref-17` into `openspec/specs/` alongside `rovo-dev-wrapper` (15 specs total), keeping shared requirement and scenario headings aligned for future `adopt-hull-ref-N` syncs.
- Expanded `docs/setup.md` from 107 lines to the full self-contained wrapper setup guide (including local `### Dependency mirror profiles`, `## Managed installation and launch` with `hull-opal` shared-store upgrade reset checklist, `Each wrapper owns its setup image IDs.`, read-only `setup-*` tag listing, Windows/macOS sections, and Rovo Dev authentication/verification).
- Expanded `docs/network-contract.md` from 49 lines to 189 lines (portable modes, dependency mirror, project egress ACLs, traffic log, `rovodev-account` profile, and TLS/SNI limits) while preserving the 7-row parity table byte-identical to `hull-core` (`sha256: 7f1065427a2c...`).

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` (Gemini Hydrogen `flash` sub-agent) | Passed: 61 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). |
| `python3 -m unittest tests.test_image_pins tests.test_release_packaging` (Gemini Hydrogen `flash` sub-agent) | Passed: 26/26 tests (`0` failures, `0` skipped). |
| `openspec validate --specs` | Passed: 15/15 specs valid, 0 errors (pre-existing `>500`-character warnings inherited from `hull-core@hull-ref-17`). |
| `openspec validate align-opal-docs-and-specs --strict` | Valid (`skip_specs: true`, 0 errors, 0 warnings). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (exit 0). |
| `python3 -I ../hull-core/tools/render_docs.py --check --target . --tag hull-ref-17` | Passed (exit 0). |
| `propagate.py` compatibility (`migration_notes()` and `range_changes()`) | `migration_notes()` returned `[]`; `range_changes('hull-ref-16', 'hull-ref-17')` recognized `container-setup` as `in target`. |
| Parity table SHA-256 vs `hull-core/docs/network-contract.md` | Identical (`7f1065427a2c...`). |
| `git diff --check` and untouched shared/agent files | Passed; `git diff -- tests/test_reference_copy.py setup network launcher agent` empty. |
| Release packaging dry-run on working-tree export (`--source-repository yarilc/hull-opal`) | Passed (`sha256sum -c SHA256SUMS` OK; `--verify-archives` verified `hull-opal-v1.1.0.tar.gz` and `.zip`, 88 files, identical trees, manifest complete, all local doc links and anchors resolved offline, `--hull-version` and `--hull-help` passed). |

## Adoption of `hull-ref-18`: 2026-12-15

**Adopted.** `hull-core` tag `hull-ref-18`, commit `93259e4095c57536d51be6c6b385d43907f9dd48`, from `hull-ref-17`. `tools/propagate.py` copied 34 shared files and added `setup/cache.py`, `tests/test_cache.py`, `tests/fixtures/agent/help/cache.txt` and `tests/fixtures/shell-agent/help/cache.txt`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md` and `help/{main,cache}.txt` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/93259e4095c57536d51be6c6b385d43907f9dd48/docs/validation.md#release-hull-ref-18-2026-12-15) holds the shared fixture unit results, Python 3.9 compilation, PowerShell checks and the packaging dry-run. The adoption checklist used map SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`.

**Wrapper edits:**

- `agent/profile.json` moves `.local/share/acli`, the downloaded Rovo Dev plugin runtime, from `native.shared_dirs` to `native.cache_dirs` with `exec: true`; `.config/acli` stays the only private shared directory, and the profile still declares no `native.scratch_dirs` or `native.exec_tmp`. `agent/launcher.sh` mirrors it with `AGENT_SHARED_DIRS=(.config/acli)`, `AGENT_CACHE_DIRS=(.local/share/acli:exec)` and `AGENT_SCRATCH_DIRS=()`. The values match the tag's `setup/family-paths.json`.
- `agent/launcher.sh` drops its global skills hook (`rovodev_agents_dir`, `rovodev_opt_in`, `agent_validate`, `agent_mounts`) and `agent/help.txt` its two opt-in lines: the core mounts `/hull-home/.agents` `ro,nosuid,nodev` for the exact `HULL_OPAL_AGENTS_DIR=1` and lists the variable among the common variables. `docs/` and `help/main.txt` were re-rendered after these edits.
- `docs/rovo-dev.md` and `docs/setup.md` describe the plugin runtime on the executable guest cache, the upgrade from the host `~/.local/share/acli` (no longer mounted; Rovo Dev downloads the runtime again) and the core's opt-in; `docs/setup.md` carries the reference's SELinux labeling paragraph. `AGENTS.md` and `docs/network-contract.md` follow.
- `tests/test_wrapper.py` checks the profile fields, one `/hull-home/.local/share/acli` mount from the guest project cache without `noexec` in shared and isolated state, no host `~/.local/share/acli`, the help order and the core's `ro,nosuid,nodev` `.agents` mount, and points `XDG_CACHE_HOME` and `XDG_STATE_HOME` at a native temporary directory when its base lies on a host share, as the reference's `tests/test_wrapper.py` does. `tests/test_runtime.py` checks that the plugin runtime executes, lands in the project's guest cache and stays warm, and that `/hull-home` is `noexec` and not a `tmpfs`; `tests/image-smoke.sh` comments name the guest cache.

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`), and `bash -n agent/launcher.sh` passes.

**Specs.** The archived change `2026-12-15-adopt-hull-ref-18` synced `container-isolation`, `container-setup`, `dependency-mirror`, `macos-launcher`, `network-egress`, `shared-launcher` and `windows-launcher` with the reference's storage changes, updated `rovo-dev-wrapper` (`Private Rovo Dev state`, `Skills integration`, `Static rendered management help`), and added the `storage-classes` and `guest-cache-management` specs.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `virtiofs`; `/tmp` is `noexec`). Parallel Claude Haiku sub-agents ran the unit modules, each report checked against its log. `tests.test_wrapper` also ran in `localhost/docgen:1.0.0` (Python 3.12.3, as root, `--network=none`, `HULL_TEST_TMPDIR` on the container's native root filesystem). The candidate and baseline Docgen runs used the session's TCP-connected Podman 6.2.0 engine one after the other, while the host runs went on in parallel; no failure came from that sharing. The baseline is the wrapper's `main` at `hull-ref-17`, extracted with `git archive`. Static checks, the tagged render check, the serial runner probes and the packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling checks passed. The first run, on the tag's original commit `6f3611f`, failed the shared `LauncherConsistency.test_agent_part_mismatch_is_detected`, which replaced the literal `AGENT_CACHE_DIRS=()`; this triad comes from the corrected tag (see below). |
| `python3 -m unittest tests.test_wrapper`, session host | 22 tests; 1 failing method, `ProviderTests.test_account_profile_is_exact_and_carries_no_credentials`: the synthetic installation's `network/control.py` cannot bind its `AF_UNIX` socket in this session (`Operation not permitted`). The two provider YOLO cases skip for the same reason. On the `hull-ref-17` baseline 21 tests and the same method fails, for the same reason. No method fails only on the candidate. |
| `python3 -m unittest tests.test_wrapper`, Docgen | Passed: 22 tests. The baseline passed its 21 tests there too. |
| `python3 -m unittest tests.test_setup_wrapper` | Passed: 13 tests. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `default`, `--network` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-18` | Passed. |
| `git diff --check`, `bash -n` on the entry, the core and the agent part | Passed. |
| Strict validation of `adopt-hull-ref-18` | No errors and no warnings. |
| `openspec validate --specs --strict` after the archive | No errors. 27 warnings in 11 of 17 specs, all for requirement text that already exceeded 500 characters on `main`, where 11 of 15 specs had 33. Six requirements now fall under the limit (`container-isolation` "Ephemeral constrained temporary storage" and "Launch inputs on SELinux hosts", `container-setup` "Persistent non-secret managed launch preferences", `macos-launcher` "Protected managed installation in the guest" and "Workspace mapping and entry protection", `network-egress` "Single protected agent profile"), and the new `storage-classes` and `guest-cache-management` specs pass. |
| CI-equivalent packaging dry-run at adoption commit `54aa9c2381cdd516d15d1508d3675e3c1c1a8292` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision 54aa9c2381cdd516d15d1508d3675e3c1c1a8292`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.1.0.tar.gz and hull-opal-v1.1.0.zip (90 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

**Tag correction.** `hull-ref-18` moved before push from `6f3611f` to `93259e4`, whose shared `tests/test_alignment.py` replaces each whole guest directory declaration in `LauncherConsistency.test_agent_part_mismatch_is_detected`; the old case failed here because this wrapper declares `native.cache_dirs` (see the reference record). This adoption took the corrected file, and the manifest and the citations above name the new commit. Haiku sub-agents ran the triad of the four adopted wrappers at the same time, each checked against its log.

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-17 hull-ref-18` (pending). It covers the runner modes that need the wrapper's image.
- On a real host (pending): open a shared-state and an isolated-state Rovo Dev session, and confirm `/hull-cache`, `/hull-scratch`, the guest-scratch `/hull-home`, the plugin runtime downloaded again into the executable guest cache, `HULL_OPAL_AGENTS_DIR=1` and `--hull-cache list`.
  - Plugin download (failed, 2026-12-18): an operator's first provider session in a new project on Windows could not download the plugin into the guest cache, because the four-host policy denied `acli.atlassian.com:443`. Fixed by `allow-opal-acli-plugin-download` (see its record above); a provider session with the new policy is that change's follow-up. The other items stay pending.

## Adoption of `hull-ref-17`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-17`, commit `6d60f4a00e3019c4aaf42402f7404573306268f3`, from `hull-ref-16`. The copied files are `setup/setup.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/mirrors.md`, and `docs/toolchains.md` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/validation.md#release-hull-ref-17-2026-12-14) holds the shared fixture unit results, Python 3.9 compilation, and real-Podman 6.2.0 verification. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edits** in `docs/setup.md`:

- Replaced the `"Wrappers share images."` section under `## Setup images` with the short `"Each wrapper owns its setup image IDs."` note explaining per-wrapper `io.hull.product=hull-opal` image IDs with shared filesystem layers and ID-safe manual tag removal, linked to `hull-core` at `6d60f4a00e3019c4aaf42402f7404573306268f3` (`isolate-wrapper-setup-images`).
- Added `## Upgrading Hull` with a concise shared-store upgrade reset reminder naming `--hull-toolchain`, `--hull-mirror`, and `--hull-acl` while preserving credentials and persistent toolchain state, linked to `hull-core` at `6d60f4a00e3019c4aaf42402f7404573306268f3` (`document-upgrade-shared-store-reset`).

The plan's `migration:` line for `docs/setup.md` is gone (`migration_notes()` returns `[]`).

**OpenSpec.** No capability of this wrapper applies: both reference changes touch `container-setup`, which this wrapper does not have (only `rovo-dev-wrapper`). No wrapper OpenSpec change was needed.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR`. A Gemini Hydrogen (`flash`) sub-agent ran the unit triad; static checks, tagged render check, serial runner probes, and the CI-equivalent packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling check at `hull-ref-17` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-17` | Passed. |
| `git diff --check` | Passed. |
| CI-equivalent packaging dry-run at adoption commit `6911cba30c0a25a69ddf38065562f244d944e535` | Passed (`--source-repository yarilc/hull-opal`, `--source-revision 6911cba30c0a25a69ddf38065562f244d944e535`, `sha256sum -c SHA256SUMS` OK). `Verified hull-opal-v1.1.0.tar.gz and hull-opal-v1.1.0.zip (88 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-16 hull-ref-17` (pending).
- After rerunning `--hull-advanced-setup` on a real host alongside another adopted wrapper (pending): confirm distinct `io.hull.product=hull-opal` image IDs and matching wrapper tags in `podman ps`.

## Adoption of `hull-ref-16`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-16`, commit `86ad198e8a977bd05f23b7e760fb37a5a2cbcad1`, from `hull-ref-15`. The copied files are `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `setup/setup.py`, `tests/test_release_packaging.py`, `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/86ad198e8a977bd05f23b7e760fb37a5a2cbcad1/docs/validation.md#release-hull-ref-16-2026-12-14) holds the results of the shared tests that use the fixture profiles. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edit.** `docs/setup.md` gains a "Setup images" section that starts with "Wrappers share images.". It explains the shared proxy, engine and toolchain images, the record by ID, and why `podman ps` can show another wrapper's tag. It gives the removal rule in one sentence and links to the reference's "Managed installation and launch" section at the tagged commit, which holds the read-only listing commands. The plan's `migration:` line for `docs/setup.md` is gone.

**OpenSpec.** No capability of this wrapper applies: the reference changes touch `container-setup` and `shared-launcher`, which this wrapper does not have. No OpenSpec change was needed.

**Session.** Linux `aarch64`, Python 3.11.2, workspace-mounted test storage. Two Haiku sub-agents ran prepared scripts, and each report was checked against its log:

- one ran the unit triad, `legacy-names.py`, the render check and `git diff --check`;
- the other ran the runner modes and the PowerShell check serially, on the shared session engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, one skipped. The skipped test is `test_protected_path_and_writable_overlap`, which needs `HULL_TEST_STATE_ROOT`. The sibling check at `hull-ref-16` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-opal:latest` is absent and the localhost registry refused the connection. |
| Reference renderer, `--check --target ../hull-opal --tag hull-ref-16` | Passed. |
| `git diff --check` | Passed. |
| `bash ../hull-core/tools/powershell.sh .` | Passed. PSScriptAnalyzer 1.25.0, from the registered `powershell` toolchain image, reported nothing, and the 78 shim cases passed. |
| CI-equivalent packaging dry-run at the adoption commit `0fa52e44907e9f3dd45a56dc9827ad73590e8401` | Passed. Both archives were built with `--source-repository yarilc/hull-opal` and `--source-revision` set to the adoption commit, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` found 88 files in identical trees with a complete manifest, and `--hull-version` and `--hull-help` passed. |

Follow-up after closure:

- On WSL or the native Linux host, from hull-core: `bash tools/adoption-run.sh ../hull-opal hull-ref-15 hull-ref-16` (pending).
- After setup runs again from this checkout (pending):
  - check that the recorded proxy and toolchain images carry the new release's `setup-<release>` tag;
  - check that the guide's listing prints no tag that a `setup.json` names or records.

## Node.js 22.24.0 runtime base (2026-12-10)

The root `Containerfile` pins the multi-platform index `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`. The Docker Registry configs for `linux/amd64` and `linux/arm64` both report Node.js 22.24.0.

The credential-free `python3 -B -m unittest tests.test_image_pins tests.test_alignment tests.test_reference_copy` run passed **37 tests**. The shared base digest was the only change in the root recipe.

The synthetic stale-image case `test_image_freshness_and_build_arguments` passed with a private executable fixture directory on the workspace mount. It verifies stale-image rejection and the maintenance build arguments.

The Linux arm64 session exposes its rootless Podman service over TCP. `HULL_OPAL_NETWORK=unrestricted HULL_OPAL_MAINTENANCE=1 ./hull-opal.sh --hull-build` exited before the pull because the launcher requires local Podman or a same-host Unix socket. The local engine probe also lacked subordinate UID/GID mappings and writable CNI configuration. On a supported host, repeat the maintenance rebuild and verify `node --version` reports `v22.24.0`, then run `bash tests/run-runtime.sh` (including image smoke) and `bash tests/run-runtime.sh --qualification` for the supported restricted modes.

## Adoption of `hull-ref-15` (2026-12-10)

Adopted `hull-core` commit `c16ab0d4b013739314ed63e83b72dedc8f7f7211` from `hull-ref-14`.
The copied files are `.github/scripts/package_release.py`, `setup/netlog.py`,
`tests/test_netlog.py` and `tests/test_release_packaging.py`. The manifest checks
all shared files against the reference. The
[reference validation](https://github.com/yarilc/hull-core/blob/c16ab0d4b013739314ed63e83b72dedc8f7f7211/docs/validation.md#release-hull-ref-15-2026-12-10)
holds the results for shared tests and both fixes. The adoption checklist used
map SHA-256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

The working session used Python 3.11.2 and executable workspace-mounted test
storage. The runtime modes ran serially through the session's Podman setup.
The Rovo Dev, setup and network guides link to the local validation and wrapper spec, the mirror profile heading and the shared Core specs at the reference commit.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed, 61 cases with one skip. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer with `--check --target ../hull-opal --tag hull-ref-15` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `125`) because `localhost/hull-opal:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --qualification` | Unavailable (exit `125`) because `localhost/hull-opal:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `125`) because `localhost/hull-opal:latest` was absent and the localhost registry refused the connection. |
| `bash tests/run-runtime.sh --network` | Unavailable (exit `125`) because `localhost/hull-opal:latest` was absent and the localhost registry refused the connection. |

Follow-up after closure:

- Run `bash tools/adoption-run.sh ../hull-opal hull-ref-14 hull-ref-15` from the reference checkout on native Linux or WSL with the prepared images and supported rootless Podman service.

## Fix Opal release packaging (2026-12-10)

Change `fix-opal-release-packaging` added the root `CHANGELOG.md` for the
`v1.0.0` release: English, UTF-8, LF endings, Keep a Changelog format, a
nonempty `## [1.0.0]` section describing the shipped Opal features, and no
release date yet (it is unknown). Commands ran from the checkout at `49062b3`
with `VERSION` `1.0.0`.

| Check | Result |
| --- | --- |
| `python3 -I -B .github/scripts/package_release.py --check-tag v1.0.0` | exit 0, printed `hull-opal v1.0.0`. |
| `python3 -I -B .github/scripts/package_release.py --extract-notes 1.0.0` | exit 0; output contains the intended `### Added` and `### Changed` Opal notes plus the `### Pinned runtime components` section (base image and `ACLI_VERSION=1.3.42-stable`). |
| Release packaging dry-run reproducing `.github/workflows/ci.yml`: `export SOURCE_DATE_EPOCH; SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)` (`1796897372`), then `python3 -I -B .github/scripts/package_release.py --output-dir <private directory>` | exit 0; packaged `hull-opal-v1.0.0.tar.gz` and `hull-opal-v1.0.0.zip` under `.test-state/opal-release-dryrun-TQHSGF`. |
| `(cd <output directory> && sha256sum -c SHA256SUMS)` | Both archives `OK`: tarball `72c644e7c292357906fa4d10b97e297390d1c29e68d2be6f0d789d0669ae2204`, zip `a869228ce1647ab9b031c5c58af7cd14c8d69e4528f227c716d3a6d6b664e335`. |
| Archive content | Both archives contain `hull-opal-v1.0.0/CHANGELOG.md`; its bytes match the root file (SHA-256 `4cea73bcf964c3282093fe94a4f9b0e3975464ca5dbfd931e956317861d99b40`). |
| `HULL_TEST_TMPDIR=<private directory> python3 -B -m unittest tests.test_release_packaging -v` | 3/3 passed: deterministic LF-clean filtered archives, note extraction with pinned components, and CLI rejection of mismatches, CRLF and a missing changelog. |
| `git diff --check` | exit 0, no whitespace errors. |

After correcting the changelog to identify `provider` as the default network
mode, the local dry-run and tagged packaging on the working tree at `69d2ce2`
used `SOURCE_DATE_EPOCH=1796901343` and produced matching `SHA256SUMS`. Both
archive formats contained the corrected changelog byte for byte. Tag validation
and release-note extraction passed, and all eight packaging and reference-copy
unit tests passed.

Unavailable in this session, kept as follow-up:

- The GitHub-hosted `verify` job and the real `Release packaging dry-run`
  step on GitHub Actions for the candidate commit: no candidate commit has been
  published and no GitHub CLI is available here. After publication, confirm
  that the step passes for the exact release-candidate commit before pushing
  `v1.0.0` (see the workflow follow-up in the change's `tasks.md`).
- A private temporary directory under `/tmp/opencode` was not writable
  (root-owned in this session), so the dry-run used the private workspace
  directory `.test-state/` recommended by the repository guidelines.

## Host unit test fixture corrections (2026-12-10)

Change `fix-opal-slate-host-unit-tests` corrected two wrapper-owned test
fixtures after `hull-ref-14`: the synthetic `FAKE_PLATFORM.arch` now follows
`os.uname().machine`, so a provider session admits the native architecture
instead of a fixed `aarch64`, and each provider YOLO case probes Unix socket
support inside its own test after setup. Each probe binds through
`/proc/self/fd` in a unique temporary directory under the fixture's test
storage and removes that directory after closing the socket and descriptor.
No shared file, provider policy, credential fixture or launcher behavior
changed. The first YOLO case also now requests a bare session explicitly:
its `-p test` default did not match the asserted `rovodev run --yolo` form,
a mismatch that the hosted architecture gate and the local socket restriction
had both masked. The bare-session assertion itself is unchanged.

Commands ran from the checkout root with `HULL_TEST_TMPDIR` pointed at a
private directory on the workspace mount:

| Environment | Command | Result |
| --- | --- | --- |
| Session host: Linux `aarch64`, Python 3.11.2, remote TCP Podman context only, `AF_UNIX` bind through `/proc/self/fd` denied | `python3 -B -m unittest discover -s tests -p test_wrapper.py -v` | 21 tests: account case failed with `PermissionError: [Errno 1] Operation not permitted` on the synthetic bind; both YOLO cases skipped by the in-test probe. Environment limit, not a regression. |
| Disposable `localhost/al2023-systemd:1.0.0` container on the same `aarch64` engine, `--network=none`, private workspace mount, Python 3.9.25, Unix socket binds succeed | `python3 -B -m unittest discover -s tests -p test_wrapper.py -v`, run 1 and run 2 from the same directory | Both runs 21/21 OK. `test_account_profile_is_exact_and_carries_no_credentials` passed with the existing credential-free fixture; `test_provider_yolo_flag_follows_the_run_subcommand` and `test_provider_yolo_does_not_change_hardening_or_policy` both executed and passed in both runs. No `probe.sock` or `proxy.sock` remained in the checkout. |

The container is Linux `aarch64`, so it supplies socket-capable evidence but
not an x64 architecture measurement. The fix is architecture-independent: the
fixture reports the architecture of the host that runs it.

Pending evidence, kept separate from the results above:

- rerun the module twice on a native socket-capable x64 Linux host to confirm
  the same account and both YOLO outcomes at `x86_64`;
- the `verify` job for the candidate commit, once publication makes that commit
  available on GitHub: confirm both provider YOLO cases are exercised and that
  the release packaging dry-run passes.

Integration checks in this checkout: `git diff --check` exited 0, and
`python3 -B -m unittest discover -s tests -p test_reference_copy.py -v` passed
5/5, including `test_sibling_checkout_at_the_reference_tag_matches`, which
compared the shared files with the sibling `hull-core` tree. The manifest still
selects `hull-ref-14` at `c0888449eae94fa1eeb156a25b47fef3805bf1b2`; no shared
file was edited.

Hosted verification is pending: no candidate commit has been published yet
(the fixes are uncommitted on the `hull-ref-14` baseline), and no GitHub CLI is
available in this session. The `verify` job links and outcomes for the exact
candidate commits will be added here once publication makes those runs
available.

## Adoption of `hull-ref-14`: 2026-12-10

Copied from `hull-core` tag `hull-ref-14` (commit `c088844`): `.github/workflows/ci.yml`.
The `tests/test_reference_copy.py` manifest moved to the tag (`checklist map: tools/test-areas.json sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`).

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests (60 passed, 1 skipped, 0 failed). The reference-copy suite passed 5/5, including `test_sibling_checkout_at_the_reference_tag_matches`, which reads the tagged tree from `hull-core`. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-13 hull-ref-14`: pending

## Environment used for this change

- Date: 2026-12-09.
- Host architecture: Linux `aarch64` (ARM64), rootless user `core`.
- Podman: the session exposes a same-host remote API over `tcp://127.0.0.1:2375`.
  The wrapper deliberately refuses TCP/SSH contexts, so wrapper-driven builds
  and sessions are unavailable in this session. A local rootless service is also
  unusable: without subuid ranges it falls back to a single mapping and then
  fails to create `/libpod_rootless_lock_501` on the read-only root filesystem.
- ShellCheck 0.11.0: pinned container image
  `docker.io/koalaman/shellcheck@sha256:b9389b73c8f26f710a7171cb7d8848a34a9c1e07a7865e727c9ec4ce99f9a83f`.
- Python 3.11.2, Bash 5, GNU coreutils, `curl`, `jq`, `git`.

A check that this session cannot run is recorded here as unavailable, with its
reason, and moves to follow-up. No unavailable check blocks closure.

## Spike evidence

The credential-free spike was run in this session with
`bash tools/spike-rovo-dev.sh --report-dir <private> --observe-startup --timeout 15`.
It observed `acli version 1.3.42-stable`, the `.config/acli` state files, no
leftover processes or listeners from bounded startup, and exactly one CONNECT
authority, `as.atlassian.com:443`. Results are recorded in the change's
`design.md`. This one-host observation is historical evidence from the original
spike, not the shipped three-host allowlist. Authenticated login, authenticated
destinations and Rovo Dev state were not probed; they remain separately
authorized operator checks.

## Runtime image

Built directly with the available remote engine because the wrapper cannot use
a TCP context in this session:

```bash
podman build --platform linux/arm64 -f Containerfile -t localhost/hull-opal:test .
```

Result: passed; image `0601bec17bc54d3afd91649eb95c8a116ca6a0dcfed86dff9c403a1869796e44`.
The build selected the ARM64 artifact by `TARGETARCH`, verified its recorded
SHA-256, installed it as `/usr/local/bin/acli`, and printed
`acli version 1.3.42-stable` during the build.

Image smoke checks ran in the built image with the shared isolation profile
(read-only root, dropped capabilities, no-new-privileges, `noexec` `/tmp`,
`/run`, `/var/tmp` and ephemeral home, non-root user):

```bash
podman run --rm --network=none --read-only --cap-drop=all \
  --security-opt=no-new-privileges --user 1000:1000 \
  --tmpfs /tmp:rw,nosuid,nodev,noexec,size=512m,mode=1777 \
  --tmpfs /run:rw,nosuid,nodev,noexec,size=32m \
  --tmpfs /var/tmp:rw,nosuid,nodev,noexec,size=512m,mode=1777 \
  --tmpfs /hull-home:rw,nosuid,nodev,noexec,size=512m,mode=1777 \
  --env HOME=/hull-home --env HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev \
  --env EDITOR=nano --env VISUAL=nano \
  --volume "$PWD/tests/image-smoke.sh:/smoke.sh:ro" \
  --entrypoint bash localhost/hull-opal:test /smoke.sh
```

Result: passed. It verified native binary architecture (`aarch64`), static
linkage (no extra runtime libraries), `acli --version`, root help, Rovo Dev
login help, required tools, private configuration path, shared noexec temporary
storage, and verified-HTTPS Debian sources. The AMD64 artifact checksum was
recorded in the `Containerfile` but was not built in this ARM64-only session.

Wrapper-driven `--hull-build`, shell-mode and restricted-mode runs are
unavailable here for the Podman-context reason above.

## Host test results (2026-12-09)

All commands ran from the checkout root with `HULL_TEST_TMPDIR` pointed at the
workspace-mounted `.test-state` directory. Independent checks ran in parallel
runners: one for lint/documentation/validation, one for the unit suites. The
ShellCheck, PowerShell and image checks shared the session's single remote
Podman service; a failure in one would be rerun alone before being recorded.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p test_spike_rovo_dev.py` | passed (9 tests) |
| `python3 -B -m unittest discover -s tests -p test_wrapper.py` | passed (11 tests) |
| `python3 -B -m unittest discover -s tests -p test_agent_profile.py` | passed (26 tests, 1 environment skip) |
| `python3 -B -m unittest discover -s tests -p test_alignment.py` | passed (21 tests) |
| `python3 -B -m unittest discover -s tests -p test_reference_copy.py` | passed (5 tests, byte identity with `hull-ref-12`) |
| `python3 -B -m unittest discover -s tests -p test_image_pins.py` | passed (2 tests) |
| `python3 -B -m unittest discover -s tests -p test_rovo_policy.py` | passed (4 tests) |
| `python3 -B -m unittest discover -s tests -p test_setup_wrapper.py` | passed (11 tests) |
| `bash -n` on all `*.sh` files | passed |
| ShellCheck 0.11.0 (`--severity=warning`) on all `*.sh` files | passed |
| `python3 -I tools/render_docs.py --target . --templates ../hull-core --tag hull-ref-12 --check` | passed |
| `openspec validate add-rovo-dev-wrapper --strict` | passed; the change is valid |
| `git diff --check` | passed (the checkout files are untracked, so this only confirms no tracked whitespace errors) |
| `bash <workspace>/hull-core/tools/powershell.sh .` | unavailable: the pinned PowerShell image is AMD64-only and QEMU aborts with `System.AccessViolationException` while importing PSScriptAnalyzer on this ARM64 host; no code failure |

The checkout's own test modules (spike, wrapper, policy, image pins, setup
wrapper, alignment/profile/reference checks, opt-in runtime modules) all pass
when run individually: 96 tests, 0 failures, 0 errors, 8 skips (the runtime
modules skip without `HULL_RUNTIME_TESTS=1`).

A broad `unittest discover -p 'test_*.py'` also runs the reference fixture
suites that use synthetic AMD64/SELinux/engine models. In this session it
reported `Ran 740 tests`, with 46 failures and 13 errors using a workspace
`HULL_TEST_TMPDIR`, and 42 failures and 8 errors after moving the temporary
directory outside the wrapper root and supplying an ARM64 fixture platform.
The remaining failures are environment-driven: the fake engine model expects
AMD64 or delegated `pids` cgroup controls, SELinux labeling and `mkfifo` are
unavailable on the read-only host paths, and several fixture images declare no
verified ARM64 variant. None is in a `hull-opal`-owned module; they move to
follow-up on a supported native Linux/WSL host instead of being recorded as
wrapper regressions.

Setup coverage proved the guided questionnaire records `network=provider`,
`auth=account`, the `hull-opal auth login` next action (which resolves to
`acli rovodev auth login`), private isolated state,
the exact `rovodev-account` provider profile and no approval bypass.

## Change: clean-image-home-for-acli-config (2026-12-09)

`Containerfile` now recreates `/hull-home` empty with mode `1777` at the end of
both build-time layers that run tools with `HOME=/hull-home`: the pinned ACLI
install and verification layer and the pinned `npm install` layer. The change
adds regression assertions to `tests/image-smoke.sh` and
`tests/test_runtime.py` for shared-state `.config/acli` traversal/writability
and the absence of `/hull-home/.npm`.

Checks ran from the checkout root with
`HULL_TEST_TMPDIR="$PWD/.test-state"`:

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p 'test_image_pins.py' -v` | passed (2 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_alignment.py' -v` | passed (21 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_reference_copy.py' -v` | passed (5 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_agent_profile.py' -v` | passed (26 tests, 1 environment skip) |
| `python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v` | 10 passed, 1 environment failure (details below) |
| `python3 -B -m unittest discover -s tests -p 'test_runtime.py' -v` | skipped (6 tests, `HULL_RUNTIME_TESTS` unset) |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | passed |
| `bash -n tests/image-smoke.sh` | passed |
| `python3 -B -m py_compile tests/test_runtime.py` | passed |
| `git diff --check` | passed |

`tests/test_wrapper.py::ProviderTests::test_account_profile_is_exact_and_carries_no_credentials`
fails in this session with `PermissionError: [Errno 1] Operation not permitted`
when the synthetic provider installation binds a Unix socket through
`/proc/self/fd/<fd>/proxy.sock`. The failure is in the shared synthetic network
control helper copied unchanged from `hull-core`; it reproduces with the
temporary directory outside this checkout, and provider-mode cases also fail
on the untouched `hull-slate` checkout here. It is an environment limitation,
not a regression from this change. The other ten `test_wrapper.py` cases pass.

Unavailable in this session:

- `bash ../hull-core/tools/shellcheck.sh .` — no local `shellcheck` binary,
  and the pinned image `docker.io/koalaman/shellcheck@sha256:b9389b73c8f26f710a7171cb7d8848a34a9c1e07a7865e727c9ec4ce99f9a83f`
  cannot be pulled: `lookup registry-1.docker.io: Temporary failure in name
  resolution`. (The task text's `../../hull-core` path is wrong from the
  checkout root; the correct path is `../hull-core/tools/shellcheck.sh`.)
- Rebuilding `localhost/hull-opal:latest` — the only Podman context is
  `tcp://127.0.0.1:2375`, which the wrapper refuses with `hull-opal: remote
  TCP/SSH Podman contexts are not supported; use a local Unix socket`; no
  `hull-opal` image is cached locally and the build inputs need network
  fetches.
- `HULL_RUNTIME_TESTS=1 python3 -B -m unittest discover -s tests -p
  'test_runtime.py' -v` — all six cases, including the five that predate this
  change, stop with the same TCP-context refusal. The new shared-state
  assertions in `tests/image-smoke.sh` and `tests/test_runtime.py` are
  therefore added but could not be exercised against a real session here.
- Windows PowerShell checks remain unavailable as recorded above.

## Change: persist-acli-plugin-data (2026-12-09)

`agent/profile.json` (`native.shared_dirs`) and `agent/launcher.sh`
(`AGENT_SHARED_DIRS`) now declare `.local/share/acli` alongside `.config/acli`,
keeping `private_shared_dirs: true` / `AGENT_PRIVATE_SHARED_DIRS=1` and
`AGENT_EXEC_TMP=0`. The wrapper therefore mounts the caller-owned private
plugin runtime read/write and exec-capable at `/hull-home/.local/share/acli`,
while `/tmp` and the ephemeral `/hull-home` tmpfs stay `noexec`. Wrapper
documentation and rendered family docs were updated, and regression checks
were added to `tests/test_wrapper.py`, `tests/image-smoke.sh` and
`tests/test_runtime.py`.

Checks ran from the checkout root with `HULL_TEST_TMPDIR="$PWD/.test-state"`.
Independent unit and static checks ran in parallel sub-agents:

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v` | 10 passed, 1 environment failure (details below) |
| `python3 -B -m unittest discover -s tests -p 'test_alignment.py' -v` | passed (21 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_agent_profile.py' -v` | passed (26 tests, 1 environment skip) |
| `python3 -B -m unittest discover -s tests -p 'test_image_pins.py' -v` | passed (2 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_reference_copy.py' -v` | passed (5 tests) |
| `python3 -I ../hull-core/tools/render_docs.py --target . --templates ../hull-core --tag hull-ref-12 --check` | passed |
| `openspec validate persist-acli-plugin-data --strict` | passed; the change is valid |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | passed |
| `bash -n tests/image-smoke.sh` | passed |
| `python3 -B -m py_compile tests/test_runtime.py` | passed |
| `git diff --check` | passed |

Both new `test_wrapper.py` assertions pass: `--hull-help` creates no
`.local/share/acli`, and the profile's shared-directory list is
`['.config/acli', '.local/share/acli']`. The one `test_wrapper.py` failure is
the same environment limitation recorded for the previous change in this
checkout: `ProviderTests::test_account_profile_is_exact_and_carries_no_credentials`
synthetic bind of `/proc/self/fd/<fd>/proxy.sock` raises `PermissionError:
[Errno 1] Operation not permitted`. The `test_agent_profile.py` skip requires
`HULL_TEST_STATE_ROOT` with native protected ancestors.

Re-rendering with `hull-core/tools/render_docs.py` updated `docs/security.md`
for the new shared directory and also picked up unrelated upstream template
drift in `docs/toolchains.md` (the `powershell-toolchain` entry and "eleven"
instead of "ten" repositories). No shared file was edited.

Unavailable in this session:

- `bash ../hull-core/tools/shellcheck.sh .` — no local `shellcheck` binary and
  the pinned image cannot be pulled: `lookup registry-1.docker.io: Temporary
  failure in name resolution` (exit 125).
- `HULL_RUNTIME_TESTS=1 python3 -B -m unittest discover -s tests -p
  'test_runtime.py' -v` — all seven cases, including the six that predate the
  new plugin-storage case, stop with `hull-opal: remote TCP/SSH Podman contexts
  are not supported; use a local Unix socket`. The new shared-state assertions
  in `tests/image-smoke.sh` and `tests/test_runtime.py` were added but could
  not be exercised against a real session here.
- Re-running `tests/image-smoke.sh` in the built image — the only Podman
  context is the TCP service the wrapper refuses, and no image is cached
  locally.
- Windows PowerShell 5.1 checks remain unavailable as recorded above
  (AMD64-only pinned image under QEMU on this ARM64 host).
- Authenticated plugin download, real account login and Rovo Dev requests are
  separately authorized operator checks and never enter synthetic tests.

The end-to-end check that the plugin runtime downloads once into
`~/.local/share/acli` (or `<host_root>/shared/.local/share/acli` on Podman
Machine hosts) and is reused across sessions moves to follow-up after closure.

## Change: allow-opal-provider-endpoints (2026-12-09)

The shipped `rovodev-account` profile and protected policy now admit exactly
`as.atlassian.com:443`, `api.atlassian.com:443` and `api.statsig.com:443`. The
policy revision advanced to `rovodev-2026-12-09-v2`; its identity is
`rovodev-2026-12-09-v2 c6c8fbb869b87fc74273cbce8ae218d611c4c5c32be4b10f53cbc6426c1e4b28`.
The one-host spike observation above remains historical evidence, not the
shipped allowlist.

Checks ran from the checkout root with `HULL_TEST_TMPDIR="$PWD/.test-state"`.
Independent groups ran in parallel sub-agents: shared policy/TLS/reference
checks, wrapper-owned suites, and static/qualification checks.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p 'test_network_policy.py' -v` | passed (16 tests, 1 environment skip for native protected ancestors) |
| `python3 -B -m unittest discover -s tests -p 'test_tls_client_hello.py' -v` | passed (11 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_tls_proxy.py' -v` | passed (12 tests, including the real OpenSSL retry binding case) |
| `python3 -B -m unittest discover -s tests -p 'test_reference_copy.py' -v` | passed (5 tests, byte identity with `hull-ref-12`) |
| `python3 -B -m unittest discover -s tests -p 'test_rovo_policy.py' -v` | passed (7 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v` | 11 passed, 1 environment failure (details below) |
| `python3 -B -m unittest discover -s tests -p 'test_alignment.py' -v` | passed (21 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_agent_profile.py' -v` | passed (26 tests, 1 environment skip) |
| `python3 -B -m unittest discover -s tests -p 'test_setup_wrapper.py' -v` | passed (11 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_image_pins.py' -v` | passed (2 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_spike_rovo_dev.py' -v` | passed (9 tests) |
| `python3 -I ../hull-core/tools/render_docs.py --target . --templates ../hull-core --tag hull-ref-12 --check` | passed |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | passed |
| `git diff --check` | passed |
| `openspec validate allow-opal-provider-endpoints --strict` | passed; the change is valid |

The new wrapper-owned cases cover the accepted three host and port pairs,
rejection of an undeclared hostname and of a non-443 port, and rejection of the
old one-host policy before any application container is created. The shared
synthetic control helper only records arguments, so the last case installs a
policy-checking variant in the disposable synthetic installation; it applies the
copied host-side validator to the selected policy.

Unavailable in this session:

- `bash ../hull-core/tools/shellcheck.sh .` — exit 125: `lookup registry-1.docker.io: Temporary failure in name resolution` while pulling the pinned
  `docker.io/koalaman/shellcheck@sha256:b9389b73c8f26f710a7171cb7d8848a34a9c1e07a7865e727c9ec4ce99f9a83f`
  image; no local `shellcheck` binary.
- `tests/run-runtime.sh --qualification` and `./hull-opal.sh --hull-qualify` —
  the only engine is the remote TCP context `tcp://127.0.0.1:2375`, which the
  wrapper refuses (`remote TCP/SSH Podman contexts are not supported; use a
  local Unix socket`). No local rootless Unix socket exists; attempting
  `podman --url unix:///run/user/1000/podman/podman.sock info` failed with
  `dial unix ... socket: operation not permitted`. The installed release could
  therefore not be checked here for selection of the bundled policy with the
  new identity or for a passing credential-free qualification. No container,
  volume or listener was left behind.
- `test_wrapper.py::ProviderTests::test_account_profile_is_exact_and_carries_no_credentials`
  fails with `PermissionError: [Errno 1] Operation not permitted` when the
  shared synthetic control helper binds `/proc/self/fd/<fd>/proxy.sock`. It is
  the same environment limitation recorded for the two earlier changes in this
  checkout, not a regression from the three-host policy. The two other
  provider cases pass.
- Authenticated endpoint checks for `api.atlassian.com:443` and
  `api.statsig.com:443` remain separately authorized operator verification.

Qualification of the new policy identity and authenticated checks move to
"Follow-up after closure" on a supported rootless Podman host.

## Change: allow-opal-atlassian-mcp-endpoint (2026-12-09)

The shipped `rovodev-account` profile and protected policy now admit exactly
`as.atlassian.com:443`, `api.atlassian.com:443`, `api.statsig.com:443` and
`mcp.atlassian.com:443`. The policy revision advanced to `rovodev-2026-12-09-v3`;
its identity is
`rovodev-2026-12-09-v3 df98abccc7f65cdea4cf318888e0edbf02751e5010f8519a7b79175a61da4904`.
The one-host spike observation and the earlier three-host entry above remain
historical records, not the shipped allowlist. A protected policy carried forward
from the three-host release now fails validation before the application starts.

Checks ran from the checkout root with `HULL_TEST_TMPDIR` pointed at private
subdirectories of `.test-state`. Independent groups ran in parallel sub-agents:
wrapper-owned suites and rendering, shared policy/TLS/reference checks, and
static/validation checks.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p 'test_rovo_policy.py' -v` | passed (7 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v` | 11 passed, 1 environment failure (details below) |
| `python3 -B -m unittest discover -s tests -p 'test_alignment.py' -v` | passed (21 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_network_policy.py' -v` | passed (16 tests, 1 environment skip for native protected ancestors) |
| `python3 -B -m unittest discover -s tests -p 'test_tls_client_hello.py' -v` | passed (11 tests) |
| `python3 -B -m unittest discover -s tests -p 'test_tls_proxy.py' -v` | passed (12 tests, including the real OpenSSL retry binding case) |
| `python3 -B -m unittest discover -s tests -p 'test_reference_copy.py' -v` | passed (5 tests, byte identity with `hull-ref-12`) |
| `python3 -B -m py_compile tests/test_rovo_policy.py tests/test_wrapper.py` | passed |
| `/bin/bash hull-opal.sh --hull-help` reports all four hosts | passed: `  rovodev-account: as.atlassian.com, api.atlassian.com, api.statsig.com, mcp.atlassian.com` |
| `python3 -I ../hull-core/tools/render_docs.py --target . --templates ../hull-core --tag hull-ref-12 --check` | passed |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | passed |
| `git diff --check` | passed |
| `openspec validate allow-opal-atlassian-mcp-endpoint --strict` | passed; the change is valid |

The wrapper-owned cases accept the four exact host and port pairs and reject the
former three-host policy, an undeclared host and a non-443 port. The stale-policy
fixture is applied through a policy-checking variant of the disposable synthetic
installation's control helper, so the wrapper's real preflight gate is exercised
before any application container is created.

Unavailable in this session:

- `tests/run-runtime.sh --qualification` and `./hull-opal.sh --hull-qualify` —
  the only reachable engine is the remote TCP context `tcp://127.0.0.1:2375`
  (`serviceIsRemote: true`), which the wrapper refuses; the shared platform gate
  requires a verified same-host Unix rootless service. The local endpoint
  `unix:///run/user/501/podman/podman.sock` does not exist and fails with
  `dial unix ... socket: operation not permitted`; no other local Podman socket
  is present. The installed release could therefore not be checked here for
  selection of the bundled policy with the new identity or for a passing
  credential-free qualification. No container, volume or listener was left
  behind.
- `test_wrapper.py::ProviderTests::test_account_profile_is_exact_and_carries_no_credentials`
  fails with `PermissionError: [Errno 1] Operation not permitted` when the shared
  synthetic control helper binds `/proc/self/fd/<fd>/proxy.sock`. It is the same
  environment limitation recorded for the earlier changes in this checkout, not
  a regression from the four-host policy; the other eleven wrapper cases pass.
- Authenticated checks for `mcp.atlassian.com:443` remain separately authorized
  operator verification.

Qualification of the new policy identity and authenticated checks move to
"Follow-up after closure" on a supported rootless Podman host.

## Change: enable-opal-yolo-mode (2026-12-09)

Opal now declares `HULL_OPAL_YOLO` through the shared profile field
`native.approval_bypass_env`. The shared core validates the boolean before any
engine query, setup saves the preference, and the managed launch environment
lets a caller override the saved value. Opal's approval hook selects `--yolo`
only for a bare session or an explicit leading `run`; its command hook supplies
the `rovodev run` prefix and consumes that `run`, so the native flag lands
before the forwarded arguments. Other native commands, shell mode and the
qualification probe keep their existing dispatch.

### Version evidence

The operator's `acli rovodev run --help` identifies `--disable-permission-checks`
and `--yolo` as aliases and describes their scope; the transcript and its source
are recorded in the change's `design.md`. The pinned CLI in this checkout is
`1.3.42-stable` (`ACLI_VERSION` in `Containerfile`, matching `tested.cli` in
`agent/policies/default.json`), the version observed by the credential-free
spike and by the image build recorded above. No new authenticated probe was run:
the flag's behavior was established from the operator help transcript and
verified through generated arguments only. Authenticated confirmation of Rovo
Dev tool permissions remains separately authorized operator verification.

### Checks run in this session

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s tests -p test_wrapper.py` | 21 tests: the new and existing unrestricted YOLO, dispatch, help and hardening cases pass; 1 pre-existing provider case (`test_account_profile_is_exact_and_carries_no_credentials`) still fails on the `/proc/self/fd` socket bind; 2 provider-only YOLO cases skip for that reason |
| `python3 -B -m unittest discover -s tests -p test_setup_wrapper.py` | passed (13 tests): basic setup saves `yolo=true`, advanced setup saves either choice, a saved `false` loads, and caller values including an explicit empty override win |
| `python3 -B -m unittest discover -s tests -p test_alignment.py` | passed (30 tests); profile and launcher declarations agree |
| `python3 -B -m unittest discover -s tests -p test_agent_profile.py` | passed (26 tests, 1 environment skip) |
| `python3 -B -m unittest discover -s tests -p test_reference_copy.py` | passed (5 tests, byte identity with the adopted shared files) |
| `python3 -B -m unittest discover -s tests -p test_image_pins.py` | passed (2 tests) |
| `python3 -B -m unittest discover -s tests -p test_rovo_policy.py` | passed (7 tests) |
| `python3 -B -m unittest discover -s tests -p test_spike_rovo_dev.py` | passed (9 tests) |
| `python3 -I ../hull-core/tools/render_docs.py --target . --templates ../hull-core --tag hull-ref-13 --check` | passed; the new help and notes were rendered through the reference templates |
| `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh` | passed |
| `git diff --check` | passed |
| `openspec validate enable-opal-yolo-mode --strict` | passed |
| ShellCheck 0.11.0 (`bash ../hull-core/tools/shellcheck.sh .`) | unavailable: pulling the pinned image failed on DNS resolution of `registry-1.docker.io`; no local fallback was used |

The argument checks cover case-insensitive `1/true/yes` and `0/false/no` plus
an empty value, spaced and empty arguments after an explicit `run`, argument
separators, manually supplied `--yolo` and `--disable-permission-checks`, an
invalid value refused before the engine, unchanged `auth login`/`config`/top-level
help argv with the preference enabled, shell-mode exclusion, and identical
capability, security, network, budget and environment arguments with YOLO off
and on. Provider-mode argv and hardening comparisons are implemented in the
wrapper tests but skip here because the synthetic egress proxy cannot bind its
Unix socket; they move to the supported-host follow-up below.

## Runner modes unavailable in this session

The following opt-in real-engine modes are present in the checkout but cannot
run here because the only Podman service is a TCP context that the wrapper
refuses, and the local rootless service cannot create its lock file on the
read-only root filesystem:

- `bash tests/run-runtime.sh --wrapper`
- `bash tests/run-runtime.sh --setup-runtime`
- `bash tests/run-runtime.sh --qualification`
- `bash tests/run-runtime.sh --network-feasibility`, `--network-policy`, `--network`
- `HULL_RUNTIME_TESTS=1 python3 -m unittest discover -s tests -p test_runtime.py`
- `HULL_RUNTIME_TESTS=1 python3 -m unittest discover -s tests -p test_network_runtime.py`

They are recorded as unavailable, not failed, and move to follow-up on a
supported native Linux/WSL host. No test-owned container, proxy or listener was
left behind by the checks that did run; the direct image smoke run used
`--rm` and the spike observer was stopped by its trap.

### End-to-end status (task 5.2)

The full end-to-end sequence — unauthenticated startup, stdin and argument
forwarding, both state modes, global-skills opt-in, restricted denial, signals
and owned cleanup through the wrapper — is unavailable in this session for the
same Podman-context reason. The parts that were exercised here are:

- unauthenticated CLI startup and argument/help behavior, directly in the built
  image under the shared noexec/read-only profile (image smoke checks);
- argument boundaries, login dispatch, state conflict, global-skills opt-in and
  restricted provider arguments through the fake Podman engine in
  `tests/test_wrapper.py`;
- observer lifecycle and no leftover listeners in the spike tests.

None of these is authenticated acceptance. Real account login and a minimal
Rovo Dev request remain separately authorized operator checks, listed under
"Follow-up after closure" in `tasks.md`. Follow-up on a supported engine must run
`HULL_RUNTIME_TESTS=1` for `test_runtime.py` and `test_network_runtime.py`, then
confirm `podman ps --all --quiet` is empty and no test proxy or listener remains.

## Updating pinned image inputs

The runtime image inputs change only through explicit maintenance:

1. Re-run the credential-free spike
   (`bash tools/spike-rovo-dev.sh --report-dir <private> --observe-startup`)
   against the candidate ACLI version and record its results in the change's
   `design.md`. A version whose help, state paths or destinations changed is a
   policy review, not only a hash bump.
2. Capture the versioned artifacts and their SHA-256 values:
   ```bash
   version=<new-version>
   for arch in amd64 arm64; do
       curl -fsSL -o "acli_${version}_linux_${arch}.tar.gz" \
         "https://acli.atlassian.com/linux/${version}/acli_${version}_linux_${arch}.tar.gz"
       sha256sum "acli_${version}_linux_${arch}.tar.gz"
   done
   ```
   The floating `latest` URL may identify a version but must never enter the
   `Containerfile`.
3. Update `ACLI_VERSION`, `ACLI_SHA256_AMD64` and `ACLI_SHA256_ARM64` in the
   `Containerfile`, and `tested.cli` (plus `revision` when hosts change) in
   `agent/policies/default.json`, in the same change.
4. Run `python3 -B -m unittest discover -s tests -p test_image_pins.py -v`.
   The test rejects floating or drifting inputs, architecture/checksum
   mismatch, missing digests and a remote installer.
5. Rebuild with exact maintenance authorization on a supported engine, for
   example `HULL_OPAL_NETWORK=unrestricted HULL_OPAL_MAINTENANCE=1
   ./hull-opal.sh --hull-build`, where a same-host Unix context is available,
   and run `tests/image-smoke.sh` in the new image.
6. Repeat `--hull-setup` (or `--hull-qualify` for a manually prepared
   installation), because the image identity changes.
7. Add a dated entry here with the version, both digests and every result.

Sessions never update image inputs: the image root is read-only and no CLI
self-update is used.

## Follow-up after closure

- Run the host and runner checklist on native Linux/WSL with a same-host Unix
  rootless engine, including wrapper-driven build, shell, setup, qualification
  and network modes.
- Validate native Windows PowerShell 5.1 and Apple Silicon macOS.
- With separate operator authorization, verify real account login and a minimal
  Rovo Dev request, and record the tested version and effective destinations.
- On a host where the synthetic egress proxy can bind its socket, run the two
  skipped `test_wrapper.py::ProviderTests` YOLO cases for exact provider argv
  and unchanged hardening/policy, then confirm the wrapper's permission scope
  with an authorized Rovo Dev session that invokes an Atlassian-data tool and a
  user-configured MCP server.

## Adoption of hull-ref-13 (2026-12-09)

Copied from `hull-core` tag `hull-ref-13` (commit `48971b7`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/control.py`, `network/mirror.py`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_records.py`, `network/session.py`, `setup/common.py`, `setup/launch.py`, `setup/mirrors.py`, `setup/toolchains.py`, `tests/fake_podman.py`, `tests/fixtures/agent/launcher.sh`, `tests/fixtures/agent/profile.json`, `tests/fixtures/shell-agent/launcher.sh`, `tests/fixtures/shell-agent/profile.json`, `tests/sandbox_profile.py`, `tests/test_alignment.py`, `tests/test_dependency_mirror.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_mirror_profiles.py`, `tests/test_network_policy.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`, `network/hull-fetch`, `setup/acl.py`, `setup/family-paths.json`, `setup/netlog.py`, `tests/fixtures/agent/help.txt`, `tests/fixtures/agent/help/acl.txt`, `tests/fixtures/agent/help/main.txt`, `tests/fixtures/agent/help/mirror.txt`, `tests/fixtures/agent/help/netlog.txt`, `tests/fixtures/agent/help/toolchain.txt`, `tests/fixtures/shell-agent/help.txt`, `tests/fixtures/shell-agent/help/acl.txt`, `tests/fixtures/shell-agent/help/main.txt`, `tests/fixtures/shell-agent/help/mirror.txt`, `tests/fixtures/shell-agent/help/netlog.txt`, `tests/fixtures/shell-agent/help/toolchain.txt`, `tests/test_acl.py`, `tests/test_netlog.py`. The `tests/test_reference_copy.py` manifest moved to the tag. Checklist map: `tools/test-areas.json` sha256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`. Local OpenSpec change `adopt-hull-ref-13` was validated strictly and archived as `openspec/changes/archive/2026-12-09-adopt-hull-ref-13`; its deltas synchronized `openspec/specs/rovo-dev-wrapper/spec.md`.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | 61 tests, OK, 1 skipped; includes the sibling-tag archive comparison and the byte-identity manifest |
| `python3 -I ../hull-core/tools/legacy-names.py .` | exit 0, no output |
| Offline schema 3 recipe check (`python3 <workspace>/.release-ref13-logs/schema3-check.py`) | Passed: a schema 3 recipe with clean state is accepted, and a `.config/acli/cache` state path is refused naming the Rovo Dev owner; 17 family reserved paths loaded from the adopted `setup/family-paths.json`. |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-13 --check` | exit 0 before an unrelated in-session planning change edited the rendered `docs/security.md`; see session note below |
| `git diff --check` | exit 0, no whitespace errors |
| `bash -n hull-opal.sh agent/launcher.sh tests/run-runtime.sh tests/image-smoke.sh tools/spike-rovo-dev.sh` | exit 0 |
| `openspec validate --specs --strict` | 1 spec passed, 0 failed |
| `openspec validate adopt-hull-ref-13 --strict` | valid, 0 warnings; archived as `2026-12-09-adopt-hull-ref-13` |
| `python3 -B -m unittest tests.test_image_pins -v` | 2/2 passed; ACLI pin, digests and OpenSpec-absence mutation cases |
| `python3 -B -m unittest tests.test_setup_wrapper -v` | 13/13 passed, serial run without parallel load |
| `python3 -B -m unittest tests.test_wrapper -v` | 12 tests, 11 passed, 1 pre-existing environment failure: `test_account_profile_is_exact_and_carries_no_credentials` cannot bind an `AF_UNIX` socket on `/proc/self/fd`; the same test fails identically on unmodified `main` |
| `python3 -B -m unittest tests.test_rovo_policy -v` | 7/7 passed; exact four-destination policy and no unrestricted fallback |
| Credential-free contract selection (7 wrapper/policy cases plus `tests.test_rovo_policy`) | 14/14 passed: ACLI image state, private `.rovodev`/`.config/acli`/`.local/share/acli` state, read-only opt-in skills mount, `acli rovodev` dispatch and exact provider policy |
| `python3 -B -m unittest tests.test_runtime -v` | 8 skipped by design: `HULL_RUNTIME_TESTS=1` needs a real engine and built image |
| README contract links | 22/22 local links resolve, including every anchor heading |
| Rendered management help vs launcher | 10/10 matches: `--hull-help` and `help/main.txt`, plus `help` and `--help` for toolchain, mirror, acl and netlog |
| Seven-row parity table | 7/7 rows match `hull-core/docs/network-contract.md`; only the reference and Rovo Dev adoption cells are intentionally at `hull-ref-13` |
| `bash tests/run-runtime.sh --setup-runtime` / `--qualification` / `--wrapper` / default / `--network` | all five exit 125: `unable to copy from source docker://localhost/hull-opal:latest ... pinging container registry localhost: Get "https://localhost/v2/": dial tcp [::1]:443: connect: connection refused`. The images `localhost/hull-opal:latest` and `localhost/hull-opal-guard-toolchain:development` are absent and `podman` cannot pull from `localhost`; not a change-caused failure |

Reference evidence for the shared checks: the plan records the tag manifest at `48971b7ecd5998328dcd66708fbf36cf75eba4d7`, the seven-row parity checklist and the checklist map digest above; the unit triad also compares the shared files with `git archive hull-ref-13` from the sibling `hull-core`. The wrapper-owned `tests/test_reference_copy.py` learned the same `setup/family-paths.json` identifier-scan exemption that the reference's `tests/test_alignment.py` carries, because the new shared table must name every product. `tests/test_setup_wrapper.py` now asserts the expanded help group `Session options:` instead of the removed `Container options:`.

Session note: while validation ran, a separate in-session change applied the stashed `enable-opal-yolo-mode` planning work into this checkout. It is user work and is excluded from this adoption commit. Its edit to the rendered `docs/security.md` makes a fresh `render_docs.py --check` report that file out of date; the adoption's own rendered files match. The `openspec/changes/enable-opal-yolo-mode/` directory and its tracked edits were left in place and unchanged.

Follow-up after closure:

- on WSL or the native Linux host, from hull-core: bash tools/adoption-run.sh ../hull-opal hull-ref-12 hull-ref-13: pending
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist: pending
- on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1: pending
