# Tasks

## 1. Test setup

- [x] 1.1 Add `pytest` and `pytest-asyncio` to `[dependency-groups] dev` in `pyproject.toml` and set `asyncio_mode = "auto"` under `[tool.pytest.ini_options]`. Verify that `uv sync` installs them, `uv run python -m pytest` starts and the Docker image still installs without them (`UV_NO_DEV=1`)
- [x] 1.2 Create `tests/conftest.py` with fixtures: an autouse fixture that refuses socket connections, `application` (offline, as in design.md), `reply_text` (an `AsyncMock` patched over `Message.reply_text`) and a callable fixture that builds and sends a group message. Verify through the tests of 2.1 that none of them reaches the network

## 2. Tests for group mentions

- [x] 2.1 In `tests/extensions/test_messages.py`, cover the spec scenarios that do not involve captions: mention in text, username in different case, bot mentioned twice, another account only, the bot and another account, a mention from a bot, an anonymous admin or a channel, a mention added by editing, a command that also mentions the bot. Verify that they pass on the current code
- [x] 2.2 Add the caption scenarios from the spec, parametrized next to their text variants: mention in a caption, different case, mentioned twice, another account only, the bot and another account, a mention from a bot, an anonymous admin or a channel, a mention added by editing a caption. Verify that the caption mention cases fail on the current code with zero replies and the "no reply" cases pass

## 3. Fix

- [x] 3.1 In `bot/extensions/messages/__init__.py`, also accept `filters.CaptionEntity(MessageEntity.MENTION)` in the mention handler. In `bot/extensions/messages/mention.py`, look for the bot in the mentions from both the text and the caption. Verify that `uv run python -m pytest` passes in full
