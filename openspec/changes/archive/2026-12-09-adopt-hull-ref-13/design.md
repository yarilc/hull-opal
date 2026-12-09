# Design

## Context

The reference tag is `hull-ref-13` at `48971b7ecd5998328dcd66708fbf36cf75eba4d7`,
propagated from `hull-ref-12`. The plan names eight reference changes:
`add-project-egress-acls`, `align-openspec-toolchain-docs`,
`expand-hull-help`, `move-openspec-to-toolchain`, `prepare-hull-ref-13`,
`trim-wrapper-readme-notes`, `use-notmpcopyup-for-ephemeral-home` and
`use-powershell-toolchain-and-fix-pssa`. Their delta specs belong to shared
capabilities that this wrapper does not carry; only `rovo-dev-wrapper` is in
the local spec inventory. The behavior adopted here comes from the OpenSpec
packaging and help changes and the documentation alignment changes. This
wrapper's `docs/network-contract.md` and `docs/setup.md` exist on `main`
before the adoption, so they are preserved rather than replaced.

## Goals / Non-Goals

**Goals:** make the shared files byte-identical to the release; migrate the
two wrapper-owned hooks without losing text; record every credential-free
check and the checks the session cannot run; keep the intended planning
change in `stash@{0}` untouched.

**Non-Goals:** editing `hull-core` or another wrapper; changing the runner's
interface (no `--shared`); pushing; changing Rovo Dev's command prefix,
provider policy or private state paths; reworking the wrapper documentation
added on `main`.

## Decisions

- **D1. Propagate first.** Run `tools/propagate.py` dry run, review the
  `review:` lines and `git diff --stat`, then apply on `adopt-hull-ref-13`.
  The hand-written lists at `.containerignore:7-9`, `Containerfile:90`,
  `help/main.txt`, the setup/wrapper tests and `AGENTS.md` stay in sync with
  the reference; no stale list is introduced by the added files.
- **D2. Help text moves verbatim.** `agent/help.txt` holds the two lines of
  the old `agent_help()` `printf` text, with LF endings and ASCII only. The
  function is deleted from `agent/launcher.sh`; the alignment test now fails
  on a leftover hook. `render_docs.py --target . --tag hull-ref-13` regenerates
  `help/` and the README, and `--check` verifies them. The topic dispatch
  added by the reference is shared, so the wrapper only supplies the files.
- **D3. OpenSpec is a toolchain, not an image input.** Remove
  `ARG OPENSPEC_VERSION` and the npm install layer. No `NODE_EXTRA_CA_CERTS`
  export or `openspec --version` build check exists here, so none is added.
  The image pins and smoke tests reject OpenSpec package names and arguments
  and assert that `openspec` is not on `PATH`. The Node.js base, the Debian
  CA bootstrap and the ACLI checksum gate are unchanged.
- **D4. Keep the two wrapper-owned documents.** `docs/network-contract.md`
  and `docs/setup.md` were added on this wrapper's `main`. After propagation
  the seven-row parity table matches the reference row for row; only the
  reference row and the Rovo Dev row carry the current `hull-ref-13` adoption
  cell, as `propagate.py` defines. The rest of the table is history.
- **D5. Verify without credentials.** The session runs the unit triad, the
  reference checks, static checks, strict OpenSpec validation, the wrapper's
  synthetic suites and explicit credential-free checks for the ACLI image
  state, shared-state paths, skills opt-in, command dispatch and exact
  provider policy. It also verifies that README contract links resolve and
  that rendered management help matches the launcher. Runner modes are
  unavailable: the wrapper images are absent and `podman` cannot pull from
  `localhost`. They are recorded, not treated as change-caused failures.
- **D6. Specs and record before commit.** Create, validate strictly and
  archive `adopt-hull-ref-13`, which synchronizes the main spec. Fill
  `docs/validation.md` with the checklist map digest, one row per command,
  reference evidence for shared checks and the plan's pending follow-ups.
  Commit on `adopt-hull-ref-13`, merge `--no-ff` into `main`, then
  `git stash pop` the unrelated planning change and leave it untracked.

## Risks / Trade-offs

- **[Hook text lost while moving]** → Copy the `printf` strings verbatim and
  let the alignment check fail on any leftover definition.
- **[Image tests still pin OpenSpec]** → The mutated-recipe cases now prove
  a bundled package and an `OPENSPEC_VERSION` argument are rejected.
- **[Image-dependent runner modes cannot run here]** → Record the exact
  reason and move all five modes to the plan's host follow-up.
- **[Stashed planning change conflicts]** → Stop and report rather than
  force the pop; the change is user work.
