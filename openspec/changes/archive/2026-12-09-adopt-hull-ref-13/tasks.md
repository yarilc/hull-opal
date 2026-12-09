# Tasks

## 1. Apply the reviewed plan

- [x] 1.1 Dry-run `python3 -I tools/propagate.py ../hull-opal hull-ref-12 hull-ref-13` from `hull-core`, compare its output with `../.release-ref13-logs/tag-hull-opal.log`, then run `--apply` to create `adopt-hull-ref-13`. Review `git diff --stat` and every `review:` line; no hand-written list is stale.
- [x] 1.2 Keep `docs/network-contract.md` and `docs/setup.md` from `main`. Verify the seven-row parity table matches `hull-core/docs/network-contract.md` apart from the two current-state `hull-ref-13` cells. Leave `tests/run-runtime.sh` unchanged (no `--shared`).

## 2. Wrapper-owned migrations

- [x] 2.1 Copy the `agent_help()` text verbatim into `agent/help.txt` (LF, ASCII), remove the hook from `agent/launcher.sh`, re-render docs and help from `hull-core` with `--target ../hull-opal --tag hull-ref-13`, and verify with `--check`.
- [x] 2.2 Remove the OpenSpec packaging from `Containerfile`; keep the digest pin, Debian HTTPS bootstrap, package list and ACLI install. Update `tests/test_image_pins.py`, `tests/image-smoke.sh` and `tests/test_runtime.py` to assert OpenSpec is absent, and check that the image-state, shared-state, opt-in mount, dispatch and exact-provider-policy assertions still pass.

## 3. Local OpenSpec change

- [x] 3.1 Create `adopt-hull-ref-13` with `openspec new change`; write proposal, design, tasks and the `rovo-dev-wrapper` delta for the packaging, static-help and toolchain-state boundary behavior.
- [x] 3.2 Run `openspec validate adopt-hull-ref-13 --strict`, then `openspec archive adopt-hull-ref-13 --yes` so main specs are synchronized, and record the archive directory in `docs/validation.md`.

## 4. Verify in the working session

- [x] 4.1 Run the plan's unit triad with a private `HULL_TEST_TMPDIR`, the legacy-name check, the render check, `git diff --check`, `bash -n` on the entry scripts and launcher part, and `openspec validate --specs --strict`. Run the wrapper suites for image pins, setup wrapper, wrapper and policy, with counts. Record exact commands, results and the checklist map digest in `docs/validation.md`.
- [x] 4.2 Run the credential-free contract checks, resolve every README contract link and compare the rendered management help with the launcher's dispatch table. Record the five runner modes as unavailable with the exact reason.

## 5. Commit and merge

- [x] 5.1 Stage all changes on `adopt-hull-ref-13`, commit as `Adopt hull-ref-13 (release rollout)` with the prior adoption co-author trailer, merge `--no-ff` into `main`, and leave `main` clean.
- [x] 5.2 Restore the unrelated `enable-opal-yolo-mode` planning change with `git stash pop` and leave it untracked and unchanged; stop and report on conflict.

## Follow-up after closure

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh /Volumes/SSD1/Workspace/sandboxes/hull-opal hull-ref-12 hull-ref-13`.
- Copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the `docs/macos.md` checklist.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1.
