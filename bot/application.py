from telegram.ext import AIORateLimiter, Application

from .extensions import register_extensions


def create_application(token: str) -> Application:
    """Build the bot with every extension registered, ready to run.

    Building makes no requests to Telegram.
    """
    # Throttles our outgoing requests to stay under Telegram's flood limits
    application = (
        Application.builder().token(token).rate_limiter(AIORateLimiter()).build()
    )

    register_extensions(application)

    return application
