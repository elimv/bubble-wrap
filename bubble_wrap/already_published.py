from typing import List

from bubble_wrap.errors import VersionDoesNotExist
from bubble_wrap.utils import (
    check_package_has_previously_been_published,
    exit_with_error,
    get_packages_published_in_artifactory,
    get_versions_from_artifactory,
    prepare_cli_parser,
)
from bubble_wrap.version import Version


def main():
    parser = prepare_cli_parser()
    args = parser.parse_args()
    try:
        check_version_is_already_published(args.package_name, args.version)
    except VersionDoesNotExist as exc:
        exit_with_error(message=str(exc))


def check_version_is_already_published(package_name: str, version_string: str):
    _validate_package_exists_in_artifactory(package_name)
    published_versions = get_versions_from_artifactory(package_name)
    _validate_version_is_already_published(version_string, published_versions)


def _validate_package_exists_in_artifactory(package_name: str) -> None:
    published_packages = get_packages_published_in_artifactory()
    if not check_package_has_previously_been_published(package_name, published_packages):
        raise VersionDoesNotExist("Package has no published versions in Artifactory")


def _validate_version_is_already_published(
    version_string: str, published_versions: List[Version]
) -> None:
    published_version_strings = [str(version) for version in published_versions]
    if version_string not in published_version_strings:
        raise VersionDoesNotExist(
            f"Version provided ({version_string}) is not already published to Artifactory"
        )


if __name__ == "__main__":
    main()
