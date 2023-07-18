from bubble_wrap.package_repository_handlers.base import BasePackageRepository
from bubble_wrap.package_repository_handlers.handlers.artifactory import (  # noqa: F401
    ArtifactoryPackageRepository,
)
from bubble_wrap.package_repository_handlers.handlers.aws_codeartifact import (  # noqa: F401
    AwsCodeArtifactPackageRepository,
)


def factory(name):
    for subclass in BasePackageRepository.__subclasses__():
        if subclass.name == name:
            return subclass()

    raise ValueError(f"No subclass of BasePackageRepository exists with `name` '{name}'")
