# Tasks

## 1. Extend the shipped account profile

- [x] 1.1 Add `acli.atlassian.com` as the last entry of `auth.account.hosts` in `agent/profile.json`, add `{"host": "acli.atlassian.com", "port": 443}` as the last `rovodev-account` destination in `agent/policies/default.json`, and append the host to `AGENT_POLICY_HOSTS` in `agent/launcher.sh`. In the policy, set `revision` to `rovodev-2026-12-18-v4` and `source_date` to `2026-12-18`, add the plugin details endpoint to `sources`, and record the 2026-12-18 spike in `tested`. Verify with `tests/test_alignment.py` and `bash -n agent/launcher.sh`.
- [x] 1.2 Update `tests/test_rovo_policy.py`: assert the five exact pairs in order, reject both the three-host `rovodev-2026-12-09-v2` and the four-host `rovodev-2026-12-09-v3` destination sets with `required authentication hosts`, and keep the undeclared host, port, wildcard and fallback cases. Verify that the suite passes.
- [x] 1.3 Update `tests/test_wrapper.py`: the `--hull-help` host line, the provider profile and shipped-policy assertions (five pairs), and the stale-policy preflight case, which now rejects the four-host `v3` policy as well as the three-host one. Verify that the suite passes on the session host, apart from the known `AF_UNIX` bind limitation, and fully in `localhost/docgen:1.0.0`, as in the `hull-ref-18` adoption record.
- [x] 1.4 Render `README.md` and `help/main.txt` with the `hull-ref-19` renderer, from a `git archive` of the tag under `.scratch/` in the workspace root (`hull-core` is past the tag), using `render_docs.py --target ../hull-opal --tag hull-ref-19`. Verify that `--check` passes and that `bash hull-opal.sh --hull-help` lists the five hosts.

## 2. Document the plugin download contract

- [x] 2.1 Update `docs/rovo-dev.md`. "Provider mode and exact destinations" gains the fifth destination with its provenance (the spike in this change's `design.md`) and its CONNECT authority scope. The policy upgrade paragraph now rejects the four-host `v3` policy. "Command dispatch and state" describes the plugin download in provider mode: the details request on `api.atlassian.com`, the package from `acli.atlassian.com`, the hourly update check, about 198 MB per project and state scope, the repeat downloads (new plugin release, ACLI image update, `--hull-cache prune`, Podman Machine recreation, every `HULL_OPAL_READONLY_STATE=1` session), the fallback to a cached runtime, and the misleading `error while fetching plugin details` with the diagnostics line that names `acli.atlassian.com`. Verify that no current statement in the guide still names four destinations.
- [x] 2.2 Update the host lists and policy revision in `docs/network-contract.md` (the profile file table and the `rovodev-account` profile row), `docs/setup.md` (basic setup) and `AGENTS.md` (Security & Configuration). Keep the historical entries in `docs/validation.md` and the archived changes unchanged. Verify that a search for `mcp.atlassian.com` outside those history files only finds lists that also name `acli.atlassian.com`.

## 3. Record and verify the change

- [x] 3.1 Add a `## Change: allow-opal-acli-plugin-download (2026-12-18)` section to `docs/validation.md` with the five destinations, the new policy identity (revision and digest, as printed by the wrapper's network status line or the shared policy helper), and a pointer to the spike in this change's `design.md`. In the `hull-ref-18` follow-up list, record that a provider session in a new project failed on 2026-12-18 to download the plugin into the guest cache (operator report on Windows), with this change as the fix. Keep the other parts of that follow-up pending. Verify that the section names every check that task 3.2 runs.
- [x] 3.2 Run the checks with `HULL_TEST_TMPDIR` on a new workspace-mounted directory, using parallel subagents with prepared scripts and one log each, and read every log. The checks: `test_rovo_policy`, `test_wrapper` (session host and Docgen), `test_alignment`, `test_agent_profile`, `test_reference_copy`, `test_network_policy`, `test_tls_proxy`, `test_setup_wrapper`, the render `--check`, `python3 -I ../hull-core/tools/legacy-names.py .`, `bash ../hull-core/tools/shellcheck.sh .`, `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh`, `git diff --check`, `openspec validate allow-opal-acli-plugin-download --strict`, and the CI-equivalent packaging dry-run, whose offline link check covers the edited guides. Record each result in `docs/validation.md`, together with the reason for every check unavailable in the session, and remove the temporary directories.

## Follow-up after closure

- On the Windows host: rerun setup from the updated checkout, so the managed installation activates the `rovodev-2026-12-18-v4` policy and qualifies its identity. Then start a provider session in a project with an empty plugin cache (for example the project of the original report). Confirm that the plugin downloads into the guest cache, that `--hull-netlog` shows `acli.atlassian.com:443` allowed, and that a second session reuses the cache.
- On WSL or the native Linux host: run `bash tests/run-runtime.sh --qualification` and `bash tests/run-runtime.sh --network` with the wrapper image, against the new policy identity.
- Authenticated Rovo Dev use in provider mode with a real account remains separately authorized operator verification.

## Workflow follow-up

- Commit and merge locally on a change branch; push only when the user asks.
- Archive the change after review, syncing the `rovo-dev-wrapper` delta into the main spec.
- Remove the spike scratch directory `.scratch/opal-acli-spike/` in the workspace root if it is still present.
