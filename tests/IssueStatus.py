import json
from unittest.mock import patch

import pytest

from github import Github
from github.Requester import Requester

REPO_URL = "https://api.github.com/repos/example/project"
ISSUE_URL = f"{REPO_URL}/issues/1"
MISSING = object()


@pytest.mark.parametrize("lazy", [False, True])
@pytest.mark.parametrize(
    "value, expected",
    [
        ({"id": 8, "name": "In review", "category": "started"}, (8, "In review", "started")),
        ({"id": 9, "name": "Future", "category": "future"}, (9, "Future", "future")),
        (None, None),
        (MISSING, None),
    ],
)
def test_issue_status(lazy, value, expected):
    issue_data = {"url": ISSUE_URL, "number": 1, "state": "open", "state_reason": None}
    if value is not MISSING:
        issue_data["status"] = value

    calls = []

    def response(_requester, method, url, **kwargs):
        calls.append((method, url))
        return {}, issue_data.copy() if url.endswith("/issues/1") else {"url": REPO_URL}

    with patch.object(Requester, "requestJsonAndCheck", response):
        g = Github(lazy=lazy)
        try:
            issue = g.get_repo("example/project").get_issue(1)
            status = issue.status
            if expected is None:
                assert status is None
            else:
                assert (status.id, status.name, status.category) == expected
            assert issue.state == "open"
            assert issue.state_reason is None
            issue.status
            assert sum(url.endswith("/issues/1") for _, url in calls) == 1
        finally:
            g.close()


def test_pr_shaped_issue_has_no_status():
    payload = {
        "url": ISSUE_URL,
        "number": 1,
        "state": "open",
        "pull_request": {"url": f"{REPO_URL}/pulls/1"},
    }

    with patch.object(Requester, "requestJsonAndCheck", return_value=({}, payload)):
        g = Github(lazy=True)
        try:
            issue = g.get_repo("example/project").get_issue(1)
            assert issue.status is None
            assert issue.pull_request.url == f"{REPO_URL}/pulls/1"
        finally:
            g.close()


def test_explicit_null_refresh_clears_status():
    payload = {"url": ISSUE_URL, "number": 1, "state": "open"}
    with patch.object(
        Requester,
        "requestJsonAndCheck",
        return_value=({}, {**payload, "status": {"id": 8, "name": "In review", "category": "started"}}),
    ):
        g = Github(lazy=True)
        try:
            issue = g.get_repo("example/project").get_issue(1)
            assert issue.status.name == "In review"
            with patch.object(
                Requester, "requestJson", return_value=(200, {}, json.dumps({**payload, "status": None}))
            ):
                assert issue.update()
            assert issue.status is None
        finally:
            g.close()
