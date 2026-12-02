# Tasks

## 1. Baseline

- [x] 1.1 Run `uv sync`, then record how the current code fails to start with an empty token: `TELEGRAM_TOKEN= uv run python -O -m bot` (the real environment takes precedence over `.env`, so polling never starts with the production token). Verify the exception type and message are saved for comparison in 3.2

## 2. Reasons and application

- [x] 2.1 Create `bot/reasons.py` that loads `REASONS` from `reasons.json`, and switch every handler under `bot/extensions/` to `from ...reasons import REASONS`. Verify that `grep -rn "from bot import" bot` finds nothing and that `env -u TELEGRAM_TOKEN uv run python -c "import bot.extensions.commands, bot.extensions.inline, bot.extensions.messages; from bot.reasons import REASONS; print(len(REASONS))"` prints 1055
- [x] 2.2 Create `bot/application.py` with `create_application(token: str) -> Application`, which builds the application with `AIORateLimiter` and calls `register_extensions`. Verify that building it with a fake token and no `TELEGRAM_TOKEN` makes no network calls and registers the same five handlers as before: `/no`, `/start`, inline, direct message, mention

## 3. Entry point

- [x] 3.1 Move reading `.env`, configuring logging and reading `TELEGRAM_TOKEN` into `main()` in `bot/__main__.py`, behind a `__main__` guard, in the order given in design.md. Rewrite the `httpx` comment to say that its INFO logs contain request URLs with the bot token, and leave `bot/__init__.py` empty. Verify that `env -u TELEGRAM_TOKEN uv run python -c "import bot, bot.__main__"` neither fails nor starts the bot, and that `git diff` shows no change to the log format
- [x] 3.2 Check that `TELEGRAM_TOKEN= uv run python -O -m bot` fails with the same exception type and message as in 1.1, and that the output contains no token
