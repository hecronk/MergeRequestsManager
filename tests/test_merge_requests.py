from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.bot.utils import extract_mr_url, extract_priority
from app.db.models.merge_request import MergeRequest
from app.services.merge_request_service import MergeRequestService


def test_parse_priority_hot():
    assert extract_priority("Please review #hot") == "hot"


def test_parse_priority_normal():
    assert extract_priority("review this #normal please") == "normal"


def test_parse_priority_default():
    assert extract_priority("review this MR") == "normal"


def test_parse_mr_url():
    text = "Check https://gitlab.com/mygroup/myproject/-/merge_requests/42 please"
    url = extract_mr_url(text)
    assert url == "https://gitlab.com/mygroup/myproject/-/merge_requests/42"


def test_parse_mr_url_not_found():
    assert extract_mr_url("no url here") is None


@pytest.mark.asyncio
async def test_create_mr(mr_service: MergeRequestService):
    mr = await mr_service.create_mr(
        chat_id=100,
        message_id=200,
        url="https://gitlab.com/group/project/-/merge_requests/1",
        priority="hot",
    )
    assert mr.id is not None
    assert mr.chat_id == 100
    assert mr.message_id == 200
    assert mr.url == "https://gitlab.com/group/project/-/merge_requests/1"
    assert mr.priority == "hot"
    assert mr.has_reaction is False
    assert mr.notified is False


@pytest.mark.asyncio
async def test_get_mr_by_message(mr_service: MergeRequestService):
    await mr_service.create_mr(
        chat_id=100,
        message_id=300,
        url="https://gitlab.com/group/project/-/merge_requests/2",
        priority="normal",
    )
    mr = await mr_service.get_mr_by_message(100, 300)
    assert mr is not None
    assert mr.message_id == 300


@pytest.mark.asyncio
async def test_mark_reacted(mr_service: MergeRequestService):
    mr = await mr_service.create_mr(
        chat_id=100,
        message_id=400,
        url="https://gitlab.com/group/project/-/merge_requests/3",
        priority="normal",
    )
    assert mr.has_reaction is False
    await mr_service.mark_reacted(mr.id)
    updated = await mr_service.get_mr_by_message(100, 400)
    assert updated is not None
    assert updated.has_reaction is True


@pytest.mark.asyncio
async def test_sla_hot_exceeded(mr_service: MergeRequestService):
    mr = MergeRequest(
        chat_id=100,
        message_id=500,
        url="https://gitlab.com/group/project/-/merge_requests/4",
        priority="hot",
        created_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=9),
        has_reaction=False,
        notified=False,
    )
    assert mr_service.is_sla_exceeded(mr) is True


@pytest.mark.asyncio
async def test_sla_normal_not_exceeded(mr_service: MergeRequestService):
    mr = MergeRequest(
        chat_id=100,
        message_id=600,
        url="https://gitlab.com/group/project/-/merge_requests/5",
        priority="normal",
        created_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=10),
        has_reaction=False,
        notified=False,
    )
    assert mr_service.is_sla_exceeded(mr) is False
