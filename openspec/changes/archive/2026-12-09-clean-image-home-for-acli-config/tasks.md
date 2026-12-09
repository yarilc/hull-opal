# Tasks

## 1. Clean `/hull-home` in `Containerfile`

- [x] 1.1 Update `Containerfile` to recreate `/hull-home` empty with mode `1777` (`rm -rf /hull-home && mkdir -m 1777 /hull-home`) after the build-time `acli` verification step and after the `npm install` step so no root-owned `.config`, `.config/acli`, or `.npm` directories remain in the image layers; verify with `HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_image_pins.py' -v` and `test_alignment.py`.

## 2. Shared-State `.config/acli` Regression Checks

- [x] 2.1 Update `tests/image-smoke.sh` to verify that `/hull-home/.config/acli` is an existing writable directory (including creating and removing a sentinel file as the non-root user) and that `/hull-home/.npm` is absent; verify `bash -n tests/image-smoke.sh` and `bash ../../hull-core/tools/shellcheck.sh .`.
- [x] 2.2 Update `tests/test_runtime.py` to verify in shared-state mode that `/hull-home/.config/acli` is traversable and writable by the non-root session user, persists writes to the host synthetic `$HOME/.config/acli`, and does not contain root-owned `/hull-home/.npm`; verify with `HULL_RUNTIME_TESTS=1` after rebuilding `localhost/hull-opal:latest` (or record environment limitations in `docs/validation.md`).

## 3. Integration Verification and Validation Record

- [x] 3.1 Run wrapper verification checks (`test_wrapper.py`, `test_alignment.py`, `test_image_pins.py`, `test_reference_copy.py`, `bash -n hull-opal.sh agent/launcher.sh tools/spike-rovo-dev.sh`, `bash ../../hull-core/tools/shellcheck.sh .`, `git diff --check`) and record results and any unavailable runtime/Windows checks in `docs/validation.md`.

## Workflow follow-up

- Archive the change after implementation and verification are complete.
- Rebuild the `hull-opal` image on Windows (`HULL_OPAL_MAINTENANCE=1 hull-opal --hull-build` or `--hull-install`) and verify `hull-opal auth login` / `acli rovodev auth login` succeeds in default shared-state mode.
