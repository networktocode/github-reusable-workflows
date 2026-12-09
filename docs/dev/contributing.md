# Contributing

Every Network to Code project that adopts this repository runs its workflows on every push, pull request and release. A change merged here reaches all of those projects on their next run, with no review in the projects themselves. Hold changes to a higher bar than you would in a single project. Make them small and reviewed, and test them against a real caller before merging.

The repository follows Network to Code software development guidelines and uses the following:

- YAML linting with `yamllint`.
- Workflow linting with `actionlint`, which also runs `shellcheck` over every `run:` script.
- GitHub Actions security auditing with `zizmor`.
- A smoke test that runs the `setup-poetry-environment` composite action from the branch under review.

All four run in `.github/workflows/_ci.yml` on every pull request. See [Development Environment](dev_environment.md) to run the same checks locally.

## Branching Policy

- `main` is the only long-lived branch. Released versions are tags on `main`.
- Branch from `main` for every change, and open the pull request against `main`.
- Callers pin the floating major tag (`@v1`), not `main`. A merge to `main` does not reach callers until a release is published; see the [Release Checklist](release_checklist.md).

## Pull Requests

Every pull request should:

- Reference the issue it addresses (`Closes #<number>`), or explain the motivation in the description when there is no issue.
- Pass CI: yamllint, actionlint, zizmor and the action smoke test.
- Describe the impact on callers: whether caller files, required permissions, secrets or status check names change, and whether the change is breaking (see [Compatibility](#compatibility)).
- Link a run of the changed workflow in a real project, for any change to workflow behavior. See [Testing Changes](#testing-changes).
- Update the [README](../../README.md) and the files in `examples/` whenever inputs, secrets, permissions, job names or adoption steps change.
- Add a change log fragment. See [Change Log Fragments](#change-log-fragments).

At least one approving review from a code owner is required before merge.

### Change Log Fragments

Every pull request adds at least one change log fragment to `changes/`. [Towncrier](https://towncrier.readthedocs.io/) builds the release notes in `docs/admin/release_notes/` from these fragments.

- Name the file `<issue or pull request number>.<type>`, for example `changes/42.added`.
- Use one of these types: `breaking`, `security`, `added`, `changed`, `deprecated`, `removed`, `fixed`, `dependencies`, `documentation`, `housekeeping`.
- Write each entry as a complete sentence in the past tense that starts with a capital letter and ends with a period. Each line becomes one entry in the release notes.
- When one change belongs to more than one type, add one file per type, for example `42.added` and `42.changed`.

Preview the release notes that the current fragments would produce, without changing any files:

```shell
poetry run towncrier build --draft --version X.Y.Z
```

## Workflow Authoring Standards

These rules apply to every file under `.github/` and `examples/`. zizmor and actionlint enforce most of them, but read them before you write a workflow, not after CI fails.

### Untrusted Input Never Reaches a Shell Directly

Never put a `${{ }}` expression inside a `run:` script. GitHub substitutes the value into the script text before the shell starts. A branch name, tag, release title or input value that contains `$(...)` or backticks then runs as code. Pass every value through `env:` and quote the variable:

```yaml
# Wrong
- run: "git push origin ${{ github.event.release.target_commitish }}"

# Right
- env:
    SOURCE_BRANCH: "${{ github.event.release.target_commitish }}"
  run: 'git push origin "$SOURCE_BRANCH"'
```

This applies to `github.*` context values, `inputs.*`, `matrix.*`, `steps.*.outputs.*` and `needs.*.outputs.*`. Expressions in `with:`, `if:`, `name:` and `env:` are safe, because no shell reads them.

Validate any value you write to `$GITHUB_ENV` or `$GITHUB_OUTPUT` first, for example with a regular expression or `git check-ref-format`. A value that contains a newline can set extra variables such as `BASH_ENV`.

### Least-Privilege Permissions

- Every workflow declares `permissions` at the top level: `contents: "read"`, or `{}` when no job needs the repository.
- A job that needs more declares it on the job, with a comment saying why.
- Reusable workflows must not rely on the caller's grant. A caller often grants write access for one job, and without a top-level block every other job would inherit it.

### Pinned Dependencies

- Pin every action and external reusable workflow to a full 40-character commit SHA, followed by a comment with the version:

  ```yaml
  uses: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"  # v7.0.1
  ```

- Look up the SHA with `gh api repos/<owner>/<repo>/commits/<tag> --jq .sha`.
- Pin container images by digest, and tools by exact version (`yamllint==1.38.0`).
- Dependabot updates pinned actions in `.github/workflows/` and `.github/actions/*`. It does not update image digests or tool versions inside `run:` steps, so bump those by hand.
- Exception: references to this repository's own `setup-poetry-environment` action use the floating major tag (`@v1`). That keeps the action on the same major version as the workflows that call it.

### Checkout Credentials

Set `persist-credentials: false` on every `actions/checkout`. Only a job that runs `git push` sets `persist-credentials: true`, with a comment saying what it pushes. Otherwise the token is left on disk, where every later step can read it, including dependency installs, test suites and Docker build contexts.

### Secrets

- Pass secrets only to the steps that use them, through step-level `env:`. Never put them in workflow-level or job-level `env`.
- Never print a secret, and never interpolate one into a `run:` script.
- Reusable workflows declare each secret under `on.workflow_call.secrets` with a description. Do not use `secrets: inherit`.

### Caching in Release Paths

Jobs that build, publish or tag a release must not restore caches. A cache can be written by any run on the default branch. In these jobs, call `setup-poetry-environment` with `use-cache: "false"`.

### Everything Else

- Give every job `timeout-minutes`. The default is six hours.
- Quote every string with double quotes, as `.yamllint.yml` requires. For a script that itself contains double quotes, use a block scalar (`run: |`).
- Write explicit booleans (`push: false`), not strings.
- Do not use `pull_request_target`. Use `workflow_run` only in a job that never checks out or runs pull request code, as in `ntc-coverage.yml`.
- Comment the code as it is now. Put the history of a change in the pull request description, not in a comment.

## Compatibility

Callers pin `@v1`, so everything released under `v1` must keep working for existing callers without changes. Any of the following is breaking and requires a new major version:

- Removing or renaming an input, secret or output.
- Making an optional input required, or changing a default in a way that changes behavior.
- Renaming a job or changing a job `name:`. Status check names come from job names, and branch protection rules in caller repositories depend on them.
- Requiring a caller to grant additional permissions.
- Changing the `setup-poetry-environment` action's inputs, outputs, defaults or cache key incompatibly.

The `setup-poetry-environment` action has callers of its own outside the reusable workflows, because it replaces the deprecated `networktocode/gh-action-setup-poetry-environment`. Some projects use the action directly without adopting the workflows, including long-term maintenance branches that still pin Poetry 1.x. Keep the action compatible with its documented inputs, and with the Poetry 1.x path, until a major release says otherwise.

Additive changes are not breaking. Examples: a new optional input with a default that keeps current behavior, a new job that is not required, or a stricter permission inside the reusable workflow. When in doubt, call the change out in the pull request description and let reviewers decide.

## Testing Changes

The linters prove a workflow is valid and safe, not that it works. Before merging a behavior change:

1. Point a caller in a real project at your branch (`...ntc-ci.yml@<your-branch>`) and run it. If you changed the composite action, also point the action references in the workflows at your branch. The full procedure is in [Development Environment](dev_environment.md#testing-changes-against-a-real-project).
2. Cover both project types when the change touches shared logic: a Nautobot app (`project_type: "nautobot-app"`) and a Python library (`project_type: "python-library"`).
3. Test release workflows only in a scratch repository.
4. Revert the test project's caller, and any temporary `uses:` changes here, before merging.

## Release Policy

There is no fixed release schedule. Maintainers release when changes are merged and ready for callers, following the [Release Checklist](release_checklist.md).
