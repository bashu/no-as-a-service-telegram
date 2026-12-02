import logging

from environs import Env
from telegram import Update

from .application import create_application


def main() -> None:
    """Start the bot and poll Telegram for updates until stopped."""
    env = Env()
    env.read_env()  # .env is optional; real environment variables take precedence

    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        level=logging.INFO,
    )
    # At INFO, httpx logs every request URL, and Bot API URLs contain the bot token
    logging.getLogger("httpx").setLevel(logging.WARNING)

    application = create_application(env.str("TELEGRAM_TOKEN"))
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
