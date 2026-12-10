# Proposal

## Why

GitHub CI at `49062b3` passed the host unit test step and failed the release packaging dry-run because `hull-opal` has never tracked the required `CHANGELOG.md`. The same file provides the notes for the `v1.0.0` release.

## What Changes

- Add a root `CHANGELOG.md` in English using Keep a Changelog format, with a nonempty `## [1.0.0]` section describing the initial Opal release.
- Verify archive creation, checksums, and release-note extraction against the Opal checkout.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The changelog fulfills the existing Hull `github-releases` contract.

## Impact

The changelog becomes part of `hull-opal-v1.0.0.tar.gz` and `hull-opal-v1.0.0.zip` and supplies the version section used in GitHub Release notes.
