from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

from proposals.git_worktrees import file_at_reference, git

CARD_DATA_MARKER = "<!-- ril-cards -->"
CARD_DATA_BLOCK = re.compile(
    re.escape(CARD_DATA_MARKER) + r"\s*```json\n(?P<data>.*?)\n```", re.DOTALL
)
LINKED_CARD_FILE = re.compile(r"^Decision file: `(?P<path>[^`\n]+)`$", re.MULTILINE)
TABLE_HEADER = "| # | Capture | TL;DR | Action | Why | Already covered | Second Brain direction | Systems | Local | Lucas's note |"
TABLE_RULE = "|---|---|---|---|---|---|---|---|---|---|"
ANSWER_GUIDE = (
    "Answer on the pull request in plain language: approve the table as it stands, change any card "
    '("drop 3", "session for 2 on kira"), or ask. Captures added after your approval need a new one.'
)


class PullRequestCardsUnreadable(ValueError):
    pass


def table_cell(value) -> str:
    text = "; ".join(map(str, value)) if isinstance(value, list) else str(value)
    return text.replace("|", "\\|").replace("\n", " ").strip() or "-"


def action_cell(card: dict) -> str:
    if card["action"] == "file":
        return f"file → {card['entry']['title']} ({card['entry']['theme_moc']})"
    return card["action"]


def card_row(position: int, card: dict) -> str:
    cells = [
        str(position),
        f"[{table_cell(card['capture'].removesuffix('.md'))}]({card['origin_url']})",
        table_cell(card["tldr"]),
        table_cell(action_cell(card)),
        table_cell(card["reason"]),
        table_cell(card["covered_evidence"]),
        table_cell(card["second_brain_direction"]),
        table_cell(card["systems"]),
        "yes" if card["runs_locally_on_chise"] else "no",
        table_cell(card["lucas_note"]),
    ]
    return f"| {' | '.join(cells)} |"


def cards_table(group: dict) -> str:
    rows = [card_row(position, card) for position, card in enumerate(group["cards"], 1)]
    return "\n".join([TABLE_HEADER, TABLE_RULE, *rows])


def session_section(group: dict) -> str:
    session = group.get("session")
    if not session:
        return ""
    done_when = "\n".join(f"- {item}" for item in session["done_when"])
    constraints = "\n".join(f"- {item}" for item in session["constraints"])
    return f"\n## Session on {session['host']}\n\nDone when:\n{done_when}\n\nConstraints:\n{constraints}\n"


def render_summary(group: dict) -> str:
    return f"**Bundle goal:** {group['bundle_goal']}\n\n{cards_table(group)}\n{session_section(group)}\n{ANSWER_GUIDE}\n"


def render_pull_request_cards(group: dict) -> str:
    card_data = json.dumps(group, indent=2, ensure_ascii=False)
    return (
        f"{render_summary(group)}\n<details><summary>Card data</summary>\n\n"
        f"{CARD_DATA_MARKER}\n```json\n{card_data}\n```\n\n</details>\n"
    )


def parse_pull_request_cards(text: str) -> dict:
    matched_blocks = list(CARD_DATA_BLOCK.finditer(text))
    if not matched_blocks:
        raise PullRequestCardsUnreadable("the pull request carries no card data block")
    try:
        group = json.loads(matched_blocks[-1].group("data"))
    except json.JSONDecodeError as error:
        raise PullRequestCardsUnreadable(
            f"the card data block is not JSON: {error}"
        ) from error
    if not isinstance(group, dict) or not isinstance(group.get("cards"), list):
        raise PullRequestCardsUnreadable(
            "the card data block must contain a group with cards"
        )
    return group


def linked_card_path(pull_request: dict) -> PurePosixPath | None:
    body = pull_request.get("body") or ""
    if CARD_DATA_BLOCK.search(body):
        return None
    match = LINKED_CARD_FILE.search(body)
    if match is None:
        return None
    path = PurePosixPath(match.group("path"))
    if path.is_absolute() or ".." in path.parts or path.suffix != ".md":
        raise PullRequestCardsUnreadable("the pull request has an invalid card path")
    return path


def fetch_linked_card_branches(
    repository_directory: Path, pull_requests: list[dict]
) -> None:
    branches = [
        f"refs/heads/{pull_request['headRefName']}"
        for pull_request in pull_requests
        if linked_card_path(pull_request) is not None
    ]
    if branches:
        git(repository_directory, "fetch", "--quiet", "origin", *branches)


def cards_for_pull_request(repository_directory: Path, pull_request: dict) -> dict:
    file_path = linked_card_path(pull_request)
    if file_path is None:
        return parse_pull_request_cards(pull_request.get("body") or "")
    return parse_pull_request_cards(
        file_at_reference(
            repository_directory,
            f"refs/remotes/origin/{pull_request['headRefName']}",
            str(file_path),
        )
    )
