import inspect
import io
import json
import os
import pytest
import sys
from typing import Callable, List, NamedTuple

from bubble_wrap import utils


class Result(NamedTuple):
    exit_code: int
    stdout: str
    stderr: str


@pytest.fixture
def runner(monkeypatch):
    def run_check_version(func: Callable, args: List[str]) -> Result:
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        monkeypatch.setattr(sys, "stderr", output_buffer)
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


@pytest.fixture(autouse=True)
def set_environment_variables(monkeypatch):
    monkeypatch.setenv("ARTIFACTORY_USERNAME", "user")
    monkeypatch.setenv("ARTIFACTORY_PASSWORD", "pass")


@pytest.fixture
def package_name():
    return "package"


@pytest.fixture
def existing_package_versions():
    package_version_data = {
        "uri": "https://sonder.jfrog.io/artifactory/api/storage/sonder-python/package",
        "created": "2022-06-29T20:38:34.837Z",
        "files": [
            {
                "uri": "/0.0.1/package-0.0.1-py3-none-any.whl",
                "size": 50236,
                "lastModified": "2022-05-11T15:00:39.890Z",
                "folder": False,
                "sha1": "9fe6b7dd3ee0c06837edd3bd2ba3b9baecc742bc",
                "sha2": "be8a23969cfd6034893572151ffff56179c8eba7d7a1d86d89878568124e1a2f",
            },
            {
                "uri": "/0.1.0b0/package-0.1.0b0-py3-none-any.whl",
                "size": 36377,
                "lastModified": "2022-05-11T02:48:25.234Z",
                "folder": False,
                "sha1": "fbecfbb29d3b37b8f5bb464b6b71f1b2f32b1de0",
                "sha2": "4c1e5371aec813a9483e5c503988c7270b1aca04b3f1b57802e9548fb7ac475e",
            },
            {
                "uri": "/0.1.0/package-0.1.0-py3-none-any.whl",
                "size": 52975,
                "lastModified": "2022-05-24T21:57:45.891Z",
                "folder": False,
                "sha1": "9a38bd7b09527de25b8a284116e8ac5d708f1add",
                "sha2": "f3a103fa8cd8aa7d362711101d59a0c2f633d91f25d5099eeee407fc3640ae9e",
            },
            {
                "uri": "/0.1.1/package-0.1.1-py3-none-any.whl",
                "size": 52974,
                "lastModified": "2022-05-26T19:31:40.127Z",
                "folder": False,
                "sha1": "6447c7d1e9690988fd3071660b14cdb439544d04",
                "sha2": "7179c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
            },
            {
                "uri": "/1.0.0/package-1.0.0-py3-none-any.whl",
                "size": 52974,
                "lastModified": "2022-05-26T19:31:40.127Z",
                "folder": False,
                "sha1": "6447c7d1e9690988fd3071660b14cdb439544d04",
                "sha2": "7179c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
            },
        ],
    }
    return package_version_data


@pytest.fixture(autouse=True)
def mock_artifactory_http_request(mocker):
    def set_response(package_versions):
        package_versions_json = json.dumps(package_versions)

        def create_fresh_urlopen_response(*args, **kwargs):
            buffer = io.StringIO(package_versions_json)
            return buffer

        mocker.patch.object(
            utils.urllib.request, "urlopen", side_effect=create_fresh_urlopen_response
        )

    return set_response
