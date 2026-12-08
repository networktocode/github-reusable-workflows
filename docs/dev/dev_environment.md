# Development Environment

This repository contains only YAML: reusable workflows, one composite action and caller examples. It is not a Python package, but it follows the NTC standard of managing Python tooling with Poetry and invoke: `pyproject.toml` (with `package-mode = false`) and `poetry.lock` pin yamllint and invoke, and `tasks.py` (a slim version of the cookiecutter-ntc python cookie's) runs the same checks as CI.

## Prerequisites

- [Poetry](https://python-poetry.org/docs/#installation) 2.5.2, to install yamllint and invoke into a project virtual environment.
- [Docker](https://docs.docker.com/get-docker/), to run actionlint and zizmor from the same image digests that CI uses.
- [GitHub CLI](https://cli.github.com/) (`gh`), to look up commit SHAs when pinning actions and to open pull requests.

Install the environment once, from the repository root:

```shell
poetry install --no-root
```

## Running the CI Checks Locally

Run every check that CI runs:

```shell
poetry run invoke tests
```

Or run one at a time:

| Task | What it checks |
| --- | --- |
| `poetry run invoke lock --check` | `poetry.lock` is consistent with `pyproject.toml`. Without `--check`, relocks. |
| `poetry run invoke yamllint` | YAML formatting against `.yamllint.yml`. |
| `poetry run invoke actionlint` | Workflow syntax and expressions, plus shellcheck over every `run:` script, for the workflows and the caller examples. |
| `poetry run invoke zizmor` | Security problems such as template injection, excessive permissions, unpinned actions, persisted checkout credentials and cache poisoning. Its configuration is `.github/zizmor.yml`. |

`poetry run invoke --list` shows every task.

The yamllint version is pinned in `pyproject.toml`. The actionlint and zizmor image digests are pinned in the `env` of their jobs in `.github/workflows/_ci.yml`, and `tasks.py` reads them from there, so a digest bump in CI applies locally with no other change.

All YAML strings are double quoted, so for a `run:` script that contains double quotes, use a block scalar (`run: |`) rather than single quotes.

zizmor only discovers workflows under `.github/workflows`, so the tasks pass the caller examples (`examples/*/*.yml`) to actionlint and zizmor as explicit files.

## Testing Changes Against a Real Project

The linters catch syntax and security problems, not behavior. To check how a workflow behaves, run it from a real project:

1. Push your branch to this repository.
2. In a test project, or on a branch of a project that already uses these workflows, point the caller at your branch, for example `uses: "networktocode/github-reusable-workflows/.github/workflows/ntc-ci.yml@my-branch"`.
3. Open a pull request in that project and watch the run. Revert the caller to `@v1` afterwards.

Changes to the composite action need one more step. The reusable workflows fetch the action by its full path and ref, so a caller pointed at your branch still runs the action from the ref written in the workflows. Either temporarily change those `uses:` lines to your branch as well, or rely on the `Smoke test: setup-poetry-environment` job in `_ci.yml`, which runs the action from the checked-out branch.

Release workflows (`ntc-prepare-release.yml`, `ntc-release.yml`) create branches, pull requests, tags and package uploads. Test them only in a scratch repository, never in a published project.
