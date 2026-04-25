from __future__ import annotations

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Bot

from app.db.models.merge_request import MergeRequest

MOSCOW_TZ = ZoneInfo("Europe/Moscow")

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def send_notification(self, bot: Bot, mr: MergeRequest) -> int:
        now_naive = datetime.now(MOSCOW_TZ).replace(tzinfo=None)
        elapsed_seconds = (now_naive - mr.created_at).total_seconds()
        hours = int(elapsed_seconds // 3600)

        text = (
            f"⚠️ Merge Request требует ревью\n"
            f"Приоритет: #{mr.priority}\n"
            f"⏱ прошло: {hours} часов\n"
            f"🔗 {mr.url}\n"
            f"👉 Пожалуйста, поставьте реакцию после просмотра\n"
            f"✅ После выставления реакции это уведомление будет автоматически удалено"
        )

        sent = await bot.send_message(
            chat_id=mr.chat_id,
            text=text,
            reply_to_message_id=mr.message_id,
        )
        return sent.message_id

    async def delete_notification(
        self, bot: Bot, chat_id: int, bot_message_id: int
    ) -> None:
        try:
            await bot.delete_message(chat_id=chat_id, message_id=bot_message_id)
        except Exception as exc:
            logger.warning(
                "Failed to delete notification message %s in chat %s: %s",
                bot_message_id,
                chat_id,
                exc,
            )
