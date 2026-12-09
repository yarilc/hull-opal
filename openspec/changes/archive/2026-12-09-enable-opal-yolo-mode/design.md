# Design

## Context

The original Opal spike could read root and login help, but Rovo Dev's help required authentication. The results are in `openspec/changes/archive/2026-12-09-add-rovo-dev-wrapper/design.md`. The operator's `acli rovodev run --help` now identifies `--disable-permission-checks` and `--yolo` as aliases and describes their scope. The native CLI skips checks for file operations and Bash commands while still applying permissions for tools that access Atlassian data or user-configured MCP servers. The help transcript establishes that behavior for the operator's installed runtime. [Atlassian CLI documentation](https://support.atlassian.com/rovo/docs/use-tools-in-rovo-dev-cli/#YOLO-mode)

## Goals / Non-Goals

Use the Hull approval preference to control local Rovo Dev prompts. Keep the implementation in the Opal profile and launcher so the shared setup and launcher copies continue to follow the tagged reference. The native flag governs Rovo Dev tool permissions, and Hull's runtime policy governs process privileges, mounts, and network destinations.

## Decisions

### Reuse the shared approval preference

Declare `HULL_OPAL_YOLO` in `agent/profile.json` and mirror it in `agent/launcher.sh`. That declaration activates the existing basic-setup default, advanced-setup question, saved preference handling, boolean validation, and environment override. A separate Rovo Dev configuration setting would duplicate the shared preference and require writing into the user's native state.

### Place the flag in the `run` subcommand

Implement the Opal approval hook and extend its command hook. The approval hook selects the native flag for a bare session or an explicit `run`. When the hook selects it, the command hook makes `rovodev run` the command prefix and consumes an explicit leading `run` so the core places `--yolo` before the remaining native arguments. The core normally places bypass arguments immediately after the command prefix, so a flag-only hook with the current `rovodev` prefix would put a `run` option at the parent command level.

For all other native argument shapes, including `auth login`, `config`, and top-level help, retain ordinary argument forwarding. The shared core handles shell and qualification dispatch. Keep explicit native flags in the caller's argument list so an operator can request YOLO independently of the managed preference.

## Risks / Trade-offs

- The ACLI binary is pinned and its Rovo Dev plugin is stored separately. Record the version evidence available for the operator's help transcript. Use credential-free checks to verify the generated arguments and keep any authenticated smoke check subject to separate operator authorization.
- Basic setup enables file and Bash operations without Rovo Dev confirmation. Describe the scope in help and operator documentation, including the advanced-setup choice, the `HULL_OPAL_YOLO=0` per-invocation override, and the permissions Rovo Dev still applies to integrations.

## Migration Plan

Use the existing `yolo` preference field. Existing installations with `yolo=false` keep that preference on launch. Rerunning basic setup saves `true`. Advanced setup can save either value. For a single invocation, `HULL_OPAL_YOLO=1` enables automatic insertion and `HULL_OPAL_YOLO=0` disables it.
