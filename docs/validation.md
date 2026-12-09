# Validation record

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
| `bash /Volumes/SSD1/Workspace/sandboxes/hull-core/tools/powershell.sh .` | unavailable: the pinned PowerShell image is AMD64-only and QEMU aborts with `System.AccessViolationException` while importing PSScriptAnalyzer on this ARM64 host; no code failure |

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
