import argparse
import json
import os
import sys
import urllib.request
from typing import Any, Dict, List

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


def get_versions_from_artifactory(package_name: str) -> List[Version]:
    base_url = "https://sonder.jfrog.io/artifactory/api"
    url = f"{base_url}/storage/sonder-python/{package_name}/?list&deep=1"
    _set_up_authentication(base_url)

    request = urllib.request.Request(url=url, method="GET")
    response = urllib.request.urlopen(request)
    body = response.read()
    data = json.loads(body)
    versions = _extract_versions_from_response(data)
    return versions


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


def _extract_versions_from_response(data: Dict[str, Any]) -> List[Version]:
    versions = []
    for artifact in data["files"]:
        uri = artifact["uri"]
        if not uri.endswith(".whl"):
            continue
        version_string = uri.split("/")[1]
        version = Version.from_version_string(version_string)
        versions.append(version)
    return versions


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
