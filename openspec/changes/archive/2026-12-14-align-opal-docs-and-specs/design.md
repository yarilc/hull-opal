# Design

## Context

See `proposal.md` for motivation. Current state of `hull-opal` (`main` at `18d5fa7`, pinned to `hull-core` `hull-ref-17` commit `6d60f4a00e3019c4aaf42402f7404573306268f3`):

- `tests/test_reference_copy.py` already pins the exact same 121 shared files as the other five agent wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`).
- `docs/setup.md` is 107 lines (versus 698–856 lines in the other five wrappers) and links to GitHub (`hull-core@6d60f4a`) for managed installation commands, `setup-*` tag listing, the shared-store upgrade checklist, and the mirror profile schema.
- `docs/network-contract.md` is 49 lines (versus 157–420 lines in the other five wrappers) and links to GitHub (`hull-core@6d60f4a`) for `network-egress` and `host-ca-trust`, while carrying the exact synchronized 7-row parity table (`sha256: 7f1065427a2c...`).
- `openspec/specs/` holds only `rovo-dev-wrapper/spec.md` (1 spec), whereas the five older wrappers each hold 14–16 specs sharing a common core of 14 specifications mirrored from `hull-core`.

## Goals / Non-Goals

**Goals:**

- Make `hull-opal/docs/setup.md` and `hull-opal/docs/network-contract.md` complete, offline self-contained wrapper guides matching the five-wrapper structure while accurately reflecting every Rovo Dev / ACLI detail (`agent/profile.json`, `agent/launcher.sh`, `docs/rovo-dev.md`).
- Populate `hull-opal/openspec/specs/` with the common 14 shared specifications from `hull-core@hull-ref-17` alongside `rovo-dev-wrapper`, keeping shared requirement headings intact so future `adopt-hull-ref-N` rollouts run identically across all six wrappers.
- Keep the 7-row parity table in `docs/network-contract.md` byte-identical to `hull-core` and all sibling wrappers.
- Verify offline release archive integrity (`--verify-archives`), zero legacy names, `migration_notes() == []`, passing host unit triad, and passing `openspec validate --specs` (15/15).

**Non-Goals:**

- Modifying any shared code (`launcher/`, `network/`, `setup/`, shared tests, `.github/`), `agent/profile.json`, `agent/launcher.sh`, `Containerfile`, or `tests/test_reference_copy.py`.
- Importing `hull-core`-only specifications that none of the other five wrappers carry (such as `adoption-runner`, `change-validation`, `reference-propagation`, `egress-traffic-log`, `project-egress-acl`, `toolchain-state`, or `wrapper-help`).
- Changing the 7-row parity table rows or making commits in `hull-core` or the other five wrappers.
- Pushing branches or cutting a `vX.Y.Z` product release.

## Decisions

### D1. Build full `docs/setup.md` from `hull-core@hull-ref-17` adapted for `hull-opal`

Use `hull-core/docs/setup.md` at `hull-ref-17` as the structural baseline rather than copying an older wrapper's drifted file:

- Preserve all major sections and anchors expected by `README.md`, `docs/linux.md`, `docs/macos.md`, `docs/windows.md`, and `docs/mirrors.md`:
  - `## Choices and preparation` (including local `### Dependency mirror profiles` so `docs/mirrors.md` links to `setup.md#dependency-mirror-profiles` locally);
  - `## Managed installation and launch` (including the `hull-opal` shared-store upgrade reset checklist, `Each wrapper owns its setup image IDs.`, read-only `setup-*` tag listing, and rollback guidance);
  - `## Windows with Podman machine` and `## Apple Silicon Podman Machine` (matching `hull-core` and using `hull-opal.ps1`, `hull-opal.sh`, `HULL_OPAL_*`);
  - `## Readiness and authentication` (`rovodev-account` profile, `hull-opal auth login` -> `acli rovodev auth login`, four exact Atlassian HTTPS hosts, no API-key method);
  - `## Verification`.
- Preserve all Rovo Dev / ACLI specifics currently in `hull-opal/docs/setup.md` and `docs/rovo-dev.md`: `.rovodev` (`HULL_OPAL_CONFIG_DIR`), `.config/acli` and `.local/share/acli` (`private_shared_dirs: true`, executable plugin mount), `HULL_OPAL_AGENTS_DIR=1` read-only mount, `HULL_OPAL_YOLO` (`--yolo` on `run`), and OpenSpec via the standalone toolchain kit.
- Point the top contract links to local `../openspec/specs/rovo-dev-wrapper/spec.md` and `../openspec/specs/container-setup/spec.md`.

**Alternatives:**
- Copying `hull-amber/docs/setup.md`: `hull-amber` has Anthropic OAuth/API-key prose and omits `### Dependency mirror profiles` as a full schema section; `hull-core@hull-ref-17` is cleaner and already has the latest shared sections.

### D2. Expand `docs/network-contract.md` while preserving the parity table byte-for-byte

