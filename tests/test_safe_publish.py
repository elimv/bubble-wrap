import pytest

from bubble_wrap import safe_publish


@pytest.fixture
def mock_subprocess_check_call(mocker):
    mocked_check_call = mocker.patch.object(safe_publish.subprocess, "check_call")
    return mocked_check_call


@pytest.mark.parametrize("version_number", ["0.0.2", "0.1.2", "0.2.0", "1.0.1", "1.1.0", "2.0.0"])
def test_safe_publish_publishes_package_when_version_number_is_a_valid_bump(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


@pytest.mark.parametrize("version_number", ["0.0.1", "0.1.0", "0.1.1", "1.0.0"])
def test_safe_publish_succeeds_but_does_not_publish_if_version_already_exists(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_not_called()

    expected_output = (
        f"The package '{package_name}' with version {version_number} is already published. "
        f"Will not retry."
    )
    assert result.stdout.strip() == expected_output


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
        "0.0.3",
        "0.3.0",
        "0.1.3",
        "1.0.2",
        "1.2.0",
        "3.0.0",
    ],
    ids=[
        "Invalid version: text",
        "Invalid version: not semver",
        "Invalid version: negative integer",
        "Invalid version: all zeros",
        "Not regular release: beta version",
        "Not regular release: alpha version",
        "Not regular release: release candidate version",
        "Bump too large: super early double patch bump",
        "Bump too large: pre-release double minor bump",
        "Bump too large: pre-release double patch bump",
        "Bump too large: post-release double patch bump",
        "Bump too large: post-release double minor bump",
        "Bump too large: post-release double major bump",
    ],
)
def test_safe_publish_fails_when_version_is_not_safe_to_publish(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code != 0
    mock_subprocess_check_call.assert_not_called()


@pytest.mark.parametrize(
    "version_number",
    ["0.0.1", "0.1.0", "0.1.1", "1.0.0", "0.0.2", "0.1.2", "0.2.0", "1.0.1", "1.1.0", "2.0.0"],
)
def test_safe_publish_succeeds_when_package_has_no_published_versions(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
):
    package_repository_class = mock_package_repository_factory(
        packages=["other-package"], version_strings={"other-package": ["1.0.0"]}
    )
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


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
def test_safe_publish_fails_with_version_is_invalid_even_if_there_are_no_published_versions(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
):
    package_repository_class = mock_package_repository_factory(
        packages=["other-package"], version_strings={"other-package": ["1.0.0"]}
    )
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code != 0
    mock_subprocess_check_call.assert_not_called()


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
def test_safe_publish_succeeds_with_prerelease_version_if_prereleases_are_allowed(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    args = [
        "--allow-prerelease",
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


def test_safe_publish_succeeds_if_prerelease_version_is_already_published_and_does_not_publish(
    runner,
    package_name,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    version_number = "0.1.0b0"
    args = [
        "--allow-prerelease",
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_not_called()

    expected_output = (
        f"The package '{package_name}' with version {version_number} is already published. "
        f"Will not retry."
    )
    assert result.stdout.strip() == expected_output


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
def test_safe_publish_fails_with_prerelease_version_if_no_direct_predecessor(
    runner,
    package_name,
    version_number,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    args = [
        "--allow-prerelease",
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code != 0
    mock_subprocess_check_call.assert_not_called()


def test_safe_publish_succeeds_if_prerelease_version_is_subsequent_version_of_existing_prerelease(
    runner,
    package_name,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    version_number = "0.1.0b1"
    args = [
        "--allow-prerelease",
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


def test_safe_publish_succeeds_if_first_release_is_preceded_by_prereleases(
    runner,
    package_name,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] = ["0.1.0b0"]
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    version_number = "0.1.0"
    args = [
        "--allow-prerelease",
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


def test_safe_publish_succeeds_despite_previously_published_package_with_invalid_version_number(
    runner,
    package_name,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] += "0.1.2dev0"
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    version_number = "2.0.0"
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)


@pytest.mark.parametrize(
    "version_number",
    [
        "3.0.0",
        "0.1.2dev1",
    ],
    ids=["Major bump too big: no 2.0.0 version", "Malformed version number"],
)
def test_safe_publish_fails_even_if_previously_published_package_with_invalid_version_number(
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
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code != 0


def test_safe_publish_succeeds_when_all_previously_published_packages_have_invalid_version_numbers(
    runner,
    package_name,
    mock_subprocess_check_call,
    mock_package_repository_factory,
    existing_packages,
    existing_package_version_strings,
):
    existing_package_version_strings[package_name] = ["0.1.2dev0"]
    package_repository_class = mock_package_repository_factory(
        packages=existing_packages, version_strings=existing_package_version_strings
    )
    version_number = "2.0.0"
    args = [
        f"--package-name={package_name}",
        f"--version={version_number}",
        f"--package-repository-handler={package_repository_class.name}",
    ]
    additional_args = ["--repository=private-repo", "-u", "username", "-p", "password"]
    result = runner(
        func=safe_publish.main,
        args=args + additional_args,
    )
    assert result.exit_code == 0
    mock_subprocess_check_call.assert_called_once_with(args=["poetry", "publish"] + additional_args)
