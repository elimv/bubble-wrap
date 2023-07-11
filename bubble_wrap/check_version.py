import re
from typing import List, Pattern

from bubble_wrap import package_repository_handlers
from bubble_wrap.errors import VersionError
from bubble_wrap.package_repository_handlers import BasePackageRepository
from bubble_wrap.utils import (
    check_package_has_previously_been_published,
    exit_with_error,
    prepare_cli_parser,
)
from bubble_wrap.version import Version


def main():
    parser = prepare_cli_parser()
    args = parser.parse_args()

    package_repository = package_repository_handlers.factory(args.package_repository_handler_name)
    try:
        check_version_is_publishable(
            package_repository, args.package_name, args.version, args.allow_prerelease
        )
    except VersionError as exc:
        exit_with_error(message=str(exc))


def check_version_is_publishable(
    package_repository: BasePackageRepository,
    package_name: str,
    version_string: str,
    allow_prerelease: bool,
) -> None:
    _validate_version_number(version_string, allow_prerelease=allow_prerelease)
    _validate_version_is_not_all_zeros(version_string)
    version = Version.from_version_string(version_string)

    published_packages = package_repository.get_packages()
    if check_package_has_previously_been_published(package_name, published_packages):
        published_versions = package_repository.get_versions(package_name)
        if _has_at_least_one_regular_release(published_versions):
            _validate_version_has_immediate_predecessor(version, published_versions)


def _validate_version_number(version_string: str, allow_prerelease: bool = False) -> None:
    version = Version.from_version_string(version_string)
    if version.is_prerelease_version and not allow_prerelease:
        raise VersionError("Prerelease versions must be explicitly allowed")


def _validate_version_is_not_all_zeros(version_string: str) -> None:
    if version_string == "0.0.0":
        raise VersionError("Version where major, minor, and patch are all zeros is not valid")


def _has_at_least_one_regular_release(published_versions: List[Version]) -> bool:
    regular_releases = _filter_out_prereleases(published_versions)
    return len(regular_releases) > 0


def _filter_out_prereleases(published_versions: List[Version]) -> List[Version]:
    regular_releases = [
        version for version in published_versions if not version.is_prerelease_version
    ]
    return regular_releases


def _validate_version_has_immediate_predecessor(
    version: Version, published_versions: List[Version]
) -> None:
    pattern = _get_predecessor_pattern(version)
    if not _has_valid_previous_version(pattern, published_versions):
        published_version_strings = [str(version) for version in published_versions]
        raise VersionError(
            f"Could not find an immediate predecessor to version provided ({str(version)}). "
            f"Checked published versions {published_version_strings} "
            f"with regular expression pattern {pattern}"
        )


def _get_predecessor_pattern(version: Version) -> Pattern[str]:
    if version.is_subsequent_prerelease_version:
        pattern = re.compile(
            rf"{version.major}\.{version.minor}\.{version.patch}"  # type: ignore
            rf"{version.prerelease_type}{version.prerelease_number - 1}"
        )
    elif version.is_new_patch_version:
        pattern = re.compile(rf"{version.major}\.{version.minor}\.{version.patch-1}")
    elif version.is_new_minor_version:
        pattern = re.compile(rf"{version.major}\.{version.minor-1}\.\d+")
    elif version.is_new_major_version:
        pattern = re.compile(rf"{version.major-1}\.\d+\.\d+")
    else:
        raise ValueError(
            f"Not a valid version_string ({str(version)}). "
            f"This should not be possible if "
            f"`_validate_version_is_regular_release` was already called!"
        )
    return pattern


def _validate_version_is_not_already_published(
    version_string: str, published_versions: List[str]
) -> None:
    if version_string in published_versions:
        raise VersionError(
            f"Version provided ({version_string}) is already published to Artifactory"
        )


def _has_valid_previous_version(pattern: Pattern, published_versions: List[Version]) -> bool:
    for version in published_versions:
        if version.matches(pattern):
            return True
    return False


if __name__ == "__main__":
    main()
