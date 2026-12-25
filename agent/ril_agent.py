from __future__ import annotations

import argparse
import sys

from agent_journal import (
    CLAWDE_RUNNER,
    PROMPTS_PER_DAY,
    WAKES_PER_DAY,
    append_event,
    change_settings,
    count_today,
    last_seen_capture,
    lease_started_at,
    open_question,
    prompt_is_due,
    read_events,
    read_settings,
)
from agent_runner import newest_capture, notify_desktop, start_runner

VERDICT_CHOICES = ("drop", "file", "session", "skip")


def command_wake(_arguments: argparse.Namespace) -> int:
    events = read_events()
    settings = read_settings()
    if settings["paused"] or count_today(events, "woken") >= WAKES_PER_DAY:
        return 0
    capture = newest_capture()
    if capture is None or capture["captured"] <= last_seen_capture(events):
        return 0
    append_event("woken", captured=capture["captured"], runner=settings["runner"])
    start_runner(settings["runner"])
    return 0


def command_start(_arguments: argparse.Namespace) -> int:
    start_runner(read_settings()["runner"])
    return 0


def command_due(_arguments: argparse.Namespace) -> int:
    if not prompt_is_due(read_events()):
        return 1
    append_event("prompted")
    return 0


def command_asked(arguments: argparse.Namespace) -> int:
    lease_start = lease_started_at()
    first_question_since_start = not any(
        event["event"] == "asked" and event["at"] >= lease_start
        for event in read_events()
    )
    append_event("asked", capture=arguments.capture, runner=read_settings()["runner"])
    if first_question_since_start:
        notify_desktop(f"Waiting for your verdict: {arguments.capture}")
    return 0


def command_settled(arguments: argparse.Namespace) -> int:
    question = open_question(read_events())
    if question is None or question["capture"] != arguments.capture:
        print(f"no open question about {arguments.capture!r}", file=sys.stderr)
        return 1
    append_event(
        "settled",
        capture=arguments.capture,
        verdict=arguments.verdict,
        words=arguments.words,
    )
    return 0


def command_use(arguments: argparse.Namespace) -> int:
    change_settings(runner=arguments.runner)
    print(f"next start runs on {arguments.runner}")
    return 0


def command_pause(_arguments: argparse.Namespace) -> int:
    change_settings(paused=True)
    print("paused")
    return 0


def command_resume(_arguments: argparse.Namespace) -> int:
    change_settings(paused=False)
    print("resumed")
    return 0


def command_status(_arguments: argparse.Namespace) -> int:
    events = read_events()
    settings = read_settings()
    question = open_question(events)
    settled = [event for event in events if event["event"] == "settled"]
    print(f"runner: {settings['runner']}{' (paused)' if settings['paused'] else ''}")
    print(
        f"today: {count_today(events, 'woken')} of {WAKES_PER_DAY} wakes, "
        f"{count_today(events, 'prompted')} of {PROMPTS_PER_DAY} prompts, "
        f"{count_today(events, 'settled')} verdicts"
    )
    print(f"all verdicts: {len(settled)}")
    print(f"open question: {question['capture'] if question else 'none'}")
    for event in settled[-10:]:
        print(f"{event['at'][:16]}  {event['verdict']:<7}  {event['capture']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ril-agent",
        description="Run the read-it-later agent that asks Lucas about one capture at a time.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    simple_commands = {
        "wake": (command_wake, "Start the agent when a new capture has arrived."),
        "start": (command_start, "Start the agent now."),
        "due": (command_due, "Exit 0 when the agent should be prompted."),
        "status": (command_status, "Show the runner, limits and recent verdicts."),
        "pause": (command_pause, "Stop waking and prompting the agent."),
        "resume": (command_resume, "Allow waking and prompting again."),
    }
    for command_name, (handler, help_text) in simple_commands.items():
        commands.add_parser(command_name, help=help_text).set_defaults(handler=handler)
    asked = commands.add_parser("asked", help="Record the question now open.")
    asked.add_argument("capture")
    asked.set_defaults(handler=command_asked)
    settled = commands.add_parser("settled", help="Record the verdict Lucas gave.")
    settled.add_argument("capture")
    settled.add_argument("--verdict", choices=VERDICT_CHOICES, required=True)
    settled.add_argument("--words", required=True, help="What Lucas said, verbatim.")
    settled.set_defaults(handler=command_settled)
    use = commands.add_parser("use", help="Choose what runs the agent.")
    use.add_argument("runner", help=f"{CLAWDE_RUNNER}, or the name of an a2a peer.")
    use.set_defaults(handler=command_use)
    return parser


def main() -> int:
    arguments = build_parser().parse_args()
    return arguments.handler(arguments)


if __name__ == "__main__":
    sys.exit(main())
