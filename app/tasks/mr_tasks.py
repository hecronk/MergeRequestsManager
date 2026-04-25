from __future__ import annotations

import asyncio
import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


async def _run_sla_check() -> None:
    from aiogram import Bot
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from app.core.config import settings
    from app.services.merge_request_service import MergeRequestService
    from app.services.notification_service import NotificationService

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    bot = Bot(token=settings.BOT_TOKEN)
    notification_service = NotificationService(bot)

    try:
        async with session_factory() as session:
            service = MergeRequestService(session)
            pending_mrs = await service.get_pending_mrs()

            for mr in pending_mrs:
                if service.is_sla_exceeded(mr):
                    try:
                        bot_message_id = await notification_service.send_notification(bot, mr)
                        await service.set_notified(mr.id, bot_message_id)
                        logger.info("Notified for MR %s (chat=%s)", mr.id, mr.chat_id)
                    except Exception as exc:
                        logger.error("Failed to notify MR %s: %s", mr.id, exc)
    finally:
        await bot.session.close()
        await engine.dispose()


@celery_app.task(name="app.tasks.mr_tasks.check_sla_and_notify")
def check_sla_and_notify() -> None:
    asyncio.run(_run_sla_check())
