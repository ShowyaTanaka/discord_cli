from __future__ import annotations

import asyncio
from types import SimpleNamespace

import discord_cli.cli as cli
from discord_cli.config import Settings
from discord_cli.models import AuthorSummary, MessageSummary, ThreadSummary


class DummyDiscordService:
    def __init__(self) -> None:
        self.message_id: int | None = None

    async def __aenter__(self) -> DummyDiscordService:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def login(self, token: str) -> None:
        return None

    async def get_message(self, channel_id: int, message_id: int) -> MessageSummary:
        self.message_id = message_id
        return _message_summary(channel_id, message_id)

    async def create_thread(
        self, channel_id: int, name: str, **kwargs
    ) -> ThreadSummary:
        self.message_id = kwargs["message_id"]
        return ThreadSummary(
            thread_id=3,
            parent_channel_id=channel_id,
            name=name,
            thread_type="public_thread",
            owner_id=None,
            message_count=0,
            member_count=0,
            archived=False,
        )


def test_message_command_passes_message_id_to_service(monkeypatch) -> None:
    service = DummyDiscordService()
    monkeypatch.setattr(cli, "DiscordService", lambda: service)

    asyncio.run(
        cli.run_command(
            args=SimpleNamespace(command="message", channel_id=1, message_id=2),
            settings=_settings(),
        )
    )

    assert service.message_id == 2


def test_create_thread_command_passes_message_id_to_service(monkeypatch) -> None:
    service = DummyDiscordService()
    monkeypatch.setattr(cli, "DiscordService", lambda: service)

    asyncio.run(
        cli.run_command(
            args=SimpleNamespace(
                command="create-thread",
                channel_id=1,
                name="test",
                message_id=2,
                content=None,
                auto_archive_duration=None,
                private=False,
                invitable=True,
                slowmode_delay=None,
                reason=None,
            ),
            settings=_settings(),
        )
    )

    assert service.message_id == 2


def _settings() -> Settings:
    return Settings(
        token="test-token",
        default_guild_id=None,
        default_channel_id=None,
        message_fetch_limit=20,
    )


def _message_summary(channel_id: int, message_id: int) -> MessageSummary:
    return MessageSummary(
        message_id=message_id,
        channel_id=channel_id,
        author=AuthorSummary(
            author_id=1,
            author_name="test",
            global_name=None,
            bot=False,
            discriminator="0",
            avatar_url=None,
        ),
        created_at="2026-07-30T00:00:00+00:00",
        edited_at=None,
        content="test",
        jump_url="https://discord.com/channels/1/2/3",
        attachments=[],
    )
