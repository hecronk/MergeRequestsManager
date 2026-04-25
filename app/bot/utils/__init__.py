from __future__ import annotations

import re

GITLAB_MR_PATTERN = re.compile(
    r'https?://[^\s]*gitlab[^\s]*/merge_requests/\d+'
)


def extract_mr_url(text: str) -> str | None:
    match = GITLAB_MR_PATTERN.search(text)
    return match.group(0) if match else None


def extract_priority(text: str) -> str:
    text_lower = text.lower()
    if '#hot' in text_lower:
        return 'hot'
    if '#low' in text_lower:
        return 'low'
    return 'normal'
