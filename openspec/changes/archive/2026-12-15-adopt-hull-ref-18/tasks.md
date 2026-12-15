# Tasks

## 1. Adopt `hull-ref-18` and migrate storage

- [x] 1.1 Dry run and apply `python3 -I tools/propagate.py ../hull-opal hull-ref-17 hull-ref-18`; verify the manifest pins `hull-ref-18` and the rendered files pass `render_docs.py --check --target ../hull-opal --tag hull-ref-18`.
- [x] 1.2 Move `.local/share/acli` to an executable `native.cache_dirs` entry, declare `AGENT_CACHE_DIRS=(.local/share/acli:exec)` and `AGENT_SCRATCH_DIRS=()`, remove the global skills hook and its `agent/help.txt` lines, re-render the docs and help, and update `docs/rovo-dev.md`, `docs/setup.md`, `AGENTS.md`, `docs/network-contract.md`, `tests/test_wrapper.py`, `tests/test_runtime.py` and `tests/image-smoke.sh`; verify `migration_notes()` returns `[]` and `bash -n agent/launcher.sh` exits 0.
- [x] 1.3 Validate `adopt-hull-ref-18` with `--strict` and archive it with spec sync; verify `openspec validate --specs --strict` reports no new warnings.

## 2. Verify adoption in the working session

- [x] 2.1 Run the printed checklist (unit triad, `legacy-names.py`, runner-mode probes) plus `tests.test_wrapper` (on the host and in Docgen, against the `hull-ref-17` baseline) and `tests.test_setup_wrapper`, the tagged `render_docs.py --check`, and `git diff --check`.
- [x] 2.2 Record the results, checklist map digest, reference citation and pending follow-up in `docs/validation.md` under `Adoption of hull-ref-18`, then run and record the CI-equivalent packaging dry-run on the adoption commit.

## Follow-up after closure

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-opal hull-ref-17 hull-ref-18`.
- On a real host: open a shared-state and an isolated-state Rovo Dev session and confirm `/hull-cache`, `/hull-scratch`, the guest-scratch `/hull-home`, the plugin runtime on the executable guest cache (downloaded again on the first run), `HULL_OPAL_AGENTS_DIR=1` and `--hull-cache list`.
