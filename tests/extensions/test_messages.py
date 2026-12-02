from collections.abc import Awaitable, Callable
from unittest.mock import AsyncMock

import pytest

SendGroupMessage = Callable[..., Awaitable[None]]

MENTIONS_OF_BOT = [
    pytest.param("@no_telegram_bot can you cover my shift?", id="mention"),
    pytest.param("@No_Telegram_Bot can you cover my shift?", id="different-case"),
    pytest.param("@no_telegram_bot @no_telegram_bot please?", id="mentioned-twice"),
    pytest.param(
        "@someone_else and @no_telegram_bot, any ideas?", id="with-another-account"
    ),
]

# Mentions work the same in message text and in a media caption
in_text_or_caption = pytest.mark.parametrize(
    "in_caption",
    [pytest.param(False, id="text"), pytest.param(True, id="caption")],
)


@in_text_or_caption
@pytest.mark.parametrize("text", MENTIONS_OF_BOT)
async def test_mention_of_bot_gets_one_reply(
    group_message_sender: SendGroupMessage,
    reply_text: AsyncMock,
    text: str,
    in_caption: bool,
) -> None:
    await group_message_sender(text, in_caption=in_caption)

    assert reply_text.await_count == 1


@in_text_or_caption
async def test_mention_of_another_account_gets_no_reply(
    group_message_sender: SendGroupMessage, reply_text: AsyncMock, in_caption: bool
) -> None:
    await group_message_sender("@someone_else can you help?", in_caption=in_caption)

    reply_text.assert_not_awaited()


@in_text_or_caption
@pytest.mark.parametrize("sender", ["bot", "anonymous_admin", "channel"])
async def test_mention_from_non_person_gets_no_reply(
    group_message_sender: SendGroupMessage,
    reply_text: AsyncMock,
    sender: str,
    in_caption: bool,
) -> None:
    await group_message_sender(
        "@no_telegram_bot can you cover my shift?", sender=sender, in_caption=in_caption
    )

    reply_text.assert_not_awaited()


@in_text_or_caption
async def test_mention_added_by_editing_gets_no_reply(
    group_message_sender: SendGroupMessage, reply_text: AsyncMock, in_caption: bool
) -> None:
    await group_message_sender(
        "@no_telegram_bot can you cover my shift?", edited=True, in_caption=in_caption
    )

    reply_text.assert_not_awaited()


async def test_command_mentioning_bot_gets_one_reply(
    group_message_sender: SendGroupMessage, reply_text: AsyncMock
) -> None:
    await group_message_sender("/no @no_telegram_bot")

    assert reply_text.await_count == 1
