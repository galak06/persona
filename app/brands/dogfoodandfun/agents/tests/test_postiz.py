"""Tests for tools/postiz.py: DogFoodAndFun channels only, dry run without a key. No network."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from tools.env import load_env
from tools.postiz import (
    ChannelNotAllowedError,
    PostizClient,
    PostizConfig,
    assert_allowed,
    build_post_payload,
)

IMG = [{"id": "1", "path": "https://x/1.jpg"}]
NOW = datetime(2026, 12, 4, 12, tzinfo=UTC)


def test_config_reads_allowlist_and_default_url() -> None:
    cfg = PostizConfig.from_env({"POSTIZ_API_KEY": "k", "DFF_POSTIZ_CHANNELS": "a, b"})
    assert cfg.allowed_channels == frozenset({"a", "b"})
    assert cfg.api_url == "https://api.postiz.com/public/v1"
    assert not cfg.dry_run


def test_missing_key_means_dry_run() -> None:
    assert PostizConfig.from_env({}).dry_run


def test_unknown_channel_is_refused() -> None:
    with pytest.raises(ChannelNotAllowedError):
        assert_allowed("padushka-ig", frozenset({"dff-ig"}))


def test_empty_allowlist_refuses_everything() -> None:
    with pytest.raises(ChannelNotAllowedError):
        assert_allowed("dff-ig", frozenset())


def test_schedule_payload() -> None:
    when = NOW + timedelta(days=4)
    body = build_post_payload(
        channel_id="c",
        provider="instagram",
        text="hi",
        images=IMG,
        when=when,
        kind="schedule",
        now=NOW,
    )
    assert body["type"] == "schedule"
    assert body["date"] == "2026-12-08T12:00:00.000Z"
    assert body["posts"][0]["settings"] == {"__type": "instagram", "post_type": "post"}


def test_schedule_in_the_past_is_refused() -> None:
    with pytest.raises(ValueError, match="future"):
        build_post_payload(
            channel_id="c",
            provider="facebook",
            text="hi",
            when=NOW - timedelta(hours=1),
            kind="schedule",
            now=NOW,
        )


def test_now_with_a_far_date_is_refused() -> None:
    with pytest.raises(ValueError, match="schedule"):
        build_post_payload(
            channel_id="c",
            provider="facebook",
            text="hi",
            when=NOW + timedelta(days=1),
            kind="now",
            now=NOW,
        )


def test_unknown_kind_rejected() -> None:
    with pytest.raises(ValueError):
        build_post_payload(channel_id="c", provider="facebook", text="hi", kind="publish")


def test_instagram_needs_an_image() -> None:
    with pytest.raises(ValueError, match="image"):
        build_post_payload(channel_id="c", provider="instagram", text="hi")


def test_facebook_text_only_is_fine() -> None:
    body = build_post_payload(channel_id="c", provider="facebook", text="hi")
    assert body["posts"][0]["settings"] == {"__type": "facebook"}
    assert body["type"] == "draft"


def test_unsupported_provider_rejected() -> None:
    with pytest.raises(ValueError):
        build_post_payload(channel_id="c", provider="x", text="hi")


def test_client_refuses_before_any_network_call() -> None:
    session = MagicMock()
    session.headers = {}
    cfg = PostizConfig(api_url="https://p", api_key="k", allowed_channels=frozenset({"dff"}))
    client = PostizClient(cfg, session=session)
    with pytest.raises(ChannelNotAllowedError):
        client.create_post(channel_id="other", provider="facebook", text="hi")
    session.post.assert_not_called()
    assert session.headers["Authorization"] == "k"


def test_dry_run_never_calls_the_network(tmp_path: Path) -> None:
    img = tmp_path / "slide.jpg"
    img.write_bytes(b"x")
    session = MagicMock()
    session.headers = {}
    client = PostizClient(PostizConfig.from_env({}), session=session)
    result = client.create_post(
        channel_id="dff-ig", provider="instagram", text="hi", image_paths=[img]
    )
    assert result["dry_run"] is True
    assert result["payload"]["posts"][0]["value"][0]["image"][0]["path"] == str(img)
    session.post.assert_not_called()
    session.get.assert_not_called()


def test_dry_run_still_honours_a_set_allowlist() -> None:
    cfg = PostizConfig.from_env({"DFF_POSTIZ_CHANNELS": "dff-ig"})
    with pytest.raises(ChannelNotAllowedError):
        PostizClient(cfg, session=MagicMock()).create_post(
            channel_id="padushka", provider="facebook", text="hi"
        )


def test_load_env_parses_and_tolerates_missing(tmp_path: Path) -> None:
    f = tmp_path / ".env"
    f.write_text("# c\nexport POSTIZ_API_URL='https://p'\nDFF_POSTIZ_CHANNELS=a,b\n")
    assert load_env(f) == {"POSTIZ_API_URL": "https://p", "DFF_POSTIZ_CHANNELS": "a,b"}
    assert load_env(tmp_path / "nope") == {}
