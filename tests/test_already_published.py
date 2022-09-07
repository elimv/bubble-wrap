import pytest

from bubble_wrap import already_published


@pytest.mark.parametrize(
    "mocked_artifactory_fixture_name",
    [
        "mock_artifactory",
        "mock_artifactory_with_invalid_version",
    ],
)
@pytest.mark.parametrize("version_number", ["0.0.1", "0.1.0", "1.0.0"])
def test_already_published_succeeds_if_version_already_exists(
    runner, package_name, version_number, mocked_artifactory_fixture_name, request
):
    _ = request.getfixturevalue(mocked_artifactory_fixture_name)
    result = runner(
        func=already_published.main,
        args=[f"--package-name={package_name}", f"--version={version_number}"],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "mocked_artifactory_fixture_name",
    [
        "mock_artifactory",
        "mock_artifactory_with_only_invalid_versions",
        "mock_artifactory_with_invalid_version",
    ],
)
@pytest.mark.parametrize(
    "version_number",
    ["0.0.2", "0.2.0", "2.0.0", "5.0.0"],
)
def test_already_published_fails_if_version_is_not_published(
    runner,
    package_name,
    version_number,
    mocked_artifactory_fixture_name,
    request,
):
    _ = request.getfixturevalue(mocked_artifactory_fixture_name)
    result = runner(
        func=already_published.main,
        args=[f"--package-name={package_name}", f"--version={version_number}"],
    )
    assert result.exit_code != 0
    assert (
        f"Version provided ({version_number}) is not already published to Artifactory"
        == result.stderr.strip()
    )


@pytest.mark.parametrize(
    "version_number",
    ["0.0.1", "0.1.0", "0.1.1", "1.0.0", "0.0.2", "0.1.2", "0.2.0", "1.0.1", "1.1.0", "2.0.0"],
)
def test_already_published_fails_if_package_has_never_been_published(
    runner, package_name, version_number, mock_artifactory_without_target_package
):
    result = runner(
        func=already_published.main,
        args=[f"--package-name={package_name}", f"--version={version_number}"],
    )
    assert result.exit_code != 0
    assert "Package has no published versions in Artifactory" == result.stderr.strip()


def test_already_published_succeeds_if_invalid_version_already_exists(
    runner, package_name, mock_artifactory_with_invalid_version
):
    version_number = "0.1.2dev0"
    result = runner(
        func=already_published.main,
        args=[f"--package-name={package_name}", f"--version={version_number}"],
    )
    assert result.exit_code == 0
