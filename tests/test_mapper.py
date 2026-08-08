from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace

from discord_cli.mapper import to_message_summary


def test_to_message_summary_includes_attachments() -> None:
    message = SimpleNamespace(
        id=1,
        channel=SimpleNamespace(id=2),
        author=SimpleNamespace(
            id=3,
            global_name="Alice",
            bot=False,
            discriminator="1234",
            display_avatar=SimpleNamespace(url="https://cdn.example/avatar.png"),
            __str__=lambda self: "alice",
        ),
        created_at=datetime(2026, 8, 8, tzinfo=UTC),
        edited_at=None,
        content="A file is attached.",
        jump_url="https://discord.com/channels/1/2/1",
        attachments=[
            SimpleNamespace(
                id=4,
                filename="report.pdf",
                url="https://cdn.discordapp.com/attachments/report.pdf",
                proxy_url="https://media.discordapp.net/attachments/report.pdf",
                size=1024,
                content_type="application/pdf",
                width=None,
                height=None,
                description="Monthly report",
                ephemeral=False,
            )
        ],
    )

    summary = to_message_summary(message)

    assert summary.attachments[0].attachment_id == 4
    assert summary.attachments[0].filename == "report.pdf"
    assert summary.attachments[0].url == (
        "https://cdn.discordapp.com/attachments/report.pdf"
    )
    assert summary.attachments[0].content_type == "application/pdf"
