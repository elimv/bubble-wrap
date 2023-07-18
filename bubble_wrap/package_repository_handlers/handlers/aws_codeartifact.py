import boto3
import os
from typing import List

from bubble_wrap.package_repository_handlers import BasePackageRepository

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")


class AwsCodeArtifactPackageRepository(BasePackageRepository):
    name = "aws-codeartifact"

    def __init__(self):
        self._client = boto3.client("codeartifact", region_name=AWS_REGION)
        self._domain = os.getenv("AWS_CODEARTIFACT_DOMAIN", "sonder-prod")
        self._repository = os.getenv("AWS_CODEARTIFACT_REPOSITORY", "sonder-python")

    def get_packages(self) -> List[str]:
        response = self._client.list_packages(
            domain=self._domain, repository=self._repository, format="pypi", publish="ALLOW"
        )
        return [entry["package"] for entry in response["packages"]]

    def get_version_strings(self, package_name: str) -> List[str]:
        try:
            response = self._client.list_package_versions(
                domain=self._domain,
                repository=self._repository,
                format="pypi",
                package=package_name,
            )
        except self._client.exceptions.ResourceNotFoundException as exc:
            if (
                exc.response["resourceType"] == "package"
                and exc.response["resourceId"] == package_name
            ):
                return []
            raise
        return [entry["version"] for entry in response["versions"]]
