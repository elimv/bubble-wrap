import inspect
import io
import os
import pytest
import random
import string
import sys
from typing import Callable, Dict, List, NamedTuple

from bubble_wrap.package_repository_handlers import BasePackageRepository

VALID_CHARACTERS = string.ascii_uppercase + string.digits
LENGTH = 8


def _make_random_name():
    random_characters = (random.SystemRandom().choice(VALID_CHARACTERS) for _ in range(LENGTH))
    random_name = "mock_" + "".join(random_characters)
    return random_name


class Result(NamedTuple):
    exit_code: int
    stdout: str
    stderr: str


@pytest.fixture
def runner(monkeypatch):
    def run_check_version(func: Callable, args: List[str]) -> Result:
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        monkeypatch.setattr(sys, "stdout", output_buffer)
        monkeypatch.setattr(sys, "stderr", error_buffer)
        script_name = os.path.basename(inspect.getfile(func))
        monkeypatch.setattr(sys, "argv", [script_name] + args)
        try:
            func()
        except SystemExit as exc:
            exit_code = exc.code if isinstance(exc.code, int) else 1
        else:
            exit_code = 0

        return Result(
            exit_code=exit_code, stdout=output_buffer.getvalue(), stderr=error_buffer.getvalue()
        )

    return run_check_version


@pytest.fixture
def package_name():
    return "package"


@pytest.fixture
def existing_package_version_strings(package_name):
    return {package_name: ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"]}


@pytest.fixture
def existing_packages(package_name):
    return [package_name, "other-package"]


@pytest.fixture
def mock_package_repository_factory():
    def create_mock_package_repository_class(
        packages: List[str], version_strings: Dict[str, List[str]]
    ):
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

    return create_mock_package_repository_class
