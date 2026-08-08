from __future__ import annotations

import asyncio

from discord_cli.repository import DiscordRepository


class _Message:
    def __init__(self, message_id: int) -> None:
        self.id = message_id


class _Channel:
    def __init__(self) -> None:
        self.calls: list[tuple[int, int | None]] = []

    def history(self, *, limit: int, before=None):
        self.calls.append((limit, None if before is None else before.id))
        start = 200 if before is None else before.id - 1

        async def iterator():
            for message_id in range(start, start - limit, -1):
                yield _Message(message_id)

        return iterator()


def test_list_messages_throttles_between_history_pages(monkeypatch) -> None:
    repository = DiscordRepository()
    channel = _Channel()
    sleep_calls: list[float] = []

    async def fetch_channel(channel_id: int):
        return channel

    async def sleep(seconds: float) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr(repository, "_fetch_messageable_channel", fetch_channel)
    monkeypatch.setattr(
        "discord_cli.repository.to_message_summary", lambda message: message.id
    )
    monkeypatch.setattr("discord_cli.repository.asyncio.sleep", sleep)

    messages = asyncio.run(repository.list_messages(channel_id=1, limit=201))

    assert channel.calls == [(100, None), (100, 101), (1, 1)]
    assert sleep_calls == [2.0, 2.0]
    assert messages == list(range(0, 201))
