from bubble_wrap import package_repository_handlers
from bubble_wrap.errors import VersionDoesNotExist
from bubble_wrap.utils import exit_with_error, prepare_cli_parser


def main():
    parser = prepare_cli_parser()
    args = parser.parse_args()

    package_repository = package_repository_handlers.factory(args.package_repository_handler_name)
    try:
        package_repository.check_version_is_already_published(args.package_name, args.version)
    except VersionDoesNotExist as exc:
        exit_with_error(message=str(exc))


if __name__ == "__main__":
    main()
