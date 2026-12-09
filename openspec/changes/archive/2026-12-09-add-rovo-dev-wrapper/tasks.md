# Tasks

## 1. Portable diagnostic tooling

- [x] 1.1 Create `tools/spike-rovo-dev.sh` with a disposable home, official architecture-specific download, version/help probes, bounded command handling, and explicit default, `--observe-startup`, and `--authenticated` levels; verify `bash -n` and ShellCheck pass and default mode never invokes login with a fake CLI.
- [x] 1.2 Add state metadata, process-name, listening-socket, and loopback CONNECT-observer reports with non-CONNECT rejection and explicit inconclusive results when no proxied traffic is observable; verify synthetic runs exclude environment dumps, process arguments, configuration contents, request paths, headers, and response bodies.
- [x] 1.3 Add standard-library unit and integration tests using a fake `acli` and synthetic sensitive values; verify the selected `unittest` suite proves opt-in boundaries, report redaction, bounded startup, and observer behavior without network or credentials.
- [x] 1.4 Write `docs/rovo-dev-spike.md` covering prerequisites, all three levels, report transfer, confidentiality, and proxy-observation limitations; verify every documented option against the script's help and run a credential-free example with a fake CLI.

## 2. Shared baseline and Rovo Dev command contract

- [x] 2.1 After the spike results are recorded in `design.md` and any dynamic-provider blocker is resolved, seed the shared files and tests from `hull-core` tag `hull-ref-12`, create the reference manifest and repository support files, and verify `tests/test_reference_copy.py` reports byte identity with the tag.
- [x] 2.2 Add the thin Bash and PowerShell entries plus the Rovo Dev agent profile and launcher hooks for `acli rovodev`, account login, private `.rovodev` state, and read-only opt-in `.agents`; verify `tests/test_wrapper.py`, alignment tests, and fake-engine cases cover argument boundaries, login, state conflicts, and absent/read-only global skills.
- [x] 2.3 Add Rovo-specific help and documentation notes for command dispatch, state, skills, and any evidence-backed approval control, then render the family documents; verify help has no engine or state side effects and the documentation renderer/checks pass.

## 3. Pinned runtime image

- [x] 3.1 Add the `Containerfile` and default-deny `.containerignore` with the shared pinned base and versioned, checksummed AMD64/ARM64 ACLI inputs; verify `tests/test_image_pins.py` rejects floating inputs, architecture mismatch, missing checksums, and tested-version drift.
- [x] 3.2 Add image smoke checks for binary architecture, `acli --version`, Rovo Dev help, required runtime libraries, and the evidence-selected temporary-storage profile; verify the image builds and checks run on an available supported engine, or record the environment limitation precisely in `docs/validation.md`.
- [x] 3.3 Document the ACLI update and checksum procedure, including the required repeated spike and policy review; verify the documented checks match the actual build arguments and image tests.

## 4. Authentication, provider policy, and setup

- [x] 4.1 Encode only the exact static destinations established by the recorded spike in `agent/policies/default.json`, with authentication metadata and optional-traffic classification; verify shared policy/profile tests and wrapper alignment accept the policy and reject undeclared or unrepresentable destinations without unrestricted fallback.
- [x] 4.2 Add guided-setup and restricted-runtime coverage for account login arguments, private state, provider environment, qualification, and cleanup; verify the relevant `--wrapper`, `--setup-runtime`, `--qualification`, and `--network` runner modes where supported and record unavailable engine checks separately in `docs/validation.md`.
- [x] 4.3 Document account setup, exact network scope, dynamic-site limitations if any, and the absence of authenticated evidence in synthetic tests; verify the rendered setup, Linux, macOS, Windows, security, and network documentation agrees with the implemented behavior.

## 5. Integration verification

- [x] 5.1 Run the complete selected host and runner checklist for the new wrapper, including shared/reference checks, wrapper tests, image tests, Bash and PowerShell lint, `git diff --check`, and strict OpenSpec validation; use independent parallel runners where supported and record every result, skip, shared engine, and environment limitation in `docs/validation.md`.
- [x] 5.2 Exercise end-to-end unauthenticated startup, stdin/argument forwarding, both state modes, global-skills opt-in, restricted denial behavior, signals, and owned cleanup on an available real engine; verify no test-owned containers, proxies, or listeners remain and distinguish these results from authenticated acceptance in `docs/validation.md`.

## Follow-up after closure

- Run the release checklist on the operator's supported native Linux or WSL environment and record the results.
- Run native Windows PowerShell 5.1 and Apple Silicon macOS validation and record the results.
- With separate operator authorization, verify real Atlassian account login and a minimal Rovo Dev request without committing credentials or sensitive transcripts; record the tested version and effective destinations.
