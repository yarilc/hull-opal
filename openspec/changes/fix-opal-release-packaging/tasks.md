# Tasks

## 1. Opal release metadata

- [x] 1.1 Add `CHANGELOG.md` at the repository root in English with UTF-8 encoding and LF line endings. Use Keep a Changelog format and a nonempty `## [1.0.0]` section describing the shipped Opal features. Omit a release date until it is known. Run `python3 -I -B .github/scripts/package_release.py --check-tag v1.0.0` and `python3 -I -B .github/scripts/package_release.py --extract-notes 1.0.0` and confirm the output includes the intended Opal notes.
- [x] 1.2 Reproduce the CI dry-run from the Opal checkout with `SOURCE_DATE_EPOCH` set to `git log -1 --format=%ct` and `python3 -I -B .github/scripts/package_release.py --output-dir <temporary-directory>`. Run `sha256sum -c SHA256SUMS` in that directory and confirm both archives include the root changelog under `hull-opal-v1.0.0/`. Record the result and any unavailable checks in `docs/validation.md`.

## Workflow follow-up

- Once the fix is on GitHub, record the `verify` result for the exact commit and confirm that `Release packaging dry-run` passes. A successful CI run for the release candidate on published `main` is required before pushing `v1.0.0`.
