# Tasks

## 1. Persist `.local/share/acli` in Wrapper Profile and Docs

- [x] 1.1 Add `.local/share/acli` to `native.shared_dirs` in `agent/profile.json` and `AGENT_SHARED_DIRS` in `agent/launcher.sh` (keeping `private_shared_dirs: true`, `AGENT_PRIVATE_SHARED_DIRS=1`, and `AGENT_EXEC_TMP=0`); verify `HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_agent_profile.py' -v` and `test_alignment.py` pass.
- [x] 1.2 Update `docs/rovo-dev.md`, `AGENTS.md`, and re-render family docs (`docs/security.md` and any other rendered outputs via `hull-core/tools/render-docs.py`) to reflect `.local/share/acli` as a private shared directory alongside `.config/acli`; verify with `test_alignment.py` and `git diff --check`.

## 2. Wrapper, Smoke, and Runtime Verification

- [x] 2.1 Update `tests/test_wrapper.py` (`test_help_has_no_engine_or_state_side_effects` and `test_shared_configuration_maps_the_discovered_acli_dir`) to cover `.local/share/acli`, and verify `HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_wrapper.py' -v` passes.
- [x] 2.2 Extend `tests/image-smoke.sh` and `tests/test_runtime.py` to check that `/hull-home/.local/share/acli` is traversable, writable, persists to host state, and permits executing a synthetic script/binary in shared-state mode while `/tmp` and `/hull-home` stay `noexec`; verify syntax/shellcheck (`bash -n tests/image-smoke.sh && bash ../../hull-core/tools/shellcheck.sh .`) and run `HULL_RUNTIME_TESTS=1` where a same-host rootless engine is available (or record environment limitations in `docs/validation.md`).

## 3. Integration Verification and Validation Record

- [x] 3.1 Run the wrapper verification suite (`test_wrapper.py`, `test_alignment.py`, `test_agent_profile.py`, `test_image_pins.py`, `test_reference_copy.py`, `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh`, `bash ../../hull-core/tools/shellcheck.sh .`, `git diff --check`) and record results and any unavailable Windows/runtime checks in `docs/validation.md`.

## Workflow follow-up

- Archive the change once implementation and verification are complete.
- Reinstall/update `hull-opal` on Windows (`hull-opal --hull-install`) and verify `hull-opal --version` / `hull-opal --help` / `hull-opal run` downloads the Rovo Dev plugin once into `%USERPROFILE%\.config\hull\shared\.local\share\acli` and reuses it across subsequent sessions.
