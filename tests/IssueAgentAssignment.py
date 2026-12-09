import unittest
from typing import Any
from unittest import mock

from github.Issue import Issue
from github.Repository import Repository


class IssueAgentAssignment(unittest.TestCase):
    def setUp(self) -> None:
        self.requester = mock.MagicMock()
        self.requester.base_url = "https://api.github.com"
        self.agent_assignment: dict[str, Any] = {
            "target_repo": "owner/repo",
            "base_branch": "main",
            "custom_instructions": "Add unit tests",
            "custom_agent": "",
            "model": "",
        }

    def _make_repo(self) -> Repository:
        return Repository(self.requester, {}, {"url": "/repos/owner/repo"}, completed=True)

    def _make_issue(self) -> Issue:
        return Issue(self.requester, {}, {"url": "/repos/owner/repo/issues/1", "number": 1}, completed=True)

    def testCreateIssueWithAgentAssignment(self) -> None:
        repo = self._make_repo()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1, "title": "t"})
        repo.create_issue(
            title="Fix bug",
            assignees=["copilot-swe-agent[bot]"],
            agent_assignment=self.agent_assignment,
        )
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "POST",
            "/repos/owner/repo/issues",
            input={
                "title": "Fix bug",
                "assignees": ["copilot-swe-agent[bot]"],
                "agent_assignment": self.agent_assignment,
            },
        )

    def testCreateIssueWithoutAgentAssignment(self) -> None:
        repo = self._make_repo()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1, "title": "t"})
        repo.create_issue(title="Fix bug")
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "POST",
            "/repos/owner/repo/issues",
            input={"title": "Fix bug"},
        )

    def testCreateIssueInvalidAgentAssignment(self) -> None:
        repo = self._make_repo()
        with self.assertRaises(AssertionError):
            repo.create_issue(title="Fix bug", agent_assignment="invalid")  # type: ignore[arg-type]

    def testEditIssueWithAgentAssignment(self) -> None:
        issue = self._make_issue()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1})
        issue.edit(assignees=["copilot-swe-agent[bot]"], agent_assignment=self.agent_assignment)
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "PATCH",
            "/repos/owner/repo/issues/1",
            input={
                "assignees": ["copilot-swe-agent[bot]"],
                "agent_assignment": self.agent_assignment,
            },
        )

    def testEditIssueWithoutAgentAssignment(self) -> None:
        issue = self._make_issue()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1})
        issue.edit(title="Updated")
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "PATCH",
            "/repos/owner/repo/issues/1",
            input={"title": "Updated"},
        )

    def testEditIssueInvalidAgentAssignment(self) -> None:
        issue = self._make_issue()
        with self.assertRaises(AssertionError):
            issue.edit(agent_assignment="invalid")  # type: ignore[arg-type]

    def testAddToAssigneesWithAgentAssignment(self) -> None:
        issue = self._make_issue()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1})
        issue.add_to_assignees("copilot-swe-agent[bot]", agent_assignment=self.agent_assignment)
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "POST",
            "/repos/owner/repo/issues/1/assignees",
            input={
                "assignees": ["copilot-swe-agent[bot]"],
                "agent_assignment": self.agent_assignment,
            },
        )

    def testAddToAssigneesWithoutAgentAssignment(self) -> None:
        issue = self._make_issue()
        self.requester.requestJsonAndCheck.return_value = ({}, {"number": 1})
        issue.add_to_assignees("octocat")
        self.requester.requestJsonAndCheck.assert_called_once_with(
            "POST",
            "/repos/owner/repo/issues/1/assignees",
            input={"assignees": ["octocat"]},
        )

    def testAddToAssigneesInvalidAgentAssignment(self) -> None:
        issue = self._make_issue()
        with self.assertRaises(AssertionError):
            issue.add_to_assignees("octocat", agent_assignment="invalid")  # type: ignore[arg-type]
