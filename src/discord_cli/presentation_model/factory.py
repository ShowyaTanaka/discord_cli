from __future__ import annotations

from discord_cli.models import (AttachmentSummary, AuthorSummary,
                                ChannelSummary, GuildSummary, MessageSummary,
                                ThreadSummary)
from discord_cli.presentation_model.responses import (AttachmentPresentation,
                                                      AuthorPresentation,
                                                      ChannelListResponse,
                                                      ChannelPresentation,
                                                      ChannelResponse,
                                                      GuildListResponse,
                                                      GuildPresentation,
                                                      MessageListResponse,
                                                      MessagePresentation,
                                                      MessageResponse,
                                                      ThreadPresentation,
                                                      ThreadResponse)


def build_guild_list_response(guilds: list[GuildSummary]) -> GuildListResponse:
    return GuildListResponse(
        guilds=[_build_guild_presentation(guild) for guild in guilds]
    )


def build_channel_list_response(
    guild_id: int, channels: list[ChannelSummary]
) -> ChannelListResponse:
    return ChannelListResponse(
        guild_id=guild_id,
        channels=[_build_channel_presentation(channel) for channel in channels],
    )


def build_message_list_response(
    channel_id: int, messages: list[MessageSummary]
) -> MessageListResponse:
    return MessageListResponse(
        channel_id=channel_id,
        messages=[_build_message_presentation(message) for message in messages],
    )


def build_message_response(message: MessageSummary) -> MessageResponse:
    return MessageResponse(message=_build_message_presentation(message))


def build_channel_response(channel: ChannelSummary) -> ChannelResponse:
    return ChannelResponse(channel=_build_channel_presentation(channel))


def build_thread_response(thread: ThreadSummary) -> ThreadResponse:
    return ThreadResponse(thread=_build_thread_presentation(thread))


def _build_guild_presentation(guild: GuildSummary) -> GuildPresentation:
    return GuildPresentation(
        guild_id=guild.guild_id,
        name=guild.name,
        owner_id=guild.owner_id,
        member_count=guild.member_count,
    )


def _build_channel_presentation(channel: ChannelSummary) -> ChannelPresentation:
    return ChannelPresentation(
        channel_id=channel.channel_id,
        name=channel.name,
        channel_type=channel.channel_type,
        category_id=channel.category_id,
        position=channel.position,
    )


def _build_message_presentation(message: MessageSummary) -> MessagePresentation:
    return MessagePresentation(
        message_id=message.message_id,
        channel_id=message.channel_id,
        author=_build_author_presentation(message.author),
        created_at=message.created_at,
        edited_at=message.edited_at,
        content=message.content,
        jump_url=message.jump_url,
        attachments=[
            _build_attachment_presentation(attachment)
            for attachment in message.attachments
        ],
    )


def _build_author_presentation(author: AuthorSummary) -> AuthorPresentation:
    return AuthorPresentation(
        author_id=author.author_id,
        author_name=author.author_name,
        global_name=author.global_name,
        bot=author.bot,
        discriminator=author.discriminator,
        avatar_url=author.avatar_url,
    )


def _build_attachment_presentation(
    attachment: AttachmentSummary,
) -> AttachmentPresentation:
    return AttachmentPresentation(
        attachment_id=attachment.attachment_id,
        filename=attachment.filename,
        url=attachment.url,
        proxy_url=attachment.proxy_url,
        size=attachment.size,
        content_type=attachment.content_type,
        width=attachment.width,
        height=attachment.height,
        description=attachment.description,
        ephemeral=attachment.ephemeral,
    )


def _build_thread_presentation(thread: ThreadSummary) -> ThreadPresentation:
    return ThreadPresentation(
        thread_id=thread.thread_id,
        parent_channel_id=thread.parent_channel_id,
        name=thread.name,
        thread_type=thread.thread_type,
        owner_id=thread.owner_id,
        message_count=thread.message_count,
        member_count=thread.member_count,
        archived=thread.archived,
    )