- Expand `docs/network-contract.md` with the complete contract sections matching the sibling wrappers (`## Remote inference and data confidentiality`, `## Reference and intentional differences` retaining the exact `hull-ref-17` (`6d60f4a00e3019c4aaf42402f7404573306268f3`) line parsed by `tools/propagate.py`, `## Dependency mirror`, `## Project egress ACLs`, `## Portable behavior`, `## Provider profile` for `rovodev-account` with exact four hosts, `## Limits`, `## Six-wrapper parity checklist`, and `## Contract adoption`).
- Keep the 9-line parity table (`| Wrapper | ...` header, separator, and 7 rows) byte-identical to `hull-core/docs/network-contract.md`, verified via `sha256sum`.
- Update the spec links from remote `hull-core` GitHub URLs to local `../openspec/specs/network-egress/spec.md`, `../openspec/specs/host-ca-trust/spec.md`, and `../openspec/specs/rovo-dev-wrapper/spec.md`.

### D3. Import the common 14 shared OpenSpec specifications at `hull-ref-17`

Import into `hull-opal/openspec/specs/<capability>/spec.md`:
1. `container-isolation`
2. `container-launcher`
3. `container-setup`
4. `dependency-mirror`
5. `host-ca-trust`
6. `macos-launcher`
7. `network-egress`
8. `runtime-image`
9. `session-container-engine`
10. `shared-launcher`
11. `toolchain-library`
12. `windows-installation`
13. `windows-launcher`
14. `workspace-mounts`

Adaptation rules:
- Preserve every `### Requirement:` and `#### Scenario:` heading verbatim from `hull-core@hull-ref-17` so future `adopt-hull-ref-N` `MODIFIED` deltas apply cleanly.
- Substitute `hull-core` / `HULL_CORE` with `hull-opal` / `HULL_OPAL` only where a requirement or scenario names the running wrapper's command or environment prefix (keeping `hull-core` where it refers to the reference repository itself).
- In `runtime-image`, reflect `hull-opal`'s actual ACLI + Debian runtime image (no bundled Node/OpenSpec assumptions from `hull-core`'s reference shell) while keeping the shared requirement headings aligned; leave Rovo Dev-specific dispatch, `.rovodev`/`.config/acli`/`.local/share/acli`, `HULL_OPAL_AGENTS_DIR`, `HULL_OPAL_YOLO`, and the four Atlassian hosts authoritative in `rovo-dev-wrapper`.
- Use `skip_specs: true` in `.openspec.yaml` for this alignment change so `openspec validate align-opal-docs-and-specs --strict` passes with zero errors/warnings without rewriting historical `>500`-character requirement prose copied from `hull-core`.

### D4. Verification gate before commit and merge

Because `docs/setup.md` and `docs/network-contract.md` are shipped in release archives (`USER_DOCS` in `.github/scripts/package_release.py`):
- Run `openspec validate --specs` (confirm 15 passed, 0 failed).
- Run `python3 -I ../hull-core/tools/legacy-names.py .` (confirm exit 0 — catches any stray sibling product names or legacy prefixes in the imported docs/specs).
- Run `python3 -I ../hull-core/tools/render_docs.py --check --target . --tag hull-ref-17` (confirm rendered docs remain exact).
- Verify `migration_notes(Path('.')) == []` via `../hull-core/tools/propagate.py` and verify `range_changes` sees the imported specs as `in target`.
- Run the host unit triad (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`) via a Gemini Hydrogen (`flash`) sub-agent with private `0700` `HULL_TEST_TMPDIR`.
- Verify parity table `sha256sum` matches `../hull-core/docs/network-contract.md` byte-for-byte.
- Run the CI-equivalent release packaging dry-run (`package_release.py --output-dir`, `sha256sum -c SHA256SUMS`, `--verify-archives` with `--source-repository yarilc/hull-opal`) confirming all local links and anchors in `docs/setup.md`, `docs/network-contract.md`, and `docs/mirrors.md` resolve offline.

## Risks / Trade-offs

- **[Stray `hull-core` or sibling wrapper references copied into `docs/setup.md`, `docs/network-contract.md`, or imported specs]** → Check explicitly with `../hull-core/tools/legacy-names.py .` and targeted grep for `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`, `HULL_CORE`, `hull-core.sh`, `hull-core.ps1`.
- **[Broken local link or missing `#dependency-mirror-profiles` anchor in release archives]** → Caught automatically by `package_release.py --verify-archives` and `render_docs.py --check --target . --tag hull-ref-17`.
- **[Accidental edit to the 7-row parity table causing cross-repo drift]** → Assert byte-identical SHA-256 of the extracted 9-line parity table against `../hull-core/docs/network-contract.md`.
- **[Conflict between `rovo-dev-wrapper` and imported shared specs]** → Keep Rovo Dev-specific rules in `rovo-dev-wrapper` and adapt reference-shell-only statements in `runtime-image` / `container-setup` / `network-egress` so no imported spec contradicts `agent/profile.json` or `rovo-dev-wrapper`.

## Migration Plan

1. Create branch `align-opal-docs-and-specs` from `hull-opal` `main`.
2. Import and adapt the 14 shared specs into `openspec/specs/` and validate `openspec validate --specs` (15/15).
3. Expand `docs/setup.md` and `docs/network-contract.md` (keeping the 7-row parity table byte-identical to `hull-core`).
4. Run all verification checks (unit triad via `flash` sub-agent, `legacy-names.py`, `render_docs.py --check`, `migration_notes()`, parity SHA-256 check, and CI-equivalent packaging dry-run), record evidence in `docs/validation.md`.
5. Archive `align-opal-docs-and-specs`, commit, and merge locally into `hull-opal` `main` (no push until user requests).
