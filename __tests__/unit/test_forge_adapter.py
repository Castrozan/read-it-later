from pathlib import Path
from types import SimpleNamespace

import pytest

import forge_adapter
from forge_adapter import ForgeAdapter, ForgeUnavailable


@pytest.fixture
def forge_provider(monkeypatch):
    listing = SimpleNamespace()
    modules = {
        "forge.repository": SimpleNamespace(resolve_repository=lambda path: path),
        "forge.native": listing,
    }
    monkeypatch.setattr(forge_adapter, "import_module", modules.__getitem__)
    return listing


def test_only_group_branches_count_as_the_watchers_pull_requests(forge_provider):
    def list_open_groups(repository, branch_prefix):
        assert repository == Path("/repo")
        assert branch_prefix == "ril-group-"
        return [
            {"number": 1, "headRefName": "ril-group-a", "comments": []},
            {"number": 2, "headRefName": "feature-b", "comments": []},
        ]

    forge_provider.open_change_requests = list_open_groups

    pull_requests = ForgeAdapter(Path("/repo")).open_pull_requests("ril-group-")

    assert [pull_request["number"] for pull_request in pull_requests] == [1]


def test_a_failed_lookup_raises_rather_than_reporting_no_pull_requests(forge_provider):
    def unavailable(repository, branch_prefix):
        raise OSError("gh: not authenticated")

    forge_provider.open_change_requests = unavailable

    with pytest.raises(ForgeUnavailable, match="gh: not authenticated"):
        ForgeAdapter(Path("/repo")).open_pull_requests("ril-group-")
