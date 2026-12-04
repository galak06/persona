"""Tests for lib/dff_postiz.py -- drafts only, DogFoodAndFun channels only. No network."""
# ruff: noqa: S101

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from lib.dff_postiz import (
    ChannelNotAllowedError,
    PostizClient,
    PostizConfig,
    assert_allowed,
    build_draft_payload,
)

IMG = [{"id": "1", "path": "https://x/1.jpg"}]


def test_config_reads_allowlist_and_default_url() -> None:
    cfg = PostizConfig.from_env({"POSTIZ_API_KEY": "k", "DFF_POSTIZ_CHANNELS": "a, b"})
    assert cfg.allowed_channels == frozenset({"a", "b"})
    assert cfg.api_url == "https://api.postiz.com/public/v1"


def test_config_requires_key() -> None:
    with pytest.raises(RuntimeError):
        PostizConfig.from_env({})


def test_unknown_channel_is_refused() -> None:
    with pytest.raises(ChannelNotAllowedError):
        assert_allowed("padushka-ig", frozenset({"dff-ig"}))


def test_empty_allowlist_refuses_everything() -> None:
    with pytest.raises(ChannelNotAllowedError):
        assert_allowed("dff-ig", frozenset())


def test_payload_is_always_a_draft() -> None:
    when = datetime(2026, 12, 8, 16, tzinfo=UTC)
    body = build_draft_payload(
        channel_id="c", provider="instagram", text="hi", images=IMG, when=when
    )
    assert body["type"] == "draft"
    assert body["date"] == "2026-12-08T16:00:00.000Z"
    assert body["posts"][0]["settings"] == {"__type": "instagram", "post_type": "post"}


def test_instagram_needs_an_image() -> None:
    with pytest.raises(ValueError, match="image"):
        build_draft_payload(channel_id="c", provider="instagram", text="hi")


def test_facebook_text_only_is_fine() -> None:
    body = build_draft_payload(channel_id="c", provider="facebook", text="hi")
    assert body["posts"][0]["settings"] == {"__type": "facebook"}


def test_unsupported_provider_rejected() -> None:
    with pytest.raises(ValueError):
        build_draft_payload(channel_id="c", provider="x", text="hi")


def test_client_refuses_before_any_network_call() -> None:
    session = MagicMock()
    session.headers = {}
    cfg = PostizConfig(api_url="https://p", api_key="k", allowed_channels=frozenset({"dff"}))
    client = PostizClient(cfg, session=session)
    with pytest.raises(ChannelNotAllowedError):
        client.create_draft(channel_id="other", provider="facebook", text="hi")
    session.post.assert_not_called()
    assert session.headers["Authorization"] == "k"
