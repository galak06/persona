"""Postiz client for the DogFoodAndFun `dff-social` agent.

The team runs the Instagram and Facebook accounts on its own (Gil hears only
about exceptions), so this module can create drafts, schedule posts or post
now. Three guards are structural rather than advisory:

1. The Postiz queue is shared with Padushka. Every live request names a
   channel (Postiz "integration") id that must be in the `DFF_POSTIZ_CHANNELS`
   allowlist from the brand .env. An id outside it raises before any network
   call, so a DogFoodAndFun agent can never post to a Padushka channel.
2. Dry run until Gil adds the key. With no `POSTIZ_API_KEY` in the brand .env
   the client never touches the network: it returns the exact payload it would
   have sent, marked `dry_run`, so the rest of the flow can be tested.
3. Only "draft", "schedule" and "now" exist, and "now" is refused for a date in
   the past or more than a few minutes out (use "schedule" for that).

API reference: https://docs.postiz.com/public-api/introduction
(auth header is the raw key, no "Bearer"; POST /posts; POST /upload).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import requests

DEFAULT_API_URL = "https://api.postiz.com/public/v1"
SUPPORTED_PROVIDERS = ("instagram", "instagram-standalone", "facebook")
POST_TYPES = ("draft", "schedule", "now")
_TIMEOUT = 30


class ChannelNotAllowedError(ValueError):
    """Raised when a channel id is not on the DogFoodAndFun allowlist."""


@dataclass(frozen=True)
class PostizConfig:
    api_url: str
    api_key: str
    allowed_channels: frozenset[str]

    @property
    def dry_run(self) -> bool:
        return not self.api_key

    @classmethod
    def from_env(cls, env: dict[str, str]) -> PostizConfig:
        """Build from the brand .env dict. A missing key means dry run."""
        allowed = frozenset(
            c.strip() for c in env.get("DFF_POSTIZ_CHANNELS", "").split(",") if c.strip()
        )
        url = env.get("POSTIZ_API_URL", "").strip() or DEFAULT_API_URL
        key = env.get("POSTIZ_API_KEY", "").strip()
        return cls(api_url=url.rstrip("/"), api_key=key, allowed_channels=allowed)


def assert_allowed(channel_id: str, allowed: frozenset[str]) -> None:
    """Refuse any channel that is not explicitly a DogFoodAndFun channel."""
    if not allowed:
        raise ChannelNotAllowedError(
            "DFF_POSTIZ_CHANNELS is empty: list the dogfoodandfun channel ids first"
        )
    if channel_id not in allowed:
        raise ChannelNotAllowedError(f"channel {channel_id!r} is not a DogFoodAndFun channel")


def build_post_payload(
    *,
    channel_id: str,
    provider: str,
    text: str,
    images: list[dict[str, str]] | None = None,
    when: datetime | None = None,
    kind: str = "draft",
    post_type: str = "post",
    now: datetime | None = None,
) -> dict[str, Any]:
    """Body for POST /posts."""
    if kind not in POST_TYPES:
        raise ValueError(f"kind must be one of {POST_TYPES}, got {kind!r}")
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(f"provider must be one of {SUPPORTED_PROVIDERS}, got {provider!r}")
    if not text.strip():
        raise ValueError("post text is empty")
    current = (now or datetime.now(UTC)).astimezone(UTC)
    slot = (when or current).astimezone(UTC)
    if kind == "schedule" and slot <= current:
        raise ValueError("a scheduled post needs a future date")
    if kind == "now" and abs(slot - current) > timedelta(minutes=10):
        raise ValueError("'now' posts go out immediately: use 'schedule' for another time")
    settings: dict[str, Any] = {"__type": provider}
    if provider.startswith("instagram"):
        settings["post_type"] = post_type
        if not images:
            raise ValueError("Instagram posts need at least one image")
    return {
        "type": kind,
        "date": slot.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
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
        if config.api_key:
            self.session.headers["Authorization"] = config.api_key

    def channels(self) -> list[dict[str, Any]]:
        if self.config.dry_run:
            return []
        resp = self.session.get(f"{self.config.api_url}/integrations", timeout=_TIMEOUT)
        resp.raise_for_status()
        return list(resp.json())

    def upload(self, path: Path) -> dict[str, str]:
        if self.config.dry_run:
            return {"id": "dry-run", "path": str(path)}
        with path.open("rb") as fh:
            resp = self.session.post(
                f"{self.config.api_url}/upload", files={"file": fh}, timeout=_TIMEOUT
            )
        resp.raise_for_status()
        data = resp.json()
        return {"id": str(data["id"]), "path": str(data["path"])}

    def create_post(
        self,
        *,
        channel_id: str,
        provider: str,
        text: str,
        image_paths: list[Path] | None = None,
        when: datetime | None = None,
        kind: str = "draft",
        post_type: str = "post",
    ) -> dict[str, Any]:
        if not self.config.dry_run or self.config.allowed_channels:
            assert_allowed(channel_id, self.config.allowed_channels)
        for p in image_paths or []:
            if not p.is_file():
                raise FileNotFoundError(p)
        images = [self.upload(p) for p in image_paths or []]
        payload = build_post_payload(
            channel_id=channel_id,
            provider=provider,
            text=text,
            images=images,
            when=when,
            kind=kind,
            post_type=post_type,
        )
        if self.config.dry_run:
            return {"dry_run": True, "payload": payload}
        resp = self.session.post(f"{self.config.api_url}/posts", json=payload, timeout=_TIMEOUT)
        resp.raise_for_status()
        return {"dry_run": False, "posts": list(resp.json())}
