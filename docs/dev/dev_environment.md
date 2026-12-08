# Development Environment

This repository contains only YAML: reusable workflows, one composite action and caller examples. You do not need a Python project, Poetry or invoke to work on it. You need the three linters that CI runs, at the same versions.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/), to run actionlint and zizmor from the same image digests that CI uses.
- [uv](https://docs.astral.sh/uv/) (or `pipx`), to run a pinned yamllint without installing it globally.
- [GitHub CLI](https://cli.github.com/) (`gh`), to look up commit SHAs when pinning actions and to open pull requests.

## Running the CI Checks Locally

Run these from the repository root. They are the same commands, versions and image digests as the jobs in `.github/workflows/_ci.yml`. If you change a version there, change it here too.

### yamllint

```shell
uvx yamllint==1.38.0 --strict .
```

The rules live in `.yamllint.yml`. All strings are double quoted, so for a `run:` script that contains double quotes, use a block scalar (`run: |`) rather than single quotes.

### actionlint

actionlint checks workflow syntax and expressions, and runs shellcheck over every `run:` script.

```shell
ACTIONLINT_IMAGE="rhysd/actionlint@sha256:b1934ee5f1c509618f2508e6eb47ee0d3520686341fec936f3b79331f9315667"

# Reusable workflows and this repository's own workflows
docker run --rm -v "$PWD:/repo" -w /repo "$ACTIONLINT_IMAGE" -color

# Caller examples, which live outside .github/workflows
docker run --rm -v "$PWD:/repo" -w /repo --entrypoint sh "$ACTIONLINT_IMAGE" \
  -c "actionlint -color examples/*/*.yml"
```

### zizmor

zizmor audits GitHub Actions for security problems such as template injection, excessive permissions, unpinned actions, persisted checkout credentials and cache poisoning. Its configuration is `.github/zizmor.yml`.

```shell
ZIZMOR_IMAGE="ghcr.io/zizmorcore/zizmor@sha256:ecd3ffe6158de1322e05a044ed43749bee12b1dccb7e1a7859bc6ac4b2a1c516"

docker run --rm -v "$PWD:/repo" -w /repo --entrypoint sh "$ZIZMOR_IMAGE" \
  -c "zizmor --offline .github examples/*/*.yml"
```

Pass the examples as explicit files: given a directory, zizmor only discovers workflows under `.github/workflows`.

## Testing Changes Against a Real Project

The linters catch syntax and security problems, not behavior. To check how a workflow behaves, run it from a real project:

1. Push your branch to this repository.
2. In a test project, or on a branch of a project that already uses these workflows, point the caller at your branch, for example `uses: "networktocode/github-reusable-workflows/.github/workflows/ntc-ci.yml@my-branch"`.
3. Open a pull request in that project and watch the run. Revert the caller to `@v1` afterwards.

Changes to the composite action need one more step. The reusable workflows fetch the action by its full path and ref, so a caller pointed at your branch still runs the action from the ref written in the workflows. Either temporarily change those `uses:` lines to your branch as well, or rely on the `Smoke test: setup-poetry-environment` job in `_ci.yml`, which runs the action from the checked-out branch.

Release workflows (`ntc-prepare-release.yml`, `ntc-release.yml`) create branches, pull requests, tags and package uploads. Test them only in a scratch repository, never in a published project.
