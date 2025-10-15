from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    provider: str = "openai"  # openai|anthropic (stubs in M0)
    publisher: str = "stub"  # stub|api
    workspace: str | None = None
    repo_slug: str | None = None


def get_settings() -> Settings:
    return Settings(
        provider=os.getenv("PROVIDER", "openai").lower(),
        publisher=os.getenv("PUBLISHER", "stub").lower(),
        workspace=os.getenv("BITBUCKET_WORKSPACE"),
        repo_slug=os.getenv("BITBUCKET_REPO_SLUG"),
    )

