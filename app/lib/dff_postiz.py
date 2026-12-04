"""Postiz client for the DogFoodAndFun `dff-social` agent: drafts only.

The Postiz queue is shared with Padushka, so two guards are structural rather
than advisory:

1. Every request names a channel (Postiz "integration") id that must be in the
   `DFF_POSTIZ_CHANNELS` allowlist from the brand .env. An id outside it raises
   before any network call, so a DogFoodAndFun agent can never post to a
   Padushka channel.
2. The only post type this module can build is "draft". Scheduling or
   publishing happens in Postiz after Gil approves the Social queue row; there
   is no code path here that sets "schedule" or "now".

API reference: https://docs.postiz.com/public-api/introduction
(auth header is the raw key, no "Bearer"; POST /posts; POST /upload).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests

DEFAULT_API_URL = "https://api.postiz.com/public/v1"
SUPPORTED_PROVIDERS = ("instagram", "instagram-standalone", "facebook")
_TIMEOUT = 30


class ChannelNotAllowedError(ValueError):
    """Raised when a channel id is not on the DogFoodAndFun allowlist."""


@dataclass(frozen=True)
class PostizConfig:
    api_url: str
    api_key: str
    allowed_channels: frozenset[str]

    @classmethod
    def from_env(cls, env: dict[str, str]) -> PostizConfig:
        """Build from a brand .env dict (see `lib.local_env.load_brand_env`)."""
        key = env.get("POSTIZ_API_KEY", "").strip()
        if not key:
            raise RuntimeError("POSTIZ_API_KEY is not set in the brand .env")
        allowed = frozenset(
            c.strip() for c in env.get("DFF_POSTIZ_CHANNELS", "").split(",") if c.strip()
        )
        url = env.get("POSTIZ_API_URL", "").strip() or DEFAULT_API_URL
        return cls(api_url=url.rstrip("/"), api_key=key, allowed_channels=allowed)


def assert_allowed(channel_id: str, allowed: frozenset[str]) -> None:
    """Refuse any channel that is not explicitly a DogFoodAndFun channel."""
    if not allowed:
        raise ChannelNotAllowedError(
            "DFF_POSTIZ_CHANNELS is empty: list the dogfoodandfun channel ids first"
        )
    if channel_id not in allowed:
        raise ChannelNotAllowedError(f"channel {channel_id!r} is not a DogFoodAndFun channel")


def build_draft_payload(
    *,
    channel_id: str,
    provider: str,
    text: str,
    images: list[dict[str, str]] | None = None,
    when: datetime | None = None,
    post_type: str = "post",
) -> dict[str, Any]:
    """Body for POST /posts. Always type 'draft' -- see module docstring."""
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(f"provider must be one of {SUPPORTED_PROVIDERS}, got {provider!r}")
    if not text.strip():
        raise ValueError("post text is empty")
    settings: dict[str, Any] = {"__type": provider}
    if provider.startswith("instagram"):
        settings["post_type"] = post_type
        if not images:
            raise ValueError("Instagram posts need at least one image")
    date = (when or datetime.now(UTC)).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return {
        "type": "draft",
        "date": date,
        "shortLink": False,
        "tags": [],
        "posts": [
            {
                "integration": {"id": channel_id},
                "value": [{"content": text, "image": images or []}],
                "settings": settings,
            }
        ],
    }


class PostizClient:
    """Thin REST client. Network calls only; every rule lives in the helpers above."""

    def __init__(self, config: PostizConfig, session: requests.Session | None = None) -> None:
        self.config = config
        self.session = session or requests.Session()
        self.session.headers["Authorization"] = config.api_key

    def channels(self) -> list[dict[str, Any]]:
        resp = self.session.get(f"{self.config.api_url}/integrations", timeout=_TIMEOUT)
        resp.raise_for_status()
        return list(resp.json())

    def upload(self, path: Path) -> dict[str, str]:
        with path.open("rb") as fh:
            resp = self.session.post(
                f"{self.config.api_url}/upload", files={"file": fh}, timeout=_TIMEOUT
            )
        resp.raise_for_status()
        data = resp.json()
        return {"id": str(data["id"]), "path": str(data["path"])}

    def create_draft(
        self,
        *,
        channel_id: str,
        provider: str,
        text: str,
        image_paths: list[Path] | None = None,
        when: datetime | None = None,
    ) -> list[dict[str, Any]]:
        assert_allowed(channel_id, self.config.allowed_channels)
        images = [self.upload(p) for p in image_paths or []]
        payload = build_draft_payload(
            channel_id=channel_id, provider=provider, text=text, images=images, when=when
        )
        resp = self.session.post(f"{self.config.api_url}/posts", json=payload, timeout=_TIMEOUT)
        resp.raise_for_status()
        return list(resp.json())
