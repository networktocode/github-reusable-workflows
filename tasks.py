"""Tasks for use with Invoke.

A slim version of the cookiecutter-ntc python cookie's tasks.py. This repository contains only YAML, so there is no
project image: yamllint runs from the Poetry environment, and actionlint and zizmor run from the same image digests
that CI uses, read from .github/workflows/_ci.yml.
"""

from pathlib import Path

import yaml
from invoke import Collection
from invoke import task as invoke_task

CI_WORKFLOW = Path(__file__).parent / ".github" / "workflows" / "_ci.yml"
EXAMPLES_GLOB = "examples/*/*.yml"

namespace = Collection("github_reusable_workflows")
namespace.configure(
    {
        "github_reusable_workflows": {
            "pwd": Path(__file__).parent,
        }
    }
)


# pylint: disable=keyword-arg-before-vararg
def task(function=None, *args, **kwargs):
    """Task decorator to override the default Invoke task decorator and add each task to the invoke namespace."""

    def task_wrapper(function=None):
        """Wrapper around invoke.task to add the task to the namespace as well."""
        if args or kwargs:
            task_func = invoke_task(*args, **kwargs)(function)
        else:
            task_func = invoke_task(function)
        namespace.add_task(task_func)
        return task_func

    if function:
        # The decorator was called with no arguments
        return task_wrapper(function)
    # The decorator was called with arguments
    return task_wrapper


def ci_image(job, variable):
    """Return the image digest that a CI job pins in its `env`, so local runs match CI exactly."""
    with CI_WORKFLOW.open(encoding="utf-8") as ci_file:
        return yaml.safe_load(ci_file)["jobs"][job]["env"][variable]


def docker_run(context, image, command):
    """Run a shell command in a linter image with the repository mounted at /repo."""
    pwd = context.github_reusable_workflows.pwd
    print(f"DOCKER - Running command: {command} image: {image}")
    return context.run(
        f'docker run --rm -v "{pwd}:/repo" -w /repo --entrypoint sh "{image}" -c "{command}"',
        pty=True,
    )


# ------------------------------------------------------------------------------
# ENVIRONMENT
# ------------------------------------------------------------------------------
@task(
    help={
        "check": "If enabled, check that poetry.lock is consistent with pyproject.toml instead of relocking. (default: disabled)"
    }
)
def lock(context, check=False):
    """Generate poetry.lock, or check that it is up to date."""
    context.run(f"poetry {'check --lock' if check else 'lock'}", pty=True)


# ------------------------------------------------------------------------------
# RELEASE
# ------------------------------------------------------------------------------
@task(
    help={
        "version": "Version of the reusable workflows to generate the release notes for, without the `v` (e.g. `1.1.0`).",
        "date": "Date of the release (default: today).",
        "keep": "Keep existing release notes files. Useful for testing. (default: False).",
    }
)
def generate_release_notes(context, version, date="", keep=False):
    """Generate Release Notes using Towncrier."""
    # pyproject.toml holds a placeholder version, so the release version must always be given.
    command = f"poetry run towncrier build --version {version}"
    if date:
        command += f" --date {date}"
    command += " --keep" if keep else " --yes"

    version_major_minor = ".".join(version.split(".")[:2])
    context.run(f"poetry run python development/bin/ensure_release_notes.py --version {version_major_minor}")
    context.run(command)


# ------------------------------------------------------------------------------
# LINTERS
# ------------------------------------------------------------------------------
@task
def yamllint(context):
    """Run yamllint to validate formatting adheres to NTC defined YAML standards."""
    context.run("yamllint --strict .", pty=True)


@task
def actionlint(context):
    """Run actionlint (with shellcheck) over the workflows, the composite action and the caller examples."""
    image = ci_image("actionlint", "ACTIONLINT_IMAGE")
    docker_run(context, image, "actionlint -color")
    # The caller examples live outside .github/workflows, so lint them explicitly.
    docker_run(context, image, f"actionlint -color {EXAMPLES_GLOB}")


@task(
    help={
        "output_format": "zizmor output format, e.g. `plain` or `github`. (default: `plain`)",
    }
)
def zizmor(context, output_format="plain"):
    """Run zizmor to audit the workflows, the composite action and the caller examples for security problems."""
    image = ci_image("zizmor", "ZIZMOR_IMAGE")
    # zizmor only discovers workflows under .github/, so the caller examples are passed as files.
    docker_run(context, image, f"zizmor --offline --format={output_format} .github {EXAMPLES_GLOB}")


@task
def tests(context):
    """Run every check that CI runs, from fastest to slowest."""
    print("Running poetry check...")
    lock(context, check=True)
    print("Running yamllint...")
    yamllint(context)
    print("Running actionlint...")
    actionlint(context)
    print("Running zizmor...")
    zizmor(context)
    print("All tests have passed!")

