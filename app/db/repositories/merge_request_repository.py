from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.merge_request import MergeRequest


class MergeRequestRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        chat_id: int,
        message_id: int,
        url: str,
        priority: str,
    ) -> MergeRequest:
        mr = MergeRequest(
            chat_id=chat_id,
            message_id=message_id,
            url=url,
            priority=priority,
            created_at=datetime.now(timezone.utc).replace(tzinfo=None),
            has_reaction=False,
            notified=False,
        )
        self.session.add(mr)
        await self.session.commit()
        await self.session.refresh(mr)
        return mr

    async def get_by_message(
        self, chat_id: int, message_id: int
    ) -> MergeRequest | None:
        result = await self.session.execute(
            select(MergeRequest).where(
                MergeRequest.chat_id == chat_id,
                MergeRequest.message_id == message_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_pending(self) -> list[MergeRequest]:
        result = await self.session.execute(
            select(MergeRequest).where(
                MergeRequest.has_reaction.is_(False),
                MergeRequest.notified.is_(False),
            )
        )
        return list(result.scalars().all())

    async def update(self, mr: MergeRequest) -> MergeRequest:
        await self.session.commit()
        await self.session.refresh(mr)
        return mr
