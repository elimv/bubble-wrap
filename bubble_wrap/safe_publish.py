import subprocess
from typing import List

from bubble_wrap import package_repository_handlers
from bubble_wrap.check_version import check_version_is_publishable
from bubble_wrap.errors import VersionDoesNotExist, VersionError
from bubble_wrap.utils import exit_success, exit_with_error, prepare_cli_parser


def publish_package(*, poetry_publish_args: List[str]) -> None:
    args = ["poetry", "publish"] + poetry_publish_args
    subprocess.check_call(args=args)


def main():
    parser = prepare_cli_parser()
    args, unprocessed_args = parser.parse_known_args()

    package_repository = package_repository_handlers.factory(args.package_repository_handler_name)

    try:
        package_repository.check_version_is_already_published(args.package_name, args.version)
    except VersionDoesNotExist:
        pass
    else:
        exit_success(
            f"The package '{args.package_name}' with version {args.version} is already published. "
            "Will not retry."
        )

    try:
        check_version_is_publishable(
            package_repository, args.package_name, args.version, args.allow_prerelease
        )
    except VersionError as exc:
        exit_with_error(message=str(exc))

    publish_package(poetry_publish_args=unprocessed_args)
