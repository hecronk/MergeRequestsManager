from __future__ import annotations

import logging

from aiogram import Router
from aiogram.types import MessageReactionUpdated

from app.db.session import async_session_factory
from app.services.merge_request_service import MergeRequestService
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)
router = Router()


@router.message_reaction()
async def handle_reaction(event: MessageReactionUpdated) -> None:
    if not event.new_reaction:
        return

    chat_id = event.chat.id
    message_id = event.message_id

    async with async_session_factory() as session:
        service = MergeRequestService(session)
        mr = await service.get_mr_by_message(chat_id, message_id)
        if mr is None:
            return

        bot_message_id = mr.bot_message_id
        await service.mark_reacted(mr.id)
        logger.info("Marked MR %s as reacted", mr.id)

        if bot_message_id is not None:
            notification_service = NotificationService(event.bot)
            await notification_service.delete_notification(
                event.bot, chat_id, bot_message_id
            )
