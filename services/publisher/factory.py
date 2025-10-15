from __future__ import annotations

from typing import Literal

from .bitbucket import BitbucketPublisher
from .bitbucket_api import BitbucketAPIPublisher


def get_publisher(kind: Literal["stub", "api"] = "stub"):
    if kind == "api":
        return BitbucketAPIPublisher()
    return BitbucketPublisher()

