import abc
from typing import List

from bubble_wrap.errors import VersionDoesNotExist
from bubble_wrap.utils import (
    check_package_has_previously_been_published,
    get_versions_for_valid_version_strings,
)
from bubble_wrap.version import Version


class BasePackageRepository(abc.ABC):
    name: str

    @abc.abstractmethod
    def get_packages(self) -> List[str]:
        pass

    @abc.abstractmethod
    def get_version_strings(self, package_name: str) -> List[str]:
        pass

    def get_versions(self, package_name: str) -> List[Version]:
        version_strings = self.get_version_strings(package_name)
        versions = get_versions_for_valid_version_strings(version_strings)
        return versions

    def check_version_is_already_published(self, package_name: str, version_string: str) -> None:
        self._validate_package_exists(package_name)
        published_version_strings = self.get_version_strings(package_name)
        self._validate_version_is_published(version_string, published_version_strings)

    def _validate_package_exists(self, package_name: str) -> None:
        published_packages = self.get_packages()
        if not check_package_has_previously_been_published(package_name, published_packages):
            raise VersionDoesNotExist("Package has no published versions")

    @staticmethod
    def _validate_version_is_published(
        version_string: str, published_version_strings: List[str]
    ) -> None:
        if version_string not in published_version_strings:
            raise VersionDoesNotExist(
                f"Version provided ({version_string}) is not already published"
            )
