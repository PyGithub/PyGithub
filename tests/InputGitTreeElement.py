from __future__ import annotations

import unittest
from unittest import mock

from github.InputGitTreeElement import InputGitTreeElement as TreeElement
from github.Repository import Repository


class InputGitTreeElement(unittest.TestCase):
    def test_none_sha_is_omitted_from_tree_payload(self):
        requester = mock.Mock()
        requester.base_url = "https://api.github.com"
        requester.requestJsonAndCheck.return_value = ({}, {"sha": "new-sha", "tree": []})
        repo = Repository(requester, {}, {"url": "/repos/o/r"}, completed=True)
        element = TreeElement("file.txt", "100644", "blob", content="hello", sha=None)

        repo.create_git_tree([element])

        _, kwargs = requester.requestJsonAndCheck.call_args
        self.assertNotIn("sha", kwargs["input"]["tree"][0])
