import json
import os
import urllib.request
from typing import Any, Dict, List

from bubble_wrap.package_repository_handlers.base import BasePackageRepository


class PackageNotFound(Exception):
    pass


class ArtifactoryPackageRepository(BasePackageRepository):
    name = "artifactory"

    def get_packages(self) -> List[str]:
        base_url = "https://sonder.jfrog.io/artifactory/api"
        url = f"{base_url}/storage/sonder-python/"
        self._set_up_authentication(base_url)

        request = urllib.request.Request(url=url, method="GET")
        response = urllib.request.urlopen(request)
        body = response.read()
        data = json.loads(body)
        packages = self._extract_package_names_from_response(data)
        return packages

    @staticmethod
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

    @staticmethod
    def _extract_package_names_from_response(data: Dict[str, Any]) -> List[str]:
        packages = []
        for child in data["children"]:
            if not child["folder"]:
                continue
            if child["uri"] == "/.pypi":
                continue
            packages.append(child["uri"].lstrip("/"))
        return packages

    def get_version_strings(self, package_name: str) -> List[str]:
        base_url = "https://sonder.jfrog.io/artifactory/api"
        url = f"{base_url}/storage/sonder-python/{package_name}/?list&deep=1"
        self._set_up_authentication(base_url)
        request = urllib.request.Request(url=url, method="GET")
        response = urllib.request.urlopen(request)
        body = response.read()
        data = json.loads(body)
        try:
            self._validate_versions_response_for_package(package_name, data)
        except PackageNotFound:
            version_strings = []
        else:
            version_strings = self._extract_version_strings_from_response(data)
        return version_strings

    @staticmethod
    def _extract_version_strings_from_response(data: Dict[str, Any]) -> List[str]:
        version_strings = []
        for artifact in data["files"]:
            uri = artifact["uri"]
            if not uri.endswith(".whl"):
                continue
            version_string = uri.split("/")[1]
            version_strings.append(version_string)
        return version_strings

    @staticmethod
    def _validate_versions_response_for_package(package_name: str, data: Dict[str, Any]):
        if "errors" not in data:
            return

        first_error = data["errors"][0]
        if (
            first_error["status"] == 404
            and first_error["message"] == f"Could not find sonder-python:{package_name}."
        ):
            raise PackageNotFound(f"Could not find package {package_name}")
