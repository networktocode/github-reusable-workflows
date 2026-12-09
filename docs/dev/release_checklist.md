# Release Checklist

This document is for maintainers. It lists the steps to release a new version of the reusable workflows.

Callers pin the floating major tag (`@v1`). Publishing a `vX.Y.Z` release runs `.github/workflows/_tag-major.yml`, which moves the `vX` tag to the new release. **Every caller on that major version picks up the release on its next run.** No caller opts in, so check each release carefully.

Choose your path:

- Minor or patch release (no breaking changes): follow [All Releases](#all-releases).
- Major release (breaking changes): complete [Major Version Bumps](#major-version-bumps) first, then follow [All Releases](#all-releases).

## Major Version Bumps

A major version is needed for any change listed under [Compatibility](contributing.md#compatibility).

### Update the Internal Action References

The reusable workflows call `networktocode/github-reusable-workflows/.github/actions/setup-poetry-environment@vX`. Change every reference to the new major tag in the same pull request as the breaking change. Otherwise the new workflows run the previous major version's action.

```shell
grep -rn "setup-poetry-environment@" .github/workflows/
```

### Update Callers and Documentation

- Change `@vX` to the new major in every file in `examples/` and in the [README](../../README.md).
- Add a migration section to the README that lists each breaking change and what callers must change.

### Plan the Rollout

The old major tag stays where it is, so existing callers keep working until they move. Open an issue to track migrating each calling repository to the new major.

## All Releases

### Verify CI Status

Make sure the latest CI run on `main` passed. That run covers yamllint, actionlint, zizmor and the action smoke test.

### Verify Against Real Callers

Every behavior change since the last release must have been run from at least one real project, as described in [Testing Changes](contributing.md#testing-changes). For changes to shared logic, that means one Nautobot app and one Python library. If a change was not tested this way, test it now by pointing a caller at `main`.

### Choose the Version

Follow semantic versioning, `vMAJOR.MINOR.PATCH`:

- **Major**: any breaking change.
- **Minor**: new optional inputs, new jobs, new behavior that is off by default, or dependency updates that change behavior.
- **Patch**: bug fixes, security hardening that callers do not have to act on, documentation and routine Dependabot pin updates.

Only `vMAJOR.MINOR.PATCH` tags move the major tag. Pre-release tags such as `v1.2.0-rc1` are ignored by `_tag-major.yml`, so a pre-release can be tested with `@v1.2.0-rc1` without affecting `@v1` callers.

### Generate the Release Notes

On a branch from `main`, build the release notes from the fragments in `changes/`:

```shell
poetry run invoke generate-release-notes --version X.Y.Z --date YYYY-MM-DD
```

The task writes the entries into `docs/admin/release_notes/version_X.Y.md` and deletes the fragments. For the first release of a new minor version, it also creates that file and points `filename` under `[tool.towncrier]` in `pyproject.toml` to it. Replace the placeholder Release Overview in the new file with a summary of the release.

Open a pull request with the result and merge it before you create the release.

### Create and Publish the Release

1. Go to **Releases > Draft a new release**.
2. Create a new tag `vX.Y.Z`, targeting `main`.
3. Paste the section for `vX.Y.Z` from `docs/admin/release_notes/version_X.Y.md` as the release notes. Make sure each breaking change, new input or change that callers must act on is clearly stated at the top.
4. Publish the release.

### Verify the Major Tag Moved

Make sure the `Update major version tag` workflow run succeeded, then confirm that the tag points at the new release:

```shell
git fetch --tags --force
git rev-parse "vX^{commit}" "vX.Y.Z^{commit}"
```

The two SHAs must match.

### Watch the First Caller Runs

Watch the next CI runs in a few projects that use the workflows. If a release breaks callers, either publish a fix as a new patch release or, if that is not possible quickly, move the major tag back to the previous release:

```shell
git tag -f -a vX -m "Roll back vX to vX.Y.(Z-1)" vX.Y.(Z-1)
git push origin +refs/tags/vX:refs/tags/vX
```

Then open an issue that explains the rollback.
