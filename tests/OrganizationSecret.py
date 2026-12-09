############################ Copyrights and license ############################
#                                                                              #
# Copyright 2026 Pedro Flores <98963275+PedroFlores199@users.noreply.github.com>#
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

import unittest
from unittest.mock import MagicMock

import github.OrganizationSecret
import github.Repository


class OrganizationSecret(unittest.TestCase):
    def _make_secret(
        self, visibility: str = "selected"
    ) -> tuple[github.OrganizationSecret.OrganizationSecret, MagicMock]:
        requester = MagicMock()
        secret = github.OrganizationSecret.OrganizationSecret(
            requester,
            {},
            {
                "name": "MY_SECRET",
                "url": "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET",
                "visibility": visibility,
                "selected_repositories_url": "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories",
            },
            completed=True,
        )
        return secret, requester

    def _make_repo(self, repo_id: int) -> MagicMock:
        repo = MagicMock(spec=github.Repository.Repository)
        repo.id = repo_id
        return repo

    def testSetReposSelectedVisibility(self) -> None:
        secret, requester = self._make_secret(visibility="selected")
        repo1 = self._make_repo(101)
        repo2 = self._make_repo(202)

        result = secret.set_repos([repo1, repo2])

        self.assertTrue(result)
        requester.requestJsonAndCheck.assert_called_once_with(
            "PUT",
            "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories",
            input={"selected_repository_ids": [101, 202]},
        )

    def testSetReposEmptyList(self) -> None:
        secret, requester = self._make_secret(visibility="selected")

        result = secret.set_repos([])

        self.assertTrue(result)
        requester.requestJsonAndCheck.assert_called_once_with(
            "PUT",
            "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories",
            input={"selected_repository_ids": []},
        )

    def testSetReposNonSelectedVisibility(self) -> None:
        secret, requester = self._make_secret(visibility="all")
        repo1 = self._make_repo(101)

        result = secret.set_repos([repo1])

        self.assertFalse(result)
        requester.requestJsonAndCheck.assert_not_called()

    def testSetReposInvalidArgument(self) -> None:
        secret, _ = self._make_secret(visibility="selected")
        with self.assertRaises(AssertionError):
            secret.set_repos(["not-a-repo"])  # type: ignore[list-item]

    def testAddAndRemoveRepoCompleteLazily(self) -> None:
        requester = MagicMock()
        requester.requestJsonAndCheck.side_effect = [
            (
                {},
                {
                    "name": "MY_SECRET",
                    "visibility": "selected",
                    "selected_repositories_url": "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories",
                },
            ),
            ({}, {}),
            ({}, {}),
        ]
        secret = github.OrganizationSecret.OrganizationSecret(
            requester,
            {},
            {"url": "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET"},
            completed=False,
        )
        repo = self._make_repo(303)

        self.assertTrue(secret.add_repo(repo))
        self.assertTrue(secret.remove_repo(repo))
        self.assertEqual(requester.requestJsonAndCheck.call_count, 3)
        self.assertEqual(
            requester.requestJsonAndCheck.call_args_list[1].args,
            (
                "PUT",
                "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories/303",
            ),
        )
        self.assertEqual(
            requester.requestJsonAndCheck.call_args_list[2].args,
            (
                "DELETE",
                "https://api.github.com/orgs/my-org/actions/secrets/MY_SECRET/repositories/303",
            ),
        )
