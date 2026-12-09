# Tasks

## 1. Opal profile and setup

- [x] 1.1 Declare `HULL_OPAL_YOLO` in the Opal profile and launcher. Update the profile assertions and verify that the alignment and reference-copy checks pass.
- [x] 1.2 Verify through the managed setup and launch entry points that basic setup saves `yolo=true`, advanced setup can save either value, an existing saved `false` still loads, and the caller's environment takes precedence. Update the Opal setup tests to cover these cases.

## 2. Rovo Dev dispatch

- [x] 2.1 Add the approval hook and place the flag after `rovodev run` for bare and explicit `run` launches when enabled. Use the existing fake-engine tests to check the exact argv in provider and unrestricted modes, including spaced and empty arguments, supported boolean forms, manual native flags, and invalid input rejected before an engine call.
- [x] 2.2 Verify with the wrapper tests that `auth login`, `config`, and top-level help keep their existing argv, and that shell and qualification dispatch exclude the wrapper-injected flag. Check that the enabled and disabled provider launches use the same container hardening and network policy.
- [x] 2.3 Update the wrapper help and Rovo Dev guide with the setup defaults, the `HULL_OPAL_YOLO=0` override, `hull-opal run --yolo`, and the flag's scope for files, Bash, Atlassian data, and MCP. Verify the help output and record the available version evidence and credential-free verification results in `docs/validation.md`.
