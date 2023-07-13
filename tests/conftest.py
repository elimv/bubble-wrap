import inspect
import io
import json
import os
import pytest
import sys
from typing import Callable, Dict, List, NamedTuple
from urllib.request import Request

from bubble_wrap.package_repository_handlers import artifactory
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


@pytest.fixture(autouse=True)
def set_environment_variables(monkeypatch):
    monkeypatch.setenv("ARTIFACTORY_USERNAME", "user")
    monkeypatch.setenv("ARTIFACTORY_PASSWORD", "pass")


@pytest.fixture
def package_name():
    return "package"


@pytest.fixture
def package_version_data(package_name):
    package_version_data = {
        "uri": f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}",
        "created": "2022-06-29T20:38:34.837Z",
        "files": [
            {
                "uri": f"/0.0.1/{package_name}-0.0.1-py3-none-any.whl",
                "size": 50236,
                "lastModified": "2022-05-11T15:00:39.890Z",
                "folder": False,
                "sha1": "9fe6b7dd3ee0c06837edd3bd2ba3b9baecc742bc",
                "sha2": "be8a23969cfd6034893572151ffff56179c8eba7d7a1d86d89878568124e1a2f",
            },
            {
                "uri": f"/0.1.0b0/{package_name}-0.1.0b0-py3-none-any.whl",
                "size": 36377,
                "lastModified": "2022-05-11T02:48:25.234Z",
                "folder": False,
                "sha1": "fbecfbb29d3b37b8f5bb464b6b71f1b2f32b1de0",
                "sha2": "4c1e5371aec813a9483e5c503988c7270b1aca04b3f1b57802e9548fb7ac475e",
            },
            {
                "uri": f"/0.1.0/{package_name}-0.1.0-py3-none-any.whl",
                "size": 52975,
                "lastModified": "2022-05-24T21:57:45.891Z",
                "folder": False,
                "sha1": "9a38bd7b09527de25b8a284116e8ac5d708f1add",
                "sha2": "f3a103fa8cd8aa7d362711101d59a0c2f633d91f25d5099eeee407fc3640ae9e",
            },
            {
                "uri": f"/0.1.1/{package_name}-0.1.1-py3-none-any.whl",
                "size": 52974,
                "lastModified": "2022-05-26T19:31:40.127Z",
                "folder": False,
                "sha1": "6447c7d1e9690988fd3071660b14cdb439544d04",
                "sha2": "7179c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
            },
            {
                "uri": f"/1.0.0/{package_name}-1.0.0-py3-none-any.whl",
                "size": 52974,
                "lastModified": "2022-05-26T19:31:40.127Z",
                "folder": False,
                "sha1": "6447c7d1e9690988fd3071660b14cdb439544d04",
                "sha2": "7179c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
            },
        ],
    }
    return package_version_data


@pytest.fixture
def existing_package_versions(package_version_data):
    return json.dumps(package_version_data)


