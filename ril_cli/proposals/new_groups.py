from __future__ import annotations

from proposals.cards import CardsInvalid
from proposals.git_worktrees import branch_worktree, fetch_reference, git
from proposals.proposal_context import (
    PULL_REQUEST_TITLE_PREFIX,
    ProposalContext,
    stored_group,
)
from proposals.pull_request_cards import render_pull_request_cards
from pull_requests import group_branch_name


def open_new_group(context: ProposalContext, group: dict) -> dict:
    branch = group_branch_name(context.proposal_date, group["topic_slug"])
    if git(context.repository_directory, "ls-remote", "--heads", "origin", branch):
        raise CardsInvalid(
            [f"branch {branch} already exists; target its pull request instead"]
        )
    stamped = stored_group(
        group, [{**card, "added_at": context.added_at} for card in group["cards"]]
    )
    start_reference = fetch_reference(context.repository_directory, "main")
    with branch_worktree(
        context.repository_directory, branch, start_reference
    ) as worktree:
        git(
            worktree,
            "commit",
            "--quiet",
            "--allow-empty",
            "-m",
            f"chore(ril): open {group['topic_slug']}",
        )
        git(worktree, "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}")
    created = context.forge.open_pull_request(
        branch,
        f"{PULL_REQUEST_TITLE_PREFIX}{group['title']}",
        render_pull_request_cards(stamped),
    )
    return {
        **created,
        "branch": branch,
        "added": [card["capture"] for card in group["cards"]],
        "revised": [],
    }
