"""
As of July 13, 2023 the moto library for mocking AWS infrastructure in unit tests
(http://docs.getmoto.org/en/latest/index.html) does not support AWS CodeArtifact.

When support is added, we should consider updating the mocking in these tests to
use moto.
"""

import pytest

from bubble_wrap.package_repository_handlers import factory


def mock_make_api_call_with_package(self, operation_name, kwarg):
    if operation_name == "ListPackages":
        return {
            "packages": [
                {"package": "other-package"},
                {"package": "package"},
            ]
        }
    elif operation_name == "ListPackageVersions":
        return {
            "versions": [
                {"version": "0.0.1"},
                {"version": "0.1.0b0"},
                {"version": "0.1.0"},
                {"version": "0.1.1"},
                {"version": "1.0.0"},
            ]
        }
    else:
        raise NotImplementedError(f"Operation {operation_name} is not implemented")


@pytest.fixture
def mock_aws_codeartifact(mocker):
    mocker.patch("botocore.client.BaseClient._make_api_call", new=mock_make_api_call_with_package)


def mock_make_api_call_missing_package(self, operation_name, kwarg):
    if operation_name == "ListPackages":
        return {
            "packages": [
                {"package": "other-package"},
            ]
        }
    elif operation_name == "ListPackageVersions" and kwarg["package"] == "package":
        response = {
            "Error": {
                "Message": f"The pypi package '{kwarg['package']}' "
                f"does not exist in repository '{kwarg['repository']}'.",
                "Code": "ResourceNotFoundException",
            },
            "ResponseMetadata": {
                "RequestId": "6bf7a314-199c-4a2b-bd00-d18cfca64841",
                "HTTPStatusCode": 404,
                "HTTPHeaders": {
                    "date": "Mon, 17 Jul 2023 22:13:31 GMT",
                    "content-type": "application/json",
                    "content-length": "142",
                    "connection": "keep-alive",
                    "x-amzn-requestid": "6bf7a314-199c-4a2b-bd00-d18cfca64841",
                    "x-amzn-errortype": "ResourceNotFoundException:"
                    "http://internal.amazon.com/coral/com.amazonaws.codeartifact.controlplane/",
                },
                "RetryAttempts": 0,
            },
            "message": f"The pypi package '{kwarg['package']}' "
            f"does not exist in repository '{kwarg['repository']}'.",
            "resourceId": f'{kwarg["package"]}',
            "resourceType": "package",
        }
        raise self.exceptions.ResourceNotFoundException(response, operation_name)
    else:
        raise NotImplementedError(f"Operation {operation_name} is not implemented")


@pytest.fixture
def mock_aws_codeartifact_without_package(mocker):
    mocker.patch(
        "botocore.client.BaseClient._make_api_call", new=mock_make_api_call_missing_package
    )


def test_get_packages_from_aws_codeartifact(package_name, mock_aws_codeartifact):
    aws_codeartifact_package_repository = factory("aws-codeartifact")

    packages = aws_codeartifact_package_repository.get_packages()

    expected_packages = ["other-package", package_name]
    assert set(expected_packages) == set(packages)


def test_get_version_strings_from_aws_codeartifact(package_name, mock_aws_codeartifact):
    aws_codeartifact_package_repository = factory("aws-codeartifact")

    version_strings = aws_codeartifact_package_repository.get_version_strings(package_name)

    expected_version_strings = ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"]
    assert set(expected_version_strings) == set(version_strings)


def test_get_version_strings_for_nonexistent_package_returns_empty_list(
    package_name, mock_aws_codeartifact_without_package
):
    aws_codeartifact_package_repository = factory("aws-codeartifact")

    version_strings = aws_codeartifact_package_repository.get_version_strings(package_name)

    expected_version_strings = []
    assert expected_version_strings == version_strings
