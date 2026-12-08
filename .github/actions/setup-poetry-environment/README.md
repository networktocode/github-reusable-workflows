# Setup the Poetry environment

Composite action that installs Python and Poetry, then restores the Poetry virtualenv from the Actions cache or creates it with `poetry install`.

This action replaces [`networktocode/gh-action-setup-poetry-environment`](https://github.com/networktocode/gh-action-setup-poetry-environment), which is deprecated. New workflows must use this action, and existing workflows should migrate; see [Migrating from `gh-action-setup-poetry-environment`](#migrating-from-gh-action-setup-poetry-environment). The action can be used on its own, without adopting the reusable workflows.

```yaml
- name: "Setup environment"
  uses: "networktocode/github-reusable-workflows/.github/actions/setup-poetry-environment@v1"
  with:
    poetry-version: "2.5.2"
    python-version: "3.12"
    poetry-install-options: "--only dev"
```

The cache key is:

```text
${{ runner.os }}-poetry-${{ steps.python-setup.outputs.python-version }}-${{ hashFiles('./poetry.lock') }}${{ inputs.cache-version }}
```

A changed `poetry.lock`, a different exact Python version or a new `cache-version` invalidates the cache and a fresh environment is installed and saved.

## Inputs

| Input | Default | Purpose |
| --- | --- | --- |
| `python-version` | `"3.11"` | Python version passed to `actions/setup-python`. |
| `poetry-version` | `""` (latest) | Poetry version installed with `pipx`, e.g. `2.5.2`. Versions `1.x` also get a compatible `virtualenv` plugin. |
| `poetry-install-options` | `"--only dev"` | Options appended to `poetry install`. |
| `cache-version` | `""` | Extra string appended to the cache key to force a fresh environment. |
| `use-cache` | `"true"` | `"false"` skips restoring and saving the virtualenv cache. The release workflows set it so a cache written by another run cannot reach a published package. |

## Outputs

| Output | Purpose |
| --- | --- |
| `cache-used` | `true` when the virtualenv was restored from cache, empty otherwise. |
| `python-version` | Exact Python version installed, e.g. `3.12.4`. |

## Migrating from `gh-action-setup-poetry-environment`

The action was imported from `networktocode/gh-action-setup-poetry-environment` at `v7.2` and keeps the same inputs, outputs, defaults and cache key. Migrating from `v7` is a one-line change to each `uses:` line:

```yaml
# Before
uses: "networktocode/gh-action-setup-poetry-environment@v7"

# After
uses: "networktocode/github-reusable-workflows/.github/actions/setup-poetry-environment@v1"
```

The `with:` inputs stay the same. Because the cache key is unchanged, the first run after migrating reuses the existing virtualenv cache.

Differences from `v7.2`:

- Inputs reach the shell through environment variables rather than being pasted into the script, so a value cannot inject shell commands.
- `actions/setup-python` and `actions/cache` are pinned to commit SHAs and kept current by Dependabot in this repository.
- The new optional `use-cache` input can turn the cache off; it defaults to `"true"`, which matches the old behavior.
- The "Add poetry to PATH" step no longer fails when the action runs more than once in the same job.

Callers on `v6` or older also pick up the changes made in those releases of the old action. Check that the job's Python version is still supported by `actions/setup-python`, and that any `poetry-install-options` still work with the Poetry version in use.

The old repository's tags keep working while callers migrate, so nothing breaks before a repository moves.

## Versioning

The action is released together with the reusable workflows in this repository and shares their version tags. Pin the floating major tag (`@v1`), or a full commit SHA with a version comment. A breaking change to the action's inputs or outputs requires a new major version, as described in the [contributing guide](../../../docs/dev/contributing.md#compatibility).
