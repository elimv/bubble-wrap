import pytest

from bubble_wrap import check_version


@pytest.mark.parametrize(
    "version_number",
    ["0.0.2", "0.1.2", "1.0.1", "0.2.0", "1.1.0", "2.0.0"],
    ids=[
        "Super early patch bump",
        "Pre-release patch bump",
        "Post-release patch bump",
        "Pre-release minor bump",
        "Post-release minor bump",
        "Post-release major bump",
    ],
)
def test_check_version_is_successful_for_valid_version(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "version_number",
    ["0.0.3", "0.3.0", "0.1.3", "1.0.2", "1.2.0", "3.0.0"],
    ids=[
        "Super early double patch bump",
        "pre-release double minor bump",
        "Pre-release double patch bump",
        "Post-release double patch bump",
        "Post-release double minor bump",
        "Post-release double major bump",
    ],
)
def test_check_version_fails_if_version_bump_is_too_large(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert result.stderr.startswith(
        f"Could not find an immediate predecessor to version provided ({version_number}). "
        f"Checked published versions ['0.0.1', '0.1.0b0', '0.1.0', '0.1.1', '1.0.0'] "
    )


@pytest.mark.parametrize(
    "version_number",
    [
        "not a version",
        "1.0.0.0",
        "1.-2.0",
    ],
)
def test_check_version_fails_if_version_is_not_valid(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert (
        f"Version string '{version_number}' does not match expected pattern. "
        "Expected format is '<major>.<minor>.<patch>[<pre-release>]' "
        "where prerelease is '{a|b|rc}<number>'" == result.stderr.strip()
    )


def test_check_version_fails_if_version_is_all_zeros(
    runner,
    package_name,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            "--version=0.0.0",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert (
        "Version where major, minor, and patch are all zeros is not valid" == result.stderr.strip()
    )


@pytest.mark.parametrize(
    "version_number",
    ["1.1.0b0", "1.1.0a0", "1.1.0rc1"],
    ids=["Beta version", "Alpha version", "Release candidate"],
)
def test_check_version_fails_if_version_is_not_regular_release(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0
    assert "Prerelease versions must be explicitly allowed" == result.stderr.strip()


@pytest.mark.parametrize(
    "version_number",
    [
        "0.0.2",
        "0.1.2",
        "1.0.1",
        "0.2.0",
        "1.1.0",
        "2.0.0",
        "0.0.3",
        "0.3.0",
        "0.1.3",
        "1.0.2",
        "1.2.0",
        "3.0.0",
    ],
)
def test_check_version_succeeds_with_any_valid_version_number_if_package_has_no_published_versions(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
):
    package_repository_class = mock_package_repository_factory(
        packages=["other-package", package_name], version_strings={"other-package": ["1.0.0"]}
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "version_number",
    [
        "not a version",
        "1.0.0.0",
        "1.-2.0",
        "0.0.0",
        "1.1.0b0",
        "1.1.0a0",
        "1.1.0rc1",
    ],
    ids=[
        "Invalid version: text",
        "Invalid version: not semver",
        "Invalid version: negative integer",
        "Invalid version: all zeros",
        "Not regular release: beta version",
        "Not regular release: alpha version",
        "Not regular release: release candidate version",
    ],
)
def test_check_version_fails_when_version_is_invalid_even_if_package_has_never_been_published(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
):
    package_repository_class = mock_package_repository_factory(
        packages=["other-package"], version_strings={"other-package": ["1.0.0"]}
    )

    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0


@pytest.mark.parametrize(
    "version_number",
    [
        "1.1.0b0",
        "1.1.0a0",
        "1.1.0rc0",
    ],
    ids=[
        "Pre-release: beta version",
        "Pre-release: alpha version",
        "Pre-release: release candidate version",
    ],
)
def test_check_version_succeeds_with_prerelease_version_if_prereleases_are_allowed(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            "--allow-prerelease",
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "version_number",
    [
        "1.1.0b1",
        "1.1.0a2",
        "1.1.0rc3",
        "3.0.0a0",
        "3.0.0b0",
        "3.0.0rc0",
    ],
    ids=[
        "Subsequent beta pre-release: no beta 0 version",
        "Subsequent alpha pre-release: no alpha 1 version",
        "Subsequent release candidate: no release candidate 2 version",
        "Initial alpha pre-release: no 3.0.0 version",
        "Initial beta pre-release: no 3.0.0 version",
        "Initial release candidate: no 3.0.0 version",
    ],
)
def test_check_version_fails_with_prerelease_version_if_no_direct_predecessor(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    result = runner(
        func=check_version.main,
        args=[
            "--allow-prerelease",
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0


def test_check_version_succeeds_if_prerelease_version_is_subsequent_version_of_existing_prerelease(
    runner,
    package_name,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )

    version_number = "0.1.0b1"
    result = runner(
        func=check_version.main,
        args=[
            "--allow-prerelease",
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )

    assert result.exit_code == 0


def test_check_version_succeeds_despite_previously_published_package_with_invalid_version_number(
    runner,
    package_name,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] += "0.1.2dev0"
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            "--version=2.0.0",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "version_number",
    [
        "3.0.0",
        "0.1.2dev1",
    ],
    ids=["Major bump too big: no 2.0.0 version", "Malformed version number"],
)
def test_check_version_fails_even_if_previously_published_package_with_invalid_version_number(
    runner,
    package_name,
    version_number,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] += "0.1.2dev0"
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            f"--version={version_number}",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code != 0


def test_check_version_succeeds_when_all_previously_published_packages_have_invalid_version_numbers(
    runner,
    package_name,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] = ["0.1.2dev0"]
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    result = runner(
        func=check_version.main,
        args=[
            f"--package-name={package_name}",
            "--version=2.0.0",
            f"--package-repository-handler={package_repository_class.name}",
        ],
    )
    assert result.exit_code == 0
