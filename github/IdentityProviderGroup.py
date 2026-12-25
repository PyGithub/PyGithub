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

from typing import Any

from github.GithubObject import Attribute, NonCompletableGithubObject, NotSet


class IdentityProviderGroup(NonCompletableGithubObject):
    """
    An identity provider group available for team synchronization.

    The reference can be found here
    https://docs.github.com/en/enterprise-cloud@latest/rest/teams/team-sync

    """

    def _initAttributes(self) -> None:
        self._group_description: Attribute[str] = NotSet
        self._group_id: Attribute[str] = NotSet
        self._group_name: Attribute[str] = NotSet
        self._status: Attribute[str] = NotSet
        self._synced_at: Attribute[str] = NotSet

    @property
    def group_description(self) -> str:
        return self._group_description.value

    @property
    def group_id(self) -> str:
        return self._group_id.value

    @property
    def group_name(self) -> str:
        return self._group_name.value

    @property
    def status(self) -> str | None:
        return self._status.value

    @property
    def synced_at(self) -> str | None:
        return self._synced_at.value

    def _useAttributes(self, attributes: dict[str, Any]) -> None:
        if "group_description" in attributes:
            self._group_description = self._makeStringAttribute(attributes["group_description"])
        if "group_id" in attributes:
            self._group_id = self._makeStringAttribute(attributes["group_id"])
        if "group_name" in attributes:
            self._group_name = self._makeStringAttribute(attributes["group_name"])
        if "status" in attributes:
            self._status = self._makeStringAttribute(attributes["status"])
        if "synced_at" in attributes:
            self._synced_at = self._makeStringAttribute(attributes["synced_at"])
