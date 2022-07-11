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

VERSION_PATTERN_RE = re.compile(r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")


def main():
    parser = prepare_cli_parser()
    args = parser.parse_args()
    try:
        check_version_is_publishable(args.package_name, args.version)
    except VersionError as exc:
        exit_with_error(message=str(exc))


def check_version_is_publishable(package_name: str, version_string: str):
    _validate_version_is_regular_release(version_string)
    _validate_version_is_not_all_zeros(version_string)

    published_packages = get_packages_published_in_artifactory()
    if check_package_has_previously_been_published(package_name, published_packages):
        published_versions = get_versions_from_artifactory(package_name)
        _validate_version_has_immediate_predecessor(version_string, published_versions)


def _validate_version_is_regular_release(version_string: str) -> None:
    match = VERSION_PATTERN_RE.fullmatch(version_string)
    if match is None:
        raise VersionError(
            f"Only regular releases are considered valid. "
            f"Expected format is <major>.<minor>.<patch>. Got: {version_string}"
        )


def _validate_version_is_not_all_zeros(version_string: str) -> None:
    if version_string == "0.0.0":
        raise VersionError("Version where major, minor, and patch are all zeros is not valid")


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


def _get_predecessor_pattern(version_string: str) -> Pattern:
    major, minor, patch = _parse_version(version_string)

    if _is_new_patch_version(version_string):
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


def _parse_version(version_string):
    match = VERSION_PATTERN_RE.fullmatch(version_string)
    major = int(match.group("major"))
    minor = int(match.group("minor"))
    patch = int(match.group("patch"))
    return major, minor, patch


def _is_new_patch_version(version_string):
    major, minor, patch = _parse_version(version_string)
    return patch > 0


def _is_new_minor_version(version_string):
    major, minor, patch = _parse_version(version_string)
    return minor > 0 and patch == 0


def _is_new_major_version(version_string):
    major, minor, patch = _parse_version(version_string)
    return major > 0 and minor == 0 and patch == 0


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
