# Proposal

## Why

Unlike the five older agent wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate`), `hull-opal` was created after `hull-core` was established (`hull-ref-12`) with a short `docs/setup.md` (107 lines), a short `docs/network-contract.md` (49 lines), and a single OpenSpec capability (`rovo-dev-wrapper`). As a result, every `hull-ref-N` rollout treats `hull-opal` as a special case (requiring separate short-guide instructions in `docs/propagation.md` and skipping wrapper OpenSpec adoption syncs), and release archives of `hull-opal` link out to GitHub for full setup, mirror schema, and network contract details rather than being fully self-contained offline.

Aligning `hull-opal` with the established five-wrapper pattern gives all six agent wrappers one uniform propagation workflow, one self-contained offline documentation structure, and one consistent OpenSpec capability baseline.

## What Changes

- **Expand `docs/setup.md` to the full wrapper setup guide** (matching `hull-core`, `hull-amber`, and `hull-cobalt` structure while keeping every Rovo Dev / ACLI detail from `agent/profile.json` and `docs/rovo-dev.md`):
  - Full `## Choices and preparation`, `## Managed installation and launch` (including the consolidated `hull-opal` shared-store upgrade reset checklist, `Each wrapper owns its setup image IDs.`, the read-only `setup-*` tag removal commands, and rollback guidance), `## macOS and Windows with Podman Machine`, `## Readiness and authentication`, `## Verification`, and local `## Dependency mirror profiles` (so `docs/mirrors.md#dependency-mirror-profiles` and offline archives resolve locally without linking out to GitHub).
- **Expand `docs/network-contract.md` to the full wrapper network contract** (matching the five sibling wrappers' sections: portable modes, dependency mirror, project egress ACLs, session traffic log, Rovo Dev `rovodev-account` provider profile, optional traffic, TLS/SNI limits, and six-wrapper parity), keeping the seven-row parity table byte-identical to `hull-core` and all sibling wrappers so no parity drift is introduced.
- **Import the common 14 shared OpenSpec specifications into `openspec/specs/`** from `hull-core` at `hull-ref-17` (`6d60f4a00e3019c4aaf42402f7404573306268f3`), alongside the existing `rovo-dev-wrapper` spec:
  - `container-isolation`, `container-launcher`, `container-setup`, `dependency-mirror`, `host-ca-trust`, `macos-launcher`, `network-egress`, `runtime-image`, `session-container-engine`, `shared-launcher`, `toolchain-library`, `windows-installation`, `windows-launcher`, and `workspace-mounts`.
  - Keep shared requirement headings and scenarios aligned with `hull-core` (adapting product references only where a spec describes wrapper-specific artifacts such as `runtime-image`, `network-egress`, or `workspace-mounts`) so future `adopt-hull-ref-N` propagation runs apply cleanly identically to the other five wrappers.
- **Verify documentation, specs, and release packaging** (`openspec validate --specs`, `tools/legacy-names.py`, `tools/render_docs.py --check --tag hull-ref-17`, `migration_notes() == []`, host unit triad, parity table SHA-256 identity against `hull-core`, and CI-equivalent `package_release.py --verify-archives`), and record results in `docs/validation.md`.

## Capabilities

### New Capabilities

None. No new runtime or wrapper behavior is introduced; this change aligns `hull-opal`'s documentation and OpenSpec inventory with the shared behavior it already ships at `hull-ref-17`.

### Modified Capabilities

None. `.openspec.yaml` sets `skip_specs: true` because no existing requirement changes; the 14 established shared specifications from `hull-core@hull-ref-17` are imported directly into `openspec/specs/` during implementation so their pre-existing long-requirement wording stays aligned with `hull-core` for future `MODIFIED` deltas without tripping `--strict` on historical reference prose.

## Impact

- **`hull-opal` only** (zero code changes to `setup/`, `network/`, `launcher/`, `agent/`, or `tests/test_reference_copy.py`; `hull-ref-17` pin stays intact):
  - `docs/setup.md` (expanded from 107 lines to full self-contained wrapper setup guide);
  - `docs/network-contract.md` (expanded from 49 lines to full wrapper network contract while keeping the 7-row parity table byte-identical to `hull-core`);
  - `openspec/specs/<14 shared capabilities>/spec.md` added alongside `openspec/specs/rovo-dev-wrapper/spec.md` (15 total specs);
  - `docs/validation.md` updated with verification evidence (including release archive dry-run).
- **No parity drift across the family:** the 7-row parity table remains byte-identical across all seven repositories, so no commits are required in the other five wrappers.
- **Follow-up in `hull-core` (optional, outside this repo):** future adoption sections in `hull-core/docs/propagation.md` will no longer need a separate short-guide branch for `hull-opal`.
