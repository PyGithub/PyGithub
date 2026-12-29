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

from datetime import datetime
from typing import TYPE_CHECKING, Any

import github.PullRequest
import github.PullRequestPart
from github.GithubObject import Attribute, CompletableGithubObject, NotSet

if TYPE_CHECKING:
    from github.PullRequest import PullRequest
    from github.PullRequestPart import PullRequestPart


class PullRequestStack(CompletableGithubObject):
    """
    This class represents stacks of pull requests.

    The reference can be found here
    https://docs.github.com/en/rest/pulls/stacks

    The OpenAPI schema can be found at

    - /components/schemas/pull-request-stack-minimal

    """

    def _initAttributes(self) -> None:
        super()._initAttributes()
        self._base: Attribute[PullRequestPart] = NotSet
        self._created_at: Attribute[datetime] = NotSet
        self._id: Attribute[int] = NotSet
        self._node_id: Attribute[str] = NotSet
        self._number: Attribute[int] = NotSet
        self._open: Attribute[bool] = NotSet
        self._pull_requests: Attribute[list[PullRequest]] = NotSet

    def __repr__(self) -> str:
        return self.get__repr__({"number": self._number.value, "open": self._open.value})

    @property
    def base(self) -> PullRequestPart:
        self._completeIfNotSet(self._base)
        return self._base.value

    @property
    def created_at(self) -> datetime:
        self._completeIfNotSet(self._created_at)
        return self._created_at.value

    @property
    def id(self) -> int:
        self._completeIfNotSet(self._id)
        return self._id.value

    @property
    def node_id(self) -> str:
        self._completeIfNotSet(self._node_id)
        return self._node_id.value

    @property
    def number(self) -> int:
        self._completeIfNotSet(self._number)
        return self._number.value

    @property
    def open(self) -> bool:
        self._completeIfNotSet(self._open)
        return self._open.value

    @property
    def pull_requests(self) -> list[PullRequest]:
        """
        The pull requests of the stack, ordered from the bottom to the top.
        """
        self._completeIfNotSet(self._pull_requests)
        return self._pull_requests.value

    @property
    def url(self) -> str:
        self._completeIfNotSet(self._url)
        return self._url.value

    def _useAttributes(self, attributes: dict[str, Any]) -> None:
        super()._useAttributes(attributes)
        if "base" in attributes:  # pragma no branch
            self._base = self._makeClassAttribute(github.PullRequestPart.PullRequestPart, attributes["base"])
        if "created_at" in attributes:  # pragma no branch
            self._created_at = self._makeDatetimeAttribute(attributes["created_at"])
        if "id" in attributes:  # pragma no branch
            self._id = self._makeIntAttribute(attributes["id"])
        if "node_id" in attributes:  # pragma no branch
            self._node_id = self._makeStringAttribute(attributes["node_id"])
        if "number" in attributes:  # pragma no branch
            self._number = self._makeIntAttribute(attributes["number"])
        if "open" in attributes:  # pragma no branch
            self._open = self._makeBoolAttribute(attributes["open"])
        if "pull_requests" in attributes:  # pragma no branch
            # listing stacks returns pull requests without url, which is needed to complete them
            pulls_url = f"{self._parentUrl(self._parentUrl(attributes['url']))}/pulls"
            self._pull_requests = self._makeListOfClassesAttribute(
                github.PullRequest.PullRequest,
                [{"url": f"{pulls_url}/{pull['number']}", **pull} for pull in attributes["pull_requests"]],
            )
        if "url" in attributes:  # pragma no branch
            self._url = self._makeStringAttribute(attributes["url"])
