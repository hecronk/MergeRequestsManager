from __future__ import annotations

import asyncio
import logging

from app.bot.bot import create_bot, create_dispatcher
from app.core.logging import setup_logging


async def main() -> None:
    setup_logging()
    bot = create_bot()
    dp = create_dispatcher()

    logging.getLogger(__name__).info("Starting MR Manager Bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
