from __future__ import annotations

from proposals.cards import CardsInvalid
from proposals.proposal_context import ProposalContext, stored_group
from proposals.pull_request_cards import (
    cards_for_pull_request,
    fetch_linked_card_branches,
    render_pull_request_cards,
)
from pull_requests import is_group_branch, signed_by_the_watcher


def merged_cards(
    existing_cards: list[dict], incoming_cards: list[dict], added_at: str
) -> tuple[list[dict], list[str], list[str]]:
    incoming_by_capture = {card["capture"]: card for card in incoming_cards}
    existing_captures = {card["capture"] for card in existing_cards}
    kept = [
        {**incoming_by_capture.get(card["capture"], card), "added_at": card["added_at"]}
        for card in existing_cards
    ]
    added = [
        {**card, "added_at": added_at}
        for card in incoming_cards
        if card["capture"] not in existing_captures
    ]
    revised = [
        card["capture"]
        for card in incoming_cards
        if card["capture"] in existing_captures
    ]
    return kept + added, [card["capture"] for card in added], revised


def extension_comment(added: list[str], revised: list[str]) -> str:
    lines = [f"- added: {capture}" for capture in added] + [
        f"- revised: {capture}" for capture in revised
    ]
    caution = (
        "An approval written before this comment does not cover the added captures."
    )
    return signed_by_the_watcher("\n".join(["Updated the group:", *lines, "", caution]))


def extend_group(context: ProposalContext, group: dict) -> dict:
    number = group["target_pull_request"]
    pull_request = context.forge.pull_request(number)
    branch = str(pull_request.get("headRefName", ""))
    if str(pull_request.get("state", "")).upper() not in (
        "OPEN",
        "OPENED",
    ) or not is_group_branch(branch):
        raise CardsInvalid([f"pull request {number} is not an open RIL group"])
    fetch_linked_card_branches(context.repository_directory, [pull_request])
    existing = cards_for_pull_request(context.repository_directory, pull_request)
    cards, added, revised = merged_cards(
        existing["cards"], group["cards"], context.added_at
    )
    merged = {
        **stored_group(existing, cards),
        "bundle_goal": group["bundle_goal"],
        **({"session": group["session"]} if group.get("session") else {}),
    }
    context.forge.replace_body(number, render_pull_request_cards(merged))
    context.forge.comment(number, extension_comment(added, revised))
    return {
        "number": number,
        "url": pull_request.get("url", ""),
        "branch": branch,
        "added": added,
        "revised": revised,
    }
