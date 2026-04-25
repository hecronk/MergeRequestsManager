from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.db.models.merge_request import MergeRequest
from app.services.merge_request_service import MergeRequestService
from app.services.notification_service import NotificationService


def _make_mr(**kwargs) -> MergeRequest:
    defaults = dict(
        id=1,
        chat_id=100,
        message_id=200,
        url="https://gitlab.com/group/project/-/merge_requests/1",
        priority="hot",
        created_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=9),
        has_reaction=False,
        notified=False,
        bot_message_id=None,
    )
    defaults.update(kwargs)
    mr = MergeRequest()
    for key, value in defaults.items():
        setattr(mr, key, value)
    return mr


@pytest.mark.asyncio
async def test_send_notification(mock_bot):
    sent_message = MagicMock()
    sent_message.message_id = 999
    mock_bot.send_message = AsyncMock(return_value=sent_message)

    service = NotificationService(mock_bot)
    mr = _make_mr()

    bot_message_id = await service.send_notification(mock_bot, mr)

    assert bot_message_id == 999
    mock_bot.send_message.assert_awaited_once()
    call_kwargs = mock_bot.send_message.call_args
    assert call_kwargs.kwargs["chat_id"] == mr.chat_id
    assert call_kwargs.kwargs["reply_to_message_id"] == mr.message_id
    assert mr.url in call_kwargs.kwargs["text"]


@pytest.mark.asyncio
async def test_delete_notification(mock_bot):
    mock_bot.delete_message = AsyncMock()
    service = NotificationService(mock_bot)

    await service.delete_notification(mock_bot, chat_id=100, bot_message_id=999)

    mock_bot.delete_message.assert_awaited_once_with(chat_id=100, message_id=999)


@pytest.mark.asyncio
async def test_set_notified(mr_service: MergeRequestService):
    mr = await mr_service.create_mr(
        chat_id=100,
        message_id=700,
        url="https://gitlab.com/group/project/-/merge_requests/6",
        priority="hot",
    )
    assert mr.notified is False
    assert mr.bot_message_id is None

    await mr_service.set_notified(mr.id, bot_message_id=888)

    updated = await mr_service.get_mr_by_message(100, 700)
    assert updated is not None
    assert updated.notified is True
    assert updated.bot_message_id == 888


@pytest.mark.asyncio
async def test_reaction_cancels_notification(mr_service: MergeRequestService):
    mr = await mr_service.create_mr(
        chat_id=100,
        message_id=800,
        url="https://gitlab.com/group/project/-/merge_requests/7",
        priority="normal",
    )
    await mr_service.set_notified(mr.id, bot_message_id=777)
    await mr_service.mark_reacted(mr.id)

    updated = await mr_service.get_mr_by_message(100, 800)
    assert updated is not None
    assert updated.has_reaction is True

    pending = await mr_service.get_pending_mrs()
    pending_ids = [m.id for m in pending]
    assert mr.id not in pending_ids
