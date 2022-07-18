import re
from typing import List, Pattern

from bubble_wrap.errors import VersionError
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
        check_version_is_publishable(args.package_name, args.version, args.allow_prerelease)
    except VersionError as exc:
        exit_with_error(message=str(exc))


def check_version_is_publishable(
    package_name: str, version_string: str, allow_prerelease: bool
) -> None:
    _validate_version_number(version_string, allow_prerelease=allow_prerelease)
    _validate_version_is_not_all_zeros(version_string)

    published_packages = get_packages_published_in_artifactory()
    if check_package_has_previously_been_published(package_name, published_packages):
        published_versions = get_versions_from_artifactory(package_name)
        if _has_at_least_one_regular_release(published_versions):
            _validate_version_has_immediate_predecessor(version_string, published_versions)


def _validate_version_number(version_string: str, allow_prerelease: bool = False) -> None:
    version = Version.from_version_string(version_string)
    if version.is_prerelease_version and not allow_prerelease:
        raise VersionError("Prerelease versions must be explicitly allowed")


def _validate_version_is_not_all_zeros(version_string: str) -> None:
    if version_string == "0.0.0":
        raise VersionError("Version where major, minor, and patch are all zeros is not valid")


def _has_at_least_one_regular_release(published_versions: List[str]) -> bool:
    regular_releases = _filter_out_prereleases(published_versions)
    return len(regular_releases) > 0


def _filter_out_prereleases(published_versions: List[str]) -> List[str]:
    regular_releases = []
    for version_string in published_versions:
        version = Version.from_version_string(version_string)
        if not version.is_prerelease_version:
            regular_releases.append(version_string)
    return regular_releases


def _validate_version_has_immediate_predecessor(
    version_string: str, published_versions: List[str]
) -> None:
    pattern = _get_predecessor_pattern(version_string)
    if not _has_valid_previous_version(pattern, published_versions):
        raise VersionError(
            f"Could not find an immediate predecessor to version provided ({version_string}). "
            f"Checked published versions {published_versions} "
            f"with regular expression pattern {pattern}"
        )


def _get_predecessor_pattern(version_string: str) -> Pattern[str]:
    version = Version.from_version_string(version_string)
    if version.is_subsequent_prerelease_version:
        pattern = re.compile(
            rf"{version.major}\.{version.minor}\.{version.patch}"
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
            f"Not a valid version_string ({version_string}). "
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


def _has_valid_previous_version(pattern: Pattern, published_versions: List[str]) -> bool:
    for version in published_versions:
        if pattern.fullmatch(version):
            return True
    return False


if __name__ == "__main__":
    main()
