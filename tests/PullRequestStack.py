############################ Copyrights and license ############################
#                                                                              #
#                                                                              #
# This file is part of PyGithub.                                               #
# http://pygithub.readthedocs.io/                                              #
#                                                                              #
# PyGithub is free software: you can redistribute it and/or modify it under    #
# the terms of the GNU Lesser General Public License as published by the Free  #
# Software Foundation, either version 3 of the License, or (at your option)    #
# any later version.                                                           #
#                                                                              #
# PyGithub is distributed in the hope that it will be useful, but WITHOUT ANY  #
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS    #
# FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public License for more #
# details.                                                                     #
#                                                                              #
# You should have received a copy of the GNU Lesser General Public License     #
# along with PyGithub. If not, see <http://www.gnu.org/licenses/>.             #
#                                                                              #
################################################################################

from __future__ import annotations

from datetime import datetime, timezone

from . import Framework


class PullRequestStack(Framework.TestCase):
    def setUp(self):
        super().setUp()
        self.repo = self.g.withLazy(True).get_repo("github/gh-stack")
        self.stack = self.repo.get_pull_request_stack(530)

    def testAttributes(self):
        self.assertEqual(self.stack.base.ref, "main")
        self.assertEqual(self.stack.created_at, datetime(2026, 9, 28, 17, 20, 15, tzinfo=timezone.utc))
        self.assertEqual(self.stack.id, 1522757)
        self.assertEqual(self.stack.node_id, "PRS_kwDORKR9iM4AFzxF")
        self.assertEqual(self.stack.number, 530)
        self.assertEqual(self.stack.open, False)
        self.assertListKeyEqual(self.stack.pull_requests, lambda p: p.number, [526, 527, 528, 529, 521])
        self.assertEqual(self.stack.pull_requests[0].title, "Add worktree-scoped Git execution")
        self.assertEqual(self.stack.url, "https://api.github.com/repos/github/gh-stack/stacks/530")
        self.assertEqual(repr(self.stack), "PullRequestStack(open=False, number=530)")

    def testGetPullRequestStacks(self):
        stacks = self.repo.get_pull_request_stacks(pull_request=528)
        self.assertListKeyEqual(stacks, lambda s: s.number, [530])

        pull = stacks[0].pull_requests[2]
        self.assertEqual(pull.number, 528)
        self.assertEqual(pull.state, "closed")
        self.assertEqual(pull.head.ref, "skarim/worktrees-shared-tracking")
        # not part of the list response, completes the pull request
        self.assertEqual(pull.title, "Share stack tracking across Git worktrees")
