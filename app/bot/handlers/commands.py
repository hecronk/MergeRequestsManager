from __future__ import annotations

import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.reply(
        "👋 MR Manager Bot запущен!\n"
        "Отправляйте ссылки на Merge Requests в этот чат, "
        "и я буду напоминать о ревью, если никто не поставит реакцию."
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.reply(
        "📋 Как пользоваться MR Manager Bot:\n\n"
        "Просто отправьте ссылку на GitLab MR в чат.\n\n"
        "🏷 Приоритеты:\n"
        "  #hot — SLA 8 часов\n"
        "  #normal — SLA 16 часов\n"
        "  #low — SLA 36 часов\n\n"
        "После ревью поставьте реакцию на сообщение — уведомления прекратятся."
    )
