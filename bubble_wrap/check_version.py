import re
from typing import List, Match, Optional, Pattern, Tuple

from bubble_wrap.errors import VersionError
from bubble_wrap.utils import (
    check_package_has_previously_been_published,
    exit_with_error,
    get_packages_published_in_artifactory,
    get_versions_from_artifactory,
    prepare_cli_parser,
)

VERSION_PATTERN_RE = re.compile(
    r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
    r"(?:(?P<prerelease_type>a|b|(?:rc))(?P<prerelease_number>\d+))?$"
)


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
    _ = _match_version(version_string)
    if _is_prerelease_version(version_string) and not allow_prerelease:
        raise VersionError("Prerelease versions must be explicitly allowed")


def _match_version(version_string: str) -> Match[str]:
    match = VERSION_PATTERN_RE.fullmatch(version_string)
    if match is None:
        raise VersionError(
            f"Version string '{version_string}' does not match expected pattern. "
            "Expected format is '<major>.<minor>.<patch>[<pre-release>]' "
            "where prerelease is '{a|b|rc}<number>'"
        )
    return match


def _validate_version_is_not_all_zeros(version_string: str) -> None:
    if version_string == "0.0.0":
        raise VersionError("Version where major, minor, and patch are all zeros is not valid")


def _has_at_least_one_regular_release(published_versions: List[str]) -> bool:
    regular_releases = _filter_out_prereleases(published_versions)
    return len(regular_releases) > 0


def _filter_out_prereleases(published_packages: List[str]) -> List[str]:
    regular_releases = [
        package for package in published_packages if not _is_prerelease_version(package)
    ]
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
    major, minor, patch, prerelease_type, prerelease_number = _parse_version(version_string)

    if (
        _is_prerelease_version(version_string)
        and prerelease_number is not None
        and prerelease_number > 0
    ):
        pattern = re.compile(rf"{major}\.{minor}\.{patch}{prerelease_type}{prerelease_number - 1}")
    elif _is_new_patch_version(version_string):
        pattern = re.compile(rf"{major}\.{minor}\.{patch-1}")
    elif _is_new_minor_version(version_string):
        pattern = re.compile(rf"{major}\.{minor-1}\.\d+")
    elif _is_new_major_version(version_string):
        pattern = re.compile(rf"{major-1}\.\d+\.\d+")
    else:
        raise ValueError(
            f"Not a valid version_string ({version_string}). "
            f"This should not be possible if "
            f"`_validate_version_is_regular_release` was already called!"
        )
    return pattern


def _parse_version(version_string: str) -> Tuple[int, int, int, Optional[str], Optional[int]]:
    match = _match_version(version_string)
    major = int(match.group("major"))
    minor = int(match.group("minor"))
    patch = int(match.group("patch"))
    prerelease_type = match.group("prerelease_type")
    prerelease_number = match.group("prerelease_number")
    if prerelease_number is not None:
        prerelease_number = int(prerelease_number)
    return major, minor, patch, prerelease_type, prerelease_number


def _is_new_patch_version(version_string: str) -> bool:
    major, minor, patch, prerelease_type, prerelease_number = _parse_version(version_string)
    return patch > 0


def _is_new_minor_version(version_string: str) -> bool:
    major, minor, patch, prerelease_type, prerelease_number = _parse_version(version_string)
    return minor > 0 and patch == 0


def _is_new_major_version(version_string: str) -> bool:
    major, minor, patch, prerelease_type, prerelease_number = _parse_version(version_string)
    return major > 0 and minor == 0 and patch == 0


def _is_prerelease_version(version_string: str) -> bool:
    major, minor, patch, prerelease_type, prerelease_number = _parse_version(version_string)
    return prerelease_type is not None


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
