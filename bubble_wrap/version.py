import re
from typing import Match, NamedTuple, Optional

from bubble_wrap.errors import VersionError

VERSION_PATTERN_RE = re.compile(
    r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
    r"(?:(?P<prerelease_type>a|b|(?:rc))(?P<prerelease_number>\d+))?$"
)


class Version(NamedTuple):
    major: int
    minor: int
    patch: int
    prerelease_type: Optional[str]
    prerelease_number: Optional[int]

    @classmethod
    def from_version_string(cls, version_string: str):
        match = cls._match_version(version_string)
        major = int(match.group("major"))
        minor = int(match.group("minor"))
        patch = int(match.group("patch"))
        prerelease_type = match.group("prerelease_type")
        prerelease_number = match.group("prerelease_number")
        if prerelease_number is not None:
            prerelease_number = int(prerelease_number)
        return cls(
            major=major,
            minor=minor,
            patch=patch,
            prerelease_type=prerelease_type,
            prerelease_number=prerelease_number,
        )

    @staticmethod
    def _match_version(version_string: str) -> Match[str]:
        match = VERSION_PATTERN_RE.fullmatch(version_string)
        if match is None:
            raise VersionError(
                f"Version string '{version_string}' does not match expected pattern. "
                "Expected format is '<major>.<minor>.<patch>[<pre-release>]' "
                "where prerelease is '{a|b|rc}<number>'"
            )
        return match

    @property
    def is_new_patch_version(self) -> bool:
        return self.patch > 0

    @property
    def is_new_minor_version(self) -> bool:
        return self.minor > 0 and self.patch == 0

    @property
    def is_new_major_version(self) -> bool:
        return self.major > 0 and self.minor == 0 and self.patch == 0

    @property
    def is_prerelease_version(self) -> bool:
        return self.prerelease_type is not None

    @property
    def is_subsequent_prerelease_version(self) -> bool:
        return (
            self.is_prerelease_version
            and self.prerelease_number is not None
            and self.prerelease_number > 0
        )
