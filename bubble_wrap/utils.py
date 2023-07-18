import argparse
import logging
import sys
from typing import List

from bubble_wrap.errors import VersionError
from bubble_wrap.version import Version

DEFAULT_PACKAGE_REPOSITORY_HANDLER_NAME = "aws-codeartifact"


def prepare_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check if package version is valid to be published"
    )
    parser.add_argument(
        "--package-name", dest="package_name", type=str, help="Name of the package to check"
    )
    parser.add_argument("--version", dest="version", type=str, help="Version number to check")
    parser.add_argument(
        "--allow-prerelease",
        dest="allow_prerelease",
        action="store_true",
        help="Allow pre-release versions",
    )
    parser.add_argument(
        "--package-repository-handler",
        dest="package_repository_handler_name",
        type=str,
        help="Type of python package repository. This sets the handler to use.",
        default=DEFAULT_PACKAGE_REPOSITORY_HANDLER_NAME,
    )

    return parser


def get_versions_for_valid_version_strings(version_strings: List[str]) -> List[Version]:
    versions = []
    for version_string in version_strings:
        try:
            version = Version.from_version_string(version_string)
        except VersionError:
            # Ignore previously published packages that don't adhere to current requirements
            logging.warning(
                f"Existing package version '{version_string}' does not meet bubble-wrap's "
                f"requirements for version string formats so it will be ignored"
            )
        else:
            versions.append(version)
    return versions


def exit_with_error(message: str) -> None:
    sys.stderr.write(message + "\n")
    sys.exit(1)


def exit_success(message) -> None:
    sys.stdout.write(message + "\n")
    sys.exit(0)


def check_package_has_previously_been_published(
    package_name: str, published_packages: List[str]
) -> bool:
    return package_name in published_packages
