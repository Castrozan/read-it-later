from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from forge_adapter import ForgeAdapter

PULL_REQUEST_TITLE_PREFIX = "RIL: "


@dataclass(frozen=True)
class ProposalContext:
    repository_directory: Path
    inbox_directory: Path
    forge: ForgeAdapter
    now: datetime

    @property
    def added_at(self) -> str:
        return self.now.astimezone(timezone.utc).isoformat(timespec="seconds")

    @property
    def proposal_date(self) -> str:
        return self.now.astimezone().date().isoformat()


def stored_group(group: dict, cards: list[dict]) -> dict:
    kept_fields = {
        name: value
        for name, value in group.items()
        if name not in ("target_pull_request", "cards", "settled")
    }
    return {**kept_fields, "cards": cards}
