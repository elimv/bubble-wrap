import random
import string
from typing import Dict, List

from bubble_wrap.package_repository_handlers import BasePackageRepository

VALID_CHARACTERS = string.ascii_uppercase + string.digits
LENGTH = 8


def _make_random_name():
    random_characters = (random.SystemRandom().choice(VALID_CHARACTERS) for _ in range(LENGTH))
    random_name = "mock_" + "".join(random_characters)
    return random_name


def mock_package_repository_factory(packages: List[str], version_strings: Dict[str, List[str]]):
    random_name = _make_random_name()

    class MockPackageRepository(BasePackageRepository):
        name = random_name
        _packages: List[str] = packages
        _version_strings: Dict[str, List[str]] = version_strings

        def get_packages(self) -> List[str]:
            return self._packages

        def get_version_strings(self, package_name: str) -> List[str]:
            return self._version_strings.get(package_name, [])

    return MockPackageRepository
