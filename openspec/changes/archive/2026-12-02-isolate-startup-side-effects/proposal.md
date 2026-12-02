# Proposal

## Why

Importing anything from the `bot` package reads `.env`, configures global logging and builds the Telegram application, which fails without `TELEGRAM_TOKEN`. Handlers cannot be imported or tested without a token, and library code changes global state just by being imported. This blocks the tests planned for `handle-caption-mentions`.

## What Changes

- Importing the package and its handlers no longer reads the environment, configures logging or builds the application. They only load the bundled list of reasons.
- Reading `.env`, configuring logging and building the application move to the entry point and run only when the bot starts.
- Imports inside the package become relative.
- The comment on the `httpx` log level states the real reason: at INFO, it logs request URLs, which contain the bot token.
- No observable behavior changes: the same start command, the same `.env` handling and precedence, the same log format, the same error when the token is missing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: this is a refactor with no change in behavior, so the change sets `skip_specs: true`.

## Impact

- Code: `bot/__init__.py`, `bot/__main__.py`, two new modules for the reasons and the application, and the imports in every handler module under `bot/extensions/`.
- Deployment: none. `python -m bot`, the Dockerfile and the Procfile keep working as they are.
- Dependencies: none.
