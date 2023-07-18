import io
import json
import pytest
from typing import Dict
from urllib.request import Request

from bubble_wrap.package_repository_handlers import factory
from bubble_wrap.package_repository_handlers.handlers import artifactory


@pytest.fixture
def set_artifactory_environment_variables(monkeypatch):
    monkeypatch.setenv("ARTIFACTORY_USERNAME", "user")
    monkeypatch.setenv("ARTIFACTORY_PASSWORD", "pass")


@pytest.fixture
def artifactory_existing_package_versions_response(package_name, existing_package_version_strings):
    package_version_data = {
        "uri": f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}",
        "created": "2022-06-29T20:38:34.837Z",
        "files": [],
    }
    for version_string in existing_package_version_strings[package_name]:
        package_version_data["files"].append(
            {
                "uri": f"/{version_string}/{package_name}-{version_string}-py3-none-any.whl",
                "size": 50236,
                "lastModified": "2022-05-11T15:00:39.890Z",
                "folder": False,
                "sha1": "9fe6b7dd3ee0c06837edd3bd2ba3b9baecc742bc",
                "sha2": "be8a23969cfd6034893572151ffff56179c8eba7d7a1d86d89878568124e1a2f",
            },
        )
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
    set_artifactory_environment_variables,
    mock_artifactory_http_request,
    artifactory_existing_packages_response,
    artifactory_existing_package_versions_response,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=artifactory_existing_packages_response,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=artifactory_existing_package_versions_response,
    )


@pytest.fixture
def mock_artifactory_without_target_package(
    set_artifactory_environment_variables,
    mock_artifactory_http_request,
    artifactory_existing_packages_response_without_target_package,
    artifactory_failed_package_version_response,
    package_name,
):
    mock_artifactory_http_request(
        url="https://sonder.jfrog.io/artifactory/api/storage/sonder-python/",
        body=artifactory_existing_packages_response_without_target_package,
    )
    mock_artifactory_http_request(
        url=f"https://sonder.jfrog.io/artifactory/api/storage/sonder-python/{package_name}/"
        f"?list&deep=1",
        body=artifactory_failed_package_version_response,
    )


@pytest.fixture
def artifactory_failed_package_version_response(package_name):
    body = {"errors": [{"status": 404, "message": f"Could not find sonder-python:{package_name}."}]}
    return json.dumps(body)


@pytest.fixture
def artifactory_existing_packages_response_without_target_package():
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


def test_get_packages_from_artifactory(package_name, mock_artifactory):
    artifactory_package_repository = factory("artifactory")

    packages = artifactory_package_repository.get_packages()

    expected_packages = ["other-package", package_name]
    assert set(expected_packages) == set(packages)


def test_get_version_strings_from_artifactory(package_name, mock_artifactory):
    artifactory_package_repository = factory("artifactory")

    version_strings = artifactory_package_repository.get_version_strings(package_name)

    expected_version_strings = ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"]
    assert set(expected_version_strings) == set(version_strings)


def test_get_version_strings_for_nonexistent_package_returns_empty_list(
    package_name, mock_artifactory_without_target_package
):
    artifactory_package_repository = factory("artifactory")

    version_strings = artifactory_package_repository.get_version_strings(package_name)

    expected_version_strings = []
    assert expected_version_strings == version_strings
