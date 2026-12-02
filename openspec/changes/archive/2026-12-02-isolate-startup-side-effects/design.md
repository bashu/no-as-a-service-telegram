# Design

## Context

`bot/__init__.py` does four things when it is imported: it reads `.env` through environs, calls `logging.basicConfig`, loads `reasons.json` and builds the `Application` from `TELEGRAM_TOKEN`. Every handler imports `REASONS` with `from bot import REASONS`, so importing a handler runs all four. `bot/__main__.py` registers the extensions and starts polling. See proposal.md for why this has to change.

## Goals / Non-Goals

**Goals:**
- Handler modules and the reasons can be imported with no token and no `.env`.
- Reading the environment, configuring logging and building the application happen only in the entry point.

**Non-Goals:**
- Replacing `bot/__main__.py` with a `[project.scripts]` entry point. That is a separate topic, and the Dockerfile and the Procfile depend on `python -m bot`.
- Removing the repeated `random.choice(REASONS)` in the handlers.
- Adding tests and pytest. They come with `handle-caption-mentions`, which this change unblocks.

## Decisions

### The reasons stay a module-level constant in `bot/reasons.py`

`REASONS` is loaded from `reasons.json` when `bot/reasons.py` is imported. Reading a data file that ships inside the package is not one of the external effects the project rules forbid at import time: network, processes, writing files, background work. It also keeps the handlers unchanged apart from their import line.

Alternative: a cached `load_reasons()` function. Every handler would need to call it, which changes more code for no benefit.

### `create_application(token)` in `bot/application.py`

This function builds the `Application` with `AIORateLimiter` and calls `register_extensions`, so it returns an application that is ready to run. It takes the token as an argument and does not read the environment itself. That lets a check or a test build the application with a fake token: building it makes no network calls.

Alternative: build the application inside `main()`. Then the only way to check how it is put together is to start the bot.

### `main()` in `bot/__main__.py`, with a `__main__` guard

`main()` does the following, in this order:

1. Read `.env`.
2. Configure logging, including the `httpx` level.
3. Read `TELEGRAM_TOKEN`.
4. Call `create_application`.
5. Run polling.

This is the same order as now, so logging is set up before any error about the token. The guard keeps `main()` from running if the module is ever imported.

Moving the `read_env()` call keeps the same `.env` lookup. When called with no path, environs starts from the directory of the file that calls it and walks up. Both the old caller (`bot/__init__.py`) and the new one (`bot/__main__.py`) are in `bot/`.

### `bot/__init__.py` becomes empty

It stays as the package marker. Nothing is re-exported from it, because importing a package should not pull in its startup.

### Relative imports inside the package

The project rules require relative imports, and these lines change anyway. Handlers use `from ...reasons import REASONS`, and the entry point uses `from .application import create_application`.

## Risks / Trade-offs

- [Something outside the repository imports `bot.application` or `bot.REASONS`] → Nothing in the repository does, and the project has not been published as a library. The old names are not kept.
- [Starting the bot to check the change would use the production token from `.env`, and a second copy makes Telegram return `Conflict` to the running bot] → Do not start polling. Check imports without a token, build the application with a fake token, and check the startup error with an empty `TELEGRAM_TOKEN`: the real environment takes precedence over `.env`.

## Migration Plan

None: deployment commands and configuration do not change. Rolling back means reverting the commit.
