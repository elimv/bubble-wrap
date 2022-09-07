import argparse
import json
import logging
import os
import sys
import urllib.request
from typing import Any, Dict, List

from bubble_wrap.errors import VersionError
from bubble_wrap.version import Version


def prepare_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Check if package version is valid to be published"
    )
    parser.add_argument(
        "--package-name", dest="package_name", type=str, help="Name of the package to check"
    )
    parser.add_argument("--version", dest="version", type=str, help="Version number to check")
    parser.add_argument(
        "--allow-prerelease",
        dest="allow_prerelease",
        action="store_true",
        help="Allow pre-release versions",
    )

    return parser


def get_packages_published_in_artifactory() -> List[str]:
    base_url = "https://sonder.jfrog.io/artifactory/api"
    url = f"{base_url}/storage/sonder-python/"
    _set_up_authentication(base_url)

    request = urllib.request.Request(url=url, method="GET")
    response = urllib.request.urlopen(request)
    body = response.read()
    data = json.loads(body)
    packages = _extract_package_names_from_response(data)
    return packages


def _extract_package_names_from_response(data: Dict[str, Any]) -> List[str]:
    packages = []
    for child in data["children"]:
        if not child["folder"]:
            continue
        if child["uri"] == "/.pypi":
            continue
        packages.append(child["uri"].lstrip("/"))
    return packages


def get_versions_for_valid_version_strings(version_strings: List[str]) -> List[Version]:
    versions = []
    for version_string in version_strings:
        try:
            version = Version.from_version_string(version_string)
        except VersionError:
            # Ignore previously published packages that don't adhere to current requirements
            logging.warning(
                f"Existing package version '{version_string}' does not meet bubble-wrap's "
                f"requirements for version string formats so it will be ignored"
            )
        else:
            versions.append(version)
    return versions


def get_versions_from_artifactory(package_name: str) -> List[Version]:
    version_strings = get_version_strings_from_artifactory(package_name)
    versions = get_versions_for_valid_version_strings(version_strings)
    return versions


def get_version_strings_from_artifactory(package_name: str) -> List[str]:
    base_url = "https://sonder.jfrog.io/artifactory/api"
    url = f"{base_url}/storage/sonder-python/{package_name}/?list&deep=1"
    _set_up_authentication(base_url)
    request = urllib.request.Request(url=url, method="GET")
    response = urllib.request.urlopen(request)
    body = response.read()
    data = json.loads(body)
    version_strings = _extract_version_strings_from_response(data)
    return version_strings


def _set_up_authentication(base_url: str) -> None:
    password_manager = urllib.request.HTTPPasswordMgrWithDefaultRealm()
    password_manager.add_password(
        realm=None,
        uri=base_url,
        user=os.environ["ARTIFACTORY_USERNAME"],
        passwd=os.environ["ARTIFACTORY_PASSWORD"],
    )
    auth_handler = urllib.request.HTTPBasicAuthHandler(password_manager)
    opener = urllib.request.build_opener(auth_handler)
    urllib.request.install_opener(opener)


def _extract_version_strings_from_response(data: Dict[str, Any]) -> List[str]:
    version_strings = []
    for artifact in data["files"]:
        uri = artifact["uri"]
        if not uri.endswith(".whl"):
            continue
        version_string = uri.split("/")[1]
        version_strings.append(version_string)
    return version_strings


def exit_with_error(message: str) -> None:
    sys.stderr.write(message + "\n")
    sys.exit(1)


def exit_success(message) -> None:
    sys.stdout.write(message + "\n")
    sys.exit(0)


def check_package_has_previously_been_published(
    package_name: str, published_packages: List[str]
) -> bool:
    return package_name in published_packages
