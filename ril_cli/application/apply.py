from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from application.card_actions import (
    CardActionContext,
    apply_session_bundle,
    apply_single_card,
)
from forge_adapter import ForgeAdapter, ForgeUnavailable
from proposals.pull_request_cards import (
    PullRequestCardsUnreadable,
    cards_for_pull_request,
    fetch_linked_card_branches,
    parse_pull_request_cards,
    render_pull_request_cards,
)
from pull_requests import is_group_branch, serial_group_update, written_by_the_watcher

SETTLED_STATUSES = ("recorded", "already-done", "missing")
OPEN_STATES = ("OPEN", "OPENED")


class ApplyRefused(RuntimeError):
    pass


@dataclass(frozen=True)
class ApplyRequest:
    pull_request_number: int
    approval_comment_id: str
    repository_directory: Path
    forge: ForgeAdapter
    actions: CardActionContext


def approval_comment(pull_request: dict, comment_id: str) -> dict:
    matching = [
        comment
        for comment in pull_request.get("comments") or []
        if str(comment.get("id")) == comment_id
    ]
    if not matching:
        raise ApplyRefused(
            f"pull request {pull_request['number']} has no comment {comment_id}"
        )
    if written_by_the_watcher(matching[0]):
        raise ApplyRefused(
            f"comment {comment_id} is the watcher's own, not an approval"
        )
    return matching[0]


def instant(timestamp: str) -> datetime:
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


def split_by_approval(
    cards: list[dict], approved_at: str
) -> tuple[list[dict], list[dict]]:
    covered = [
        card for card in cards if instant(card["added_at"]) <= instant(approved_at)
    ]
    return covered, [card for card in cards if card not in covered]


def card_results(
    request: ApplyRequest, group: dict, covered: list[dict], pull_request: dict
) -> list[dict]:
    single_results = [
        apply_single_card(request.actions, card)
        for card in covered
        if card["action"] != "session"
    ]
    session_cards = [card for card in covered if card["action"] == "session"]
    if not session_cards:
        return single_results
    return single_results + apply_session_bundle(
        request.actions, group, session_cards, pull_request
    )


def every_card_settled(results: list[dict], uncovered: list[dict]) -> bool:
    return not uncovered and all(
        result["status"] in SETTLED_STATUSES for result in results
    )


def close_group(request: ApplyRequest, group: dict) -> str:
    try:
        request.forge.replace_body(
            request.pull_request_number,
            render_pull_request_cards({**group, "settled": True}),
        )
        request.forge.close(request.pull_request_number)
    except ForgeUnavailable as error:
        return f"close-failed: {error}"
    return "closed"


def settled_in_pull_request(pull_request: dict) -> bool:
    try:
        return (
            parse_pull_request_cards(pull_request.get("body") or "").get("settled")
            is True
        )
    except PullRequestCardsUnreadable:
        return False


def apply_pull_request(request: ApplyRequest) -> dict:
    with serial_group_update():
        pull_request = request.forge.pull_request(request.pull_request_number)
        approval = approval_comment(pull_request, request.approval_comment_id)
        if not is_group_branch(str(pull_request.get("headRefName", ""))):
            raise ApplyRefused(
                f"pull request {request.pull_request_number} is not a RIL group"
            )
        state = str(pull_request.get("state", "")).upper()
        if state == "MERGED" or (
            state == "CLOSED" and settled_in_pull_request(pull_request)
        ):
            return {
                "pull_request": request.pull_request_number,
                "results": [],
                "not_covered_by_the_approval": [],
                "closure": "already-closed",
            }
        if state not in OPEN_STATES:
            raise ApplyRefused(f"pull request {request.pull_request_number} is {state}")
        fetch_linked_card_branches(request.repository_directory, [pull_request])
        group = cards_for_pull_request(request.repository_directory, pull_request)
        covered, uncovered = split_by_approval(group["cards"], approval["createdAt"])
        results = card_results(request, group, covered, pull_request)
        closure = (
            close_group(request, group)
            if every_card_settled(results, uncovered)
            else "open"
        )
        return {
            "pull_request": request.pull_request_number,
            "results": results,
            "not_covered_by_the_approval": [card["capture"] for card in uncovered],
            "closure": closure,
        }
