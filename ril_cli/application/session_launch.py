from __future__ import annotations

import json
import os
import shlex
import socket
import subprocess
import time
from dataclasses import dataclass, field
from typing import Callable

from runtime_settings import repository_name

WORKING_STATE_TIMEOUT_SECONDS = 180
AGENT_POLL_INTERVAL_SECONDS = 2
BRIEF_DIRECTORY = "clawde/ril/briefs"
MACHINE_NAME_VARIABLE = "RIL_MACHINE_NAME"
WRITE_FILE_SCRIPT = 'mkdir -p "$(dirname "$1")" && cat > "$1"'
REX_COMMAND = ["rex", "--autostart=false"]


class SessionLaunchFailed(RuntimeError):
    pass


def local_machine_name() -> str:
    return os.environ.get(MACHINE_NAME_VARIABLE) or socket.gethostname()


def run_command(arguments: list[str], standard_input: str | None = None) -> str:
    try:
        completed = subprocess.run(
            arguments,
            input=standard_input,
            capture_output=True,
            text=True,
            timeout=240,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise SessionLaunchFailed(f"{' '.join(arguments[:3])}: {error}") from error
    return completed.stdout


@dataclass(frozen=True)
class RexSessionLauncher:
    command_runner: object = run_command
    local_machine_name: str = field(default_factory=local_machine_name)
    sleep: Callable[[float], None] = time.sleep

    def on_host(
        self, host: str, arguments: list[str], standard_input: str | None = None
    ) -> str:
        if host == self.local_machine_name:
            return self.command_runner(arguments, standard_input)
        return self.command_runner(["ssh", host, shlex.join(arguments)], standard_input)

    def home_directory(self, host: str) -> str:
        return self.on_host(host, ["sh", "-c", 'printf %s "$HOME"']).strip()

    def running_session_labels(self, host: str) -> set[str]:
        listing = json.loads(self.on_host(host, [*REX_COMMAND, "ls", "--json"]))
        return {
            str(session["label"])
            for session in listing["sessions"]
            if session.get("label")
        }

    def write_brief(self, host: str, brief_path: str, brief_text: str) -> None:
        self.on_host(
            host, ["sh", "-c", WRITE_FILE_SCRIPT, "sh", brief_path], brief_text
        )

    def start_claude(
        self, host: str, session_name: str, home: str, brief_path: str
    ) -> str:
        created = json.loads(
            self.on_host(
                host,
                [
                    *REX_COMMAND,
                    "new",
                    session_name,
                    "--cwd",
                    f"{home}/{repository_name()}",
                    "--interactive",
                    "--json",
                    "--",
                    "claude",
                    f"Read {brief_path} and carry it out.",
                ],
            )
        )
        return created["initial_windows"][0]["block_ids"][0]

    def block_is_working(self, host: str, block_id: str) -> bool:
        status = json.loads(
            self.on_host(
                host,
                [*REX_COMMAND, "block", "call", "-b", block_id, "program_status"],
            )
        )
        return any(
            record.get("state") == "working" for record in status.get("records") or []
        )

    def confirm_working(self, host: str, block_id: str) -> None:
        for _ in range(WORKING_STATE_TIMEOUT_SECONDS // AGENT_POLL_INTERVAL_SECONDS):
            if self.block_is_working(host, block_id):
                return
            self.sleep(AGENT_POLL_INTERVAL_SECONDS)
        raise SessionLaunchFailed(f"no agent started working in block {block_id}")

    def launch(self, host: str, session_name: str, brief_text: str) -> str:
        if session_name in self.running_session_labels(host):
            return "already-running"
        home = self.home_directory(host)
        brief_path = f"{home}/{BRIEF_DIRECTORY}/{session_name}.md"
        self.write_brief(host, brief_path, brief_text)
        block_id = self.start_claude(host, session_name, home, brief_path)
        self.confirm_working(host, block_id)
        return "launched"
