import inspect
import io
import os
import pytest
import sys
from typing import Callable, List, NamedTuple

from tests.package_repository_handlers.mock_package_repository import (
    mock_package_repository_factory as factory,
)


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
            exit_code = exc.code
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
    return factory
