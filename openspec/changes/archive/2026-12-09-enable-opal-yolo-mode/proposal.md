# Proposal

## Why

Rovo Dev asks for confirmation on many file operations and Bash commands in a standard `hull-opal` session. The help output from an operator's `acli rovodev run --help` confirms that the native CLI supports `--yolo` for these operations, so Opal can offer the same setup preference as the other Hull wrappers that support an approval bypass.

## What Changes

- Add `HULL_OPAL_YOLO` to control automatic use of Rovo Dev's native `--yolo` option for ordinary sessions.
- Enable the preference in basic setup and let operators choose it in advanced setup. Existing saved preferences take effect until the operator changes them or reruns basic setup.
- Document the one-session controls and the scope of the flag. Tools that access Atlassian data or user-configured MCP servers continue to use their configured permissions.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rovo-dev-wrapper` gains a managed approval preference and applies the native flag to Rovo Dev sessions.

## Impact

The change affects the Opal profile, launcher, help, operator documentation, and wrapper-specific tests. The shared setup already supports a profile-defined approval preference.
