############################ Copyrights and license ############################
#                                                                              #
# Copyright 2026 StrikeRougeAgent <StrikeRougeAgent@users.noreply.github.com>  #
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

from . import Framework


class Issue2699(Framework.TestCase):
    def testOrganizationEndpointsFromRepository(self):
        with self.replayData("Repository.setUp.txt"):
            repo = self.g.get_repo("PyGithub/PyGithub")

        org = repo.organization
        # GitHub reports the organization's url as /users/{login} when it is
        # embedded in a repository payload.
        self.assertEqual(org.url, "https://api.github.com/users/PyGithub")

        with self.captureRequests() as requests:
            self.assertListKeyEqual(org.get_members(), lambda u: u.login, ["cjuniet", "jacquev6", "Lyloa"])
            self.assertListKeyEqual(org.get_public_members(), lambda u: u.login, ["jacquev6"])

        self.assertListKeyEqual(
            requests,
            lambda request: request.url,
            ["/orgs/PyGithub/members", "/orgs/PyGithub/public_members"],
        )

    def testOrganizationCompletionFromRepository(self):
        with self.replayData("Repository.setUp.txt"):
            repo = self.g.get_repo("PyGithub/PyGithub")

        org = repo.organization
        self.assertEqual(org.url, "https://api.github.com/users/PyGithub")
        self.assertFalse(org.completed)

        with self.replayData("Issue2699.testOrganizationCompletionFromRepository.txt"):
            with self.captureRequests() as requests:
                # org-only attribute, absent from the embedded organization payload
                self.assertTrue(org.two_factor_requirement_enabled)
                self.assertTrue(org.update())

        self.assertListKeyEqual(requests, lambda request: request.url, ["/orgs/PyGithub", "/orgs/PyGithub"])
        self.assertTrue(org.completed)
        self.assertEqual(org.url, "https://api.github.com/orgs/PyGithub")
