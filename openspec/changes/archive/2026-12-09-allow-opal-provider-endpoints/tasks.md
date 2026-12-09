# Tasks

## 1. Update the account profile and policy

- [x] 1.1 Add both HTTPS destinations to `agent/profile.json` and `agent/policies/default.json` and advance the policy revision. Update the exact-set assertions in `tests/test_rovo_policy.py` and `tests/test_wrapper.py` and run both suites. Cover the three accepted pairs, rejection of an undeclared hostname or a different port, and rejection of the old one-host policy when the wrapper selects it.
- [x] 1.2 Update the host list in `agent/launcher.sh` and the help assertion in `tests/test_wrapper.py`. Regenerate the README and static help using the `hull-ref-12` family renderer. Verify that `--hull-help` lists all three hosts, that `tests/test_alignment.py` passes, and that the renderer passes in `--check` mode.
- [x] 1.3 Update `docs/rovo-dev.md` and `AGENTS.md` to match the shipped account profile. Review the guide for the full three-host list, the scope of host-level HTTPS access, the protected policy upgrade step, and the need for fresh qualification. Keep the one-host spike result in `docs/validation.md` as a historical observation.

## 2. Verify release integration

- [x] 2.1 Run the applicable shared policy and TLS proxy regression checks and the reference-copy check. On a supported rootless Podman host, use the existing credential-free qualification path to verify the installed release selects its bundled policy and passes qualification with the new policy identity. Record results and the reason for any unavailable check in `docs/validation.md`.
