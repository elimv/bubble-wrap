from typing import List

from bubble_wrap.errors import VersionDoesNotExist
from bubble_wrap.utils import exit_with_error, get_versions_from_artifactory, prepare_cli_parser


def main():
    parser = prepare_cli_parser()
    args = parser.parse_args()
    try:
        check_version_is_already_published(args.package_name, args.version)
    except VersionDoesNotExist as exc:
        exit_with_error(message=str(exc))


def check_version_is_already_published(package_name: str, version_string: str):
    published_versions = get_versions_from_artifactory(package_name)
    _validate_version_is_already_published(version_string, published_versions)


def _validate_version_is_already_published(
    version_string: str, published_versions: List[str]
) -> None:
    if version_string not in published_versions:
        raise VersionDoesNotExist(
            f"Version provided ({version_string}) is _not_ already published to Artifactory"
        )


if __name__ == "__main__":
    main()
