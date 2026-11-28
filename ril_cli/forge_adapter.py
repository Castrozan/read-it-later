from __future__ import annotations

import subprocess
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

FORGE_FAILURES = (
    ImportError,
    OSError,
    ValueError,
    KeyError,
    RuntimeError,
    subprocess.SubprocessError,
)


class ForgeUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class ForgeAdapter:
    repository_directory: Path

    def _call(self, module_name: str, operation_name: str, *arguments):
        try:
            resolver = import_module("forge.repository").resolve_repository
            operation = getattr(import_module(f"forge.{module_name}"), operation_name)
            return operation(resolver(self.repository_directory), *arguments)
        except FORGE_FAILURES as error:
            raise ForgeUnavailable(f"{operation_name}: {error}") from error

    def open_pull_requests(self, branch_prefix: str) -> list[dict]:
        listed = self._call("native", "open_change_requests", branch_prefix)
        return [
            pull_request
            for pull_request in listed
            if str(pull_request.get("headRefName", "")).startswith(branch_prefix)
        ]

    def closed_pull_requests(self, branch_prefix: str) -> list[dict]:
        return self._call("proposal_reading", "closed_change_requests", branch_prefix)

    def pull_request(self, number: int) -> dict:
        return self._call("proposal_reading", "change_request", number)

    def open_pull_request(self, branch: str, title: str, body: str) -> dict:
        return self._call(
            "proposal_writing", "open_change_request", branch, "main", title, body
        )

    def comment(self, number: int, body: str) -> None:
        self._call("proposal_writing", "comment_on_change_request", number, body)

    def replace_body(self, number: int, body: str) -> None:
        self._call("proposal_writing", "replace_change_request_body", number, body)

    def close(self, number: int) -> None:
        self._call("proposal_writing", "close_change_request", number)
