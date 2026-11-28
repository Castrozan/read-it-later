from __future__ import annotations

from pathlib import Path

from proposals.git_worktrees import GitOperationFailed
from proposals.pull_request_cards import (
    PullRequestCardsUnreadable,
    cards_for_pull_request,
    fetch_linked_card_branches,
)


def open_group(repository_directory: Path, pull_request: dict) -> dict:
    branch = str(pull_request["headRefName"])
    summary = {
        "number": pull_request["number"],
        "title": pull_request.get("title", ""),
        "branch": branch,
        "url": pull_request.get("url", ""),
    }
    try:
        group = cards_for_pull_request(repository_directory, pull_request)
    except (GitOperationFailed, PullRequestCardsUnreadable) as error:
        return {**summary, "bundle_goal": "", "captures": [], "unreadable": str(error)}
    return {
        **summary,
        "topic_slug": group["topic_slug"],
        "bundle_goal": group["bundle_goal"],
        "captures": [card["capture"] for card in group["cards"]],
    }


def open_groups(repository_directory: Path, pull_requests: list[dict]) -> list[dict]:
    fetch_linked_card_branches(repository_directory, pull_requests)
    return [
        open_group(repository_directory, pull_request) for pull_request in pull_requests
    ]


def captures_listed_in(groups: list[dict]) -> set[str]:
    return {capture for group in groups for capture in group["captures"]}
