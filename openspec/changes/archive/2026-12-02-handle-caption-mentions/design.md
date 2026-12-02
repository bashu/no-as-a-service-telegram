# Design

## Context

The mention handler is a `MessageHandler` with `filters.Entity(MessageEntity.MENTION)` in `bot/extensions/messages/__init__.py`. That filter looks only at `message.entities`, so a captioned media message never reaches the handler. Then `mention.py` checks with `message.parse_entities` that the mention is addressed to this bot, and that method also reads only the text. The project has no tests and no test tooling yet. Since `isolate-startup-side-effects`, the application can be built with a fake token and no environment.

## Goals / Non-Goals

**Goals:**
- Cover every scenario in `specs/group-mentions/spec.md` with tests that run offline.
- Make the caption scenarios pass without changing the outcome of any other scenario.

**Non-Goals:**
- Tests for commands, inline mode or direct messages beyond what the spec names.
- CI. Tests run locally until a workflow is set up as a separate change.

## Decisions

### Test through the real application, not by calling the callback

Each test builds the application with `create_application`, sends an `Update` through `Application.process_update` and counts the replies. The bug sits in the filter, not only in the callback. Calling `mention_callback` directly would skip the filter, and the caption tests would pass before the fix.

### Offline application in a fixture

The `application` fixture in `tests/conftest.py`:

- builds the application with a fake token;
- stubs `get_me` with a fixed bot user `@no_telegram_bot`, because `Application.initialize` calls it and handlers read `context.bot.username`;
- initializes the application and shuts it down after the test.

Before the stubbed `get_me` runs, the fixture also sets the bot's private `_bot_user`, because PTB fills that field inside the real `get_me`. This private detail of PTB is the price of an offline test. If an update of PTB breaks it, a test fails loudly rather than passing by mistake. An autouse fixture refuses any socket connection, so a missed stub fails the test instead of reaching Telegram.

Alternative: run a local fake Bot API server. That is a lot more machinery for five handlers.

### Count replies with a patched `Message.reply_text`

A `reply_text` fixture replaces `Message.reply_text` with an `AsyncMock` through `monkeypatch`. Every handler replies through that method, so the number of awaits is the number of replies the bot would send. Tests that only assert "no reply" or "exactly one reply" do not depend on which reason is chosen.

### `pytest` and `pytest-asyncio` as development dependencies

These go in `[dependency-groups] dev` in `pyproject.toml`, which uv installs by default and the Dockerfile leaves out (`UV_NO_DEV=1`). The handlers are coroutines, and `process_update` must be awaited, so the tests need pytest-asyncio. `asyncio_mode = "auto"` avoids marking every test.

### The fix: accept caption mentions in the filter, read both in the callback

The filter becomes `filters.Entity(MENTION) | filters.CaptionEntity(MENTION)`, and the callback looks for the bot in the union of `parse_entities` and `parse_caption_entities`. A message has either text or a caption, never both, so the bot still replies once at most.

### Tests mirror the package layout

The scenarios belong to the `messages` extension, so the tests go in `tests/extensions/test_messages.py`. Similar scenarios are grouped with `pytest.mark.parametrize` and named with `pytest.param(..., id=...)`.

## Risks / Trade-offs

- [The fixture relies on PTB's private `_bot_user`] → Kept to one place in `conftest.py`. A PTB update that changes it fails the tests and does not hide bugs.
- [Patching `Message.reply_text` would miss a handler that replies through another method] → Every handler today uses `reply_text`. A handler that replies another way would show up as a "no reply" failure in its own test.

## Migration Plan

None. The deployed image does not include development dependencies, and the commands to run the bot do not change.
