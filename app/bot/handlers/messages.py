from __future__ import annotations

import logging

from aiogram import Router
from aiogram.filters import ChatMemberUpdatedFilter
from aiogram.types import Message

from app.bot.utils import extract_mr_url, extract_priority
from app.db.session import async_session_factory
from app.services.merge_request_service import MergeRequestService

logger = logging.getLogger(__name__)
router = Router()


async def _handle_mr_message(message: Message) -> None:
    text = message.text or message.caption or ""
    url = extract_mr_url(text)
    if not url:
        return

    priority = extract_priority(text)
    chat_id = message.chat.id
    message_id = message.message_id

    async with async_session_factory() as session:
        service = MergeRequestService(session)
        existing = await service.get_mr_by_message(chat_id, message_id)
        if existing is None:
            await service.create_mr(
                chat_id=chat_id,
                message_id=message_id,
                url=url,
                priority=priority,
            )
            logger.info(
                "Saved MR url=%s priority=%s chat=%s msg=%s",
                url,
                priority,
                chat_id,
                message_id,
            )
        else:
            logger.debug("MR already exists for message %s in chat %s", message_id, chat_id)


@router.message()
async def handle_new_message(message: Message) -> None:
    await _handle_mr_message(message)


@router.edited_message()
async def handle_edited_message(message: Message) -> None:
    await _handle_mr_message(message)
