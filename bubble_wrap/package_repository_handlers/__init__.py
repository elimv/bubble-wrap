from bubble_wrap.package_repository_handlers.artifactory import (  # noqa: F401
    ArtifactoryPackageRepository,
)
from bubble_wrap.package_repository_handlers.base import BasePackageRepository


def factory(name):
    subclasses = BasePackageRepository.__subclasses__()
    for cls in subclasses:
        if cls.name == name:
            return cls()

    raise ValueError(f"No subclass of BasePackageRepository exists with `name` '{name}'")
