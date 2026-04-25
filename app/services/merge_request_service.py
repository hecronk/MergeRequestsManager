from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.merge_request import MergeRequest
from app.db.repositories.merge_request_repository import MergeRequestRepository

MOSCOW_TZ = ZoneInfo("Europe/Moscow")

SLA_HOURS: dict[str, int] = {
    "hot": 8,
    "normal": 16,
    "low": 36,
}


class MergeRequestService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self._repo = MergeRequestRepository(session)

    async def create_mr(
        self,
        chat_id: int,
        message_id: int,
        url: str,
        priority: str = "normal",
    ) -> MergeRequest:
        return await self._repo.create(
            chat_id=chat_id,
            message_id=message_id,
            url=url,
            priority=priority,
        )

    async def get_mr_by_message(
        self, chat_id: int, message_id: int
    ) -> MergeRequest | None:
        return await self._repo.get_by_message(chat_id, message_id)

    async def mark_reacted(self, mr_id: int) -> None:
        result = await self.session.get(MergeRequest, mr_id)
        if result is not None:
            result.has_reaction = True
            await self.session.commit()

    async def set_notified(self, mr_id: int, bot_message_id: int) -> None:
        result = await self.session.get(MergeRequest, mr_id)
        if result is not None:
            result.notified = True
            result.bot_message_id = bot_message_id
            await self.session.commit()

    async def get_pending_mrs(self) -> list[MergeRequest]:
        return await self._repo.get_pending()

    def get_sla_hours(self, priority: str) -> int:
        return SLA_HOURS.get(priority, SLA_HOURS["normal"])

    def is_sla_exceeded(self, mr: MergeRequest) -> bool:
        sla_hours = self.get_sla_hours(mr.priority)
        now_naive = datetime.now(MOSCOW_TZ).replace(tzinfo=None)
        elapsed = (now_naive - mr.created_at).total_seconds()
        return elapsed > sla_hours * 3600
