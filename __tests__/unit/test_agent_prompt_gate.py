import json
from datetime import datetime, timedelta

import agent_journal
import pytest


@pytest.fixture(autouse=True)
def home_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def start_lease(home_directory, started_at: datetime) -> None:
    lease_path = home_directory / "clawde/on-demand/ril.json"
    lease_path.parent.mkdir(parents=True, exist_ok=True)
    lease_path.write_text(json.dumps({"started_at": started_at.isoformat()}))


def prompt_is_due() -> bool:
    return agent_journal.prompt_is_due(agent_journal.read_events())


def test_an_agent_without_a_lease_is_never_prompted():
    assert not prompt_is_due()


def test_each_start_prompts_once_even_after_the_question_is_settled(home_directory):
    start_lease(home_directory, datetime.now() - timedelta(minutes=1))
    assert prompt_is_due()
    agent_journal.append_event("prompted")
    agent_journal.append_event("asked", capture="a.md")
    agent_journal.append_event("settled", capture="a.md", verdict="drop")
    assert not prompt_is_due()


def test_a_restarted_agent_is_prompted_about_its_open_question(home_directory):
    agent_journal.append_event("prompted")
    agent_journal.append_event("asked", capture="a.md")
    start_lease(home_directory, datetime.now() + timedelta(seconds=1))
    assert prompt_is_due()


def test_the_daily_limit_holds_across_restarts(home_directory):
    for _ in range(agent_journal.PROMPTS_PER_DAY):
        start_lease(home_directory, datetime.now())
        assert prompt_is_due()
        agent_journal.append_event("prompted")
    start_lease(home_directory, datetime.now())
    assert not prompt_is_due()


def test_pausing_silences_a_started_agent(home_directory):
    start_lease(home_directory, datetime.now())
    agent_journal.change_settings(paused=True)
    assert not prompt_is_due()
