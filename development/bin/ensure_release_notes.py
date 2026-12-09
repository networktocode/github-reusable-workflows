"""Ensure that release notes exist for a given version.

This script will do the following:
    Ensure a release notes file exists at `docs/admin/release_notes/version_{version}.md`.
    Ensure the `pyproject.toml` `tool.towncrier.filename` is updated to reference the release notes file.

It shouldn't be necessary to run this file manually. It is automatically called by `invoke generate-release-notes`.

Example:
    $ python ensure_release_notes.py --version '1.1'
"""

import argparse
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent.parent


def release_notes_pyproject_toml(version):
    """Update the pyproject.toml file to set the towncrier filename for the given version."""
    pyproject_file = REPO_ROOT / "pyproject.toml"
    release_notes_line = f'filename = "docs/admin/release_notes/version_{version}.md"'

    # Edit the line in place rather than load and dump the TOML, which would drop comments and formatting.
    new_pyproject_content = []
    in_towncrier_section = False
    changed = False
    for line in pyproject_file.read_text().splitlines():
        if line.strip().startswith("["):
            in_towncrier_section = line.strip() == "[tool.towncrier]"
        elif in_towncrier_section and line.strip().startswith("filename") and line.strip() != release_notes_line:
            line = release_notes_line
            changed = True
        new_pyproject_content.append(line)

    if changed:
        pyproject_file.write_text("\n".join(new_pyproject_content) + "\n")
        # Remind the user to update the release notes file.
        print(
            "\033[33mRemember to update the Release Overview section in the release notes file: "
            f"docs/admin/release_notes/version_{version}.md\033[0m"
        )


def ensure_release_notes_file(version):
    """Ensure that the release notes file for the given version exists."""
    release_notes_file = REPO_ROOT / "docs" / "admin" / "release_notes" / f"version_{version}.md"
    if not release_notes_file.exists():
        # Create a new release notes file with a basic template from towncrier_header.txt
        towncrier_header = Path(__file__).parent.parent / "towncrier_header.txt"
        release_notes_file.write_text(towncrier_header.read_text().format(version=version))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ensure release notes exist for a given version.")
    parser.add_argument("--version", required=True, help="The major.minor version number (e.g. 1.1)")
    args = parser.parse_args()
    ensure_release_notes_file(args.version)
    release_notes_pyproject_toml(args.version)
