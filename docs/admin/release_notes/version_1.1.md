# v1.1 Release Notes

This document describes all new features and changes in the release. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Release Overview

- Added the `manual_version` input to `ntc-prepare-release.yml` to set the new release version explicitly.
- The draft GitHub release is now marked as a prerelease when the new version is a prerelease (`a`, `b`, `rc`, `dev`), whatever the bump rule. Before, only the `prerelease` bump rule did this.

<!-- towncrier release notes start -->

## [v1.1.0 (2026-12-09)](https://github.com/networktocode/github-reusable-workflows/releases/tag/v1.1.0)

### Added

- [#8](https://github.com/networktocode/github-reusable-workflows/issues/8) - Added the `manual_version` input to `ntc-prepare-release.yml` to set the new release version explicitly instead of using a bump rule.
- [#8](https://github.com/networktocode/github-reusable-workflows/issues/8) - Added a check to `ntc-prepare-release.yml` that stops the release when a tag for the new version already exists.

### Changed

- [#8](https://github.com/networktocode/github-reusable-workflows/issues/8) - Changed `ntc-prepare-release.yml` to mark the draft GitHub release as a prerelease based on the new version string instead of the bump rule.
