import datetime
import re
import socket
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Literal
from unittest.mock import AsyncMock

import pytest
from telegram import Chat, Message, MessageEntity, PhotoSize, Update, User
from telegram.ext import Application, ContextTypes

from bot.application import create_application

BOT_USER = User(id=123456, first_name="No", is_bot=True, username="no_telegram_bot")
GROUP = Chat(id=-1001, type=Chat.SUPERGROUP, title="Team")
CHANNEL = Chat(id=-1002, type=Chat.CHANNEL, title="News")

# Telegram sends messages from anonymous admins and channels on behalf of these service accounts
SENDERS = {
    "person": (User(id=1, first_name="Anya", is_bot=False), None),
    "bot": (User(id=2, first_name="Other", is_bot=True, username="other_bot"), None),
    "anonymous_admin": (
        User(
            id=1087968824, first_name="Group", is_bot=True, username="GroupAnonymousBot"
        ),
        GROUP,
    ),
    "channel": (
        User(id=136817688, first_name="Channel", is_bot=True, username="Channel_Bot"),
        CHANNEL,
    ),
}

Sender = Literal["person", "bot", "anonymous_admin", "channel"]


def refuse_connection(*args: object, **kwargs: object) -> None:
    raise RuntimeError("Tests must not reach the network")


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail any test whose code tries to open a network connection."""
    monkeypatch.setattr(socket.socket, "connect", refuse_connection)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse_connection)
    monkeypatch.setattr(socket, "getaddrinfo", refuse_connection)


@pytest.fixture
async def application(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[Application]:
    """The bot with every extension registered, initialized without asking Telegram who it is."""
    application = create_application("123456:fake-token-for-tests")
    bot = application.bot

    # The real get_me fills this private field; the stub has to do the same
    bot._bot_user = BOT_USER
    monkeypatch.setattr(type(bot), "get_me", AsyncMock(return_value=BOT_USER))

    # process_update only logs exceptions from handlers; collect them so a test cannot pass over one
    errors = []

    async def collect_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        errors.append(context.error)

    application.add_error_handler(collect_error)

    await application.initialize()

    yield application

    await application.shutdown()

    assert not errors, f"Handlers raised: {errors!r}"


@pytest.fixture
def reply_text(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    """Replaces sending a reply; each await is one reply the bot would send."""
    mock = AsyncMock()
    monkeypatch.setattr(Message, "reply_text", mock)

    return mock


def find_entities(text: str) -> list[MessageEntity]:
    """Mark @mentions and a leading /command the way Telegram does."""
    entities = [
        MessageEntity(MessageEntity.MENTION, match.start(), match.end() - match.start())
        for match in re.finditer(r"@\w+", text)
    ]

    if command := re.match(r"/\w+", text):
        entities.append(MessageEntity(MessageEntity.BOT_COMMAND, 0, command.end()))

    return entities


@pytest.fixture
def group_message_sender(application: Application) -> Callable[..., Awaitable[None]]:
    """Callable that delivers a group message to the bot, as text or as a photo caption."""

    async def send(
        text: str,
        *,
        in_caption: bool = False,
        sender: Sender = "person",
        edited: bool = False,
    ) -> None:
        from_user, sender_chat = SENDERS[sender]
        now = datetime.datetime.now(datetime.UTC)
        entities = find_entities(text)

        if in_caption:
            content = {
                "photo": (PhotoSize("file", "unique", 1, 1),),
                "caption": text,
                "caption_entities": entities,
            }

        else:
            content = {"text": text, "entities": entities}

        message = Message(
            message_id=1,
            date=now,
            chat=GROUP,
            from_user=from_user,
            sender_chat=sender_chat,
            edit_date=now if edited else None,
            **content,
        )
        message.set_bot(application.bot)
        update = (
            Update(update_id=1, edited_message=message)
            if edited
            else Update(update_id=1, message=message)
        )

        await application.process_update(update)

    return send
