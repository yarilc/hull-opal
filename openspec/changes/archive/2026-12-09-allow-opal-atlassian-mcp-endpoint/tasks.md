# Tasks

## 1. Extend the shipped account profile

- [x] 1.1 Add `mcp.atlassian.com` to `agent/profile.json` and `mcp.atlassian.com:443` to `agent/policies/default.json`, then advance the policy revision. Update the exact destination assertions and stale policy fixtures in `tests/test_rovo_policy.py` and `tests/test_wrapper.py`. Run both suites to verify acceptance of the four expected pairs and rejection of the former three-host policy, undeclared hosts, and a non-HTTPS port.
- [x] 1.2 Update the host list in `agent/launcher.sh` and the help assertion in `tests/test_wrapper.py`. Regenerate the README and static help with the `hull-ref-12` family renderer. Verify that `--hull-help` lists all four hosts, that `tests/test_alignment.py` passes, and that the renderer passes in `--check` mode.
- [x] 1.3 Update `docs/rovo-dev.md` and `AGENTS.md` to match the four-host policy. Review the guide for the MCP configuration boundary, the upgrade steps for protected policies, and the need for fresh qualification. Retain the prior validation entries as historical records.

## 2. Verify release integration

- [x] 2.1 Run the existing policy, TLS proxy, and reference-copy regression checks. On a supported rootless Podman host, use the existing credential-free qualification path to verify that the installed release selects the bundled policy and qualifies with the new policy identity. Record results and the reason for any unavailable check in `docs/validation.md`.
