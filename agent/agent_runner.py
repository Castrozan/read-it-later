from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from agent_journal import AGENT_NAME, CLAWDE_RUNNER


def newest_capture() -> dict | None:
    listing = subprocess.run(
        ["ril", "list", "--claimable", "--limit", "1", "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    captures = json.loads(listing.stdout)["captures"]
    return captures[0] if captures else None


def start_runner(runner: str) -> None:
    if runner == CLAWDE_RUNNER:
        subprocess.run(["clawde", "start", AGENT_NAME], check=True)
        return
    prompt = Path(os.environ["RIL_AGENT_REMOTE_PROMPT"]).read_text(encoding="utf-8")
    subprocess.run(["a2a", "send", "--sender", AGENT_NAME, runner, prompt], check=True)


def notify(message: str) -> None:
    notification_command = os.environ.get("RIL_AGENT_NOTIFICATION_COMMAND")
    if notification_command:
        subprocess.run([notification_command, AGENT_NAME, message], check=False)
        return
    if sys.platform != "darwin":
        return
    script = (
        "on run argv\n"
        'display notification (item 1 of argv) with title "Read it later"\n'
        "end run"
    )
    subprocess.run(["/usr/bin/osascript", "-e", script, message], check=False)