@pytest.fixture
def existing_package_version_strings(package_name):
    return {package_name: ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"]}


@pytest.fixture
def existing_package_versions_with_one_invalid(package_version_data, package_name):
    invalid_package_version = {
        "uri": f"/0.1.2dev0/{package_name}-0.1.2dev0-py3-none-any.whl",
        "size": 52974,
        "lastModified": "2022-05-26T19:32:40.127Z",
        "folder": False,
        "sha1": "4667c7d1e9690988fd3071660b14cdb439544d04",
        "sha2": "1719c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
    }
    package_version_data["files"].append(invalid_package_version)
    return json.dumps(package_version_data)


@pytest.fixture
def existing_package_versions_with_only_invalid_versions(package_version_data, package_name):
    invalid_package_version = {
        "uri": f"/0.1.2dev0/{package_name}-0.1.2dev0-py3-none-any.whl",
        "size": 52974,
        "lastModified": "2022-05-26T19:32:40.127Z",
        "folder": False,
        "sha1": "4667c7d1e9690988fd3071660b14cdb439544d04",
        "sha2": "1719c27600e52f8e42198953335d1e167092d9e63b64e6e122ba90ea8633aaba",
    }

    del package_version_data["files"]
    package_version_data["files"] = [invalid_package_version]

    return json.dumps(package_version_data)


@pytest.fixture
def artifactory_existing_packages_response(package_name):
    package_data = {
        "repo": "sonder-python",
        "path": "/",
        "created": "2022-03-18T02:08:08.584Z",
        "lastModified": "2022-03-18T02:08:08.584Z",
        "lastUpdated": "2022-03-18T02:08:08.584Z",
        "children": [
            {"uri": "/.pypi", "folder": True},
            {"uri": f"/{package_name}", "folder": True},
            {"uri": "/other-package", "folder": True},
        ],
        "uri": "https://sonder.jfrog.io/artifactory/api/storage/sonder-python",
    }
    return json.dumps(package_data)


@pytest.fixture
def existing_packages(package_name):
    return [package_name, "other-package"]


@pytest.fixture
def mock_artifactory_http_request(mocker):
    canned_responses: Dict[str, str] = {}

    def create_fresh_urlopen_response(*args, **kwargs):
        url_arg = kwargs.get("url", args[0])
        if isinstance(url_arg, Request):
            request_url = url_arg.full_url
        else:
            request_url = url_arg
        body = canned_responses[request_url]
        buffer = io.StringIO(body)
        return buffer

    mocker.patch.object(
        artifactory.urllib.request,
        "urlopen",
        side_effect=create_fresh_urlopen_response,
    )

    def set_response(*, url: str, body: str) -> None:
        canned_responses[url] = body

    return set_response


@pytest.fixture
def mock_artifactory(
    mock_artifactory_http_request, existing_packages, existing_package_versions, package_name
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=existing_packages,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=existing_package_versions,
    )


@pytest.fixture
def mock_artifactory_with_invalid_version(
    mock_artifactory_http_request,
    existing_packages,
    existing_package_versions_with_one_invalid,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=existing_packages,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=existing_package_versions_with_one_invalid,
    )


@pytest.fixture
def mock_artifactory_with_only_invalid_versions(
    mock_artifactory_http_request,
    existing_packages,
    existing_package_versions_with_only_invalid_versions,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=existing_packages,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=existing_package_versions_with_only_invalid_versions,
    )


@pytest.fixture
def existing_packages_without_target_package():
    package_data = {
        "repo": "sonder-python",
        "path": "/",
        "created": "2022-03-18T02:08:08.584Z",
        "lastModified": "2022-03-18T02:08:08.584Z",
        "lastUpdated": "2022-03-18T02:08:08.584Z",
        "children": [
            {"uri": "/.pypi", "folder": True},
            {"uri": "/other-package", "folder": True},
        ],
        "uri": "https://sonder.jfrog.io/artifactory/api/storage/sonder-python",
    }
    return json.dumps(package_data)


@pytest.fixture
def failed_package_version_body(package_name):
    body = {"errors": [{"status": 404, "message": f"Could not find sonder-python:{package_name}."}]}
    return json.dumps(body)


@pytest.fixture
def mock_artifactory_without_target_package(
    mock_artifactory_http_request,
    existing_packages_without_target_package,
    failed_package_version_body,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=existing_packages_without_target_package,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=failed_package_version_body,
    )


@pytest.fixture
def existing_prerelease_package_versions(package_name):
    package_version_data = {
        "uri": f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}",
        "created": "2022-06-29T20:38:34.837Z",
        "files": [
            {
                "uri": f"/0.1.0b0/{package_name}-0.1.0b0-py3-none-any.whl",
                "size": 36377,
                "lastModified": "2022-05-11T02:48:25.234Z",
                "folder": False,
                "sha1": "fbecfbb29d3b37b8f5bb464b6b71f1b2f32b1de0",
                "sha2": "4c1e5371aec813a9483e5c503988c7270b1aca04b3f1b57802e9548fb7ac475e",
            },
        ],
    }
    return json.dumps(package_version_data)


@pytest.fixture
def mock_artifactory_with_prerelease(
    mock_artifactory_http_request,
    existing_packages,
    existing_prerelease_package_versions,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=existing_packages,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=existing_prerelease_package_versions,
    )


@pytest.fixture
def mock_package_repository_factory():
    return factory
