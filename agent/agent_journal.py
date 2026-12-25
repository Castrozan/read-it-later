from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

AGENT_NAME = "ril"
CLAWDE_RUNNER = "clawde"
WAKES_PER_DAY = 2
PROMPTS_PER_DAY = 6


def state_directory() -> Path:
    return Path.home() / ".local/state/ril-agent"


def lease_path() -> Path:
    return Path.home() / "clawde/on-demand" / f"{AGENT_NAME}.json"


def read_json(path: Path, default: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def read_settings() -> dict:
    return read_json(
        state_directory() / "settings.json", {"runner": CLAWDE_RUNNER, "paused": False}
    )


def change_settings(**changes: object) -> None:
    settings = {**read_settings(), **changes}
    state_directory().mkdir(parents=True, exist_ok=True)
    (state_directory() / "settings.json").write_text(
        json.dumps(settings, indent=2) + "\n", encoding="utf-8"
    )


def read_events() -> list[dict]:
    events_path = state_directory() / "events.jsonl"
    if not events_path.exists():
        return []
    return [
        json.loads(line)
        for line in events_path.read_text(encoding="utf-8").splitlines()
    ]


def append_event(event_name: str, **details: object) -> None:
    event = {"at": datetime.now().isoformat(), "event": event_name, **details}
    state_directory().mkdir(parents=True, exist_ok=True)
    with (state_directory() / "events.jsonl").open("a", encoding="utf-8") as events:
        events.write(json.dumps(event, ensure_ascii=False) + "\n")


def open_question(events: list[dict]) -> dict | None:
    for event in reversed(events):
        if event["event"] == "asked":
            return event
        if event["event"] == "settled":
            return None
    return None


def count_today(events: list[dict], event_name: str) -> int:
    today = datetime.now().date().isoformat()
    return sum(
        event["event"] == event_name and event["at"].startswith(today)
        for event in events
    )


def lease_started_at() -> str:
    return read_json(lease_path(), {"started_at": ""})["started_at"]


def prompt_is_due(events: list[dict]) -> bool:
    lease_start = lease_started_at()
    if not lease_start or read_settings()["paused"]:
        return False
    if count_today(events, "prompted") >= PROMPTS_PER_DAY:
        return False
    return not any(
        event["event"] == "prompted" and event["at"] >= lease_start for event in events
    )


def last_seen_capture(events: list[dict]) -> str:
    return max(
        (event["captured"] for event in events if event["event"] == "woken"), default=""
    )
