"""
As of July 13, 2023 the moto library for mocking AWS infrastructure in unit tests
(http://docs.getmoto.org/en/latest/index.html) does not support AWS CodeArtifact.

When support is added, we should consider updating the mocking in these tests to
use moto.
"""
import pytest

from bubble_wrap.package_repository_handlers import factory


def mock_make_api_call(self, operation_name, kwarg):
    if operation_name == "ListPackages":
        return {
            "packages": [
                {"package": "other-package"},
                {"package": "package"},
            ]
        }
    elif operation_name == "ListPackageVersions":
        return {"versions": ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"]}
    else:
        raise NotImplementedError(f"Operation {operation_name} is not implemented")


@pytest.fixture
def mock_aws_codeartifact(mocker):
    mocker.patch("botocore.client.BaseClient._make_api_call", new=mock_make_api_call)
    return None


def test_get_packages_from_aws_codeartifact(package_name, mock_aws_codeartifact):
    aws_codeartifact_package_repository = factory("aws-codeartifact")

    packages = aws_codeartifact_package_repository.get_packages()

    expected_packages = ["other-package", package_name]
    assert set(expected_packages) == set(packages)
