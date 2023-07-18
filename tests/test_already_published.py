import pytest

from bubble_wrap import already_published


@pytest.mark.parametrize("additional_version_strings", [[""], ["0.1.2dev0"]])
@pytest.mark.parametrize("version_number", ["0.0.1", "0.1.0", "1.0.0"])
def test_already_published_succeeds_if_version_already_exists(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
    additional_version_strings,
):
    existing_package_version_strings[package_name] += additional_version_strings
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=already_published.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "override_package_version_strings",
    [
        ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0"],
        ["0.1.2dev0"],
        ["0.0.1", "0.1.0b0", "0.1.0", "0.1.1", "1.0.0", "0.1.2dev0"],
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
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
    override_package_version_strings,
):

    existing_package_version_strings[package_name] = override_package_version_strings
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=already_published.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert f"Version provided ({version_number}) is not already published" == result.stderr.strip()


@pytest.mark.parametrize(
    "version_number",
    ["0.0.1", "0.1.0", "0.1.1", "1.0.0", "0.0.2", "0.1.2", "0.2.0", "1.0.1", "1.1.0", "2.0.0"],
)
def test_already_published_fails_if_package_has_never_been_published(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
):
    package_repository_class = mock_package_repository_factory(
        packages=["other-package"], version_strings={"other-package": ["1.0.0"]}
    )
    result = runner(
        func=already_published.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert "Package has no published versions" == result.stderr.strip()


def test_already_published_succeeds_if_invalid_version_already_exists(
    runner,
    package_name,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    version_number = "0.1.2dev0"
    existing_package_version_strings[package_name] += [version_number]

    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=already_published.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0
