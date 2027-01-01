############################ Copyrights and license ############################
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
from typing import Any

from github.GithubObject import Attribute, NonCompletableGithubObject, NotSet


class HostedActionsRunner(NonCompletableGithubObject):
    """
    This class represents a GitHub-hosted runner in a runner group.

    The reference can be found at
    https://docs.github.com/en/rest/actions/self-hosted-runner-groups

    The OpenAPI schema can be found at

    - /components/schemas/actions-hosted-runner

    """

    def _initAttributes(self) -> None:
        self._id: Attribute[int] = NotSet
        self._image_details: Attribute[dict[str, Any] | None] = NotSet
        self._image_gen: Attribute[bool | None] = NotSet
        self._last_active_on: Attribute[datetime | None] = NotSet
        self._machine_size_details: Attribute[dict[str, Any]] = NotSet
        self._maximum_runners: Attribute[int | None] = NotSet
        self._name: Attribute[str] = NotSet
        self._platform: Attribute[str] = NotSet
        self._public_ip_enabled: Attribute[bool] = NotSet
        self._public_ips: Attribute[list[dict[str, Any]] | None] = NotSet
        self._runner_group_id: Attribute[int | None] = NotSet
        self._status: Attribute[str] = NotSet

    def __repr__(self) -> str:
        return self.get__repr__({"id": self._id.value, "name": self._name.value})

    @property
    def id(self) -> int:
        return self._id.value

    @property
    def image_details(self) -> dict[str, Any] | None:
        return self._image_details.value

    @property
    def image_gen(self) -> bool | None:
        return self._image_gen.value

    @property
    def last_active_on(self) -> datetime | None:
        return self._last_active_on.value

    @property
    def machine_size_details(self) -> dict[str, Any]:
        return self._machine_size_details.value

    @property
    def maximum_runners(self) -> int | None:
        return self._maximum_runners.value

    @property
    def name(self) -> str:
        return self._name.value

    @property
    def platform(self) -> str:
        return self._platform.value

    @property
    def public_ip_enabled(self) -> bool:
        return self._public_ip_enabled.value

    @property
    def public_ips(self) -> list[dict[str, Any]] | None:
        return self._public_ips.value

    @property
    def runner_group_id(self) -> int | None:
        return self._runner_group_id.value

    @property
    def status(self) -> str:
        return self._status.value

    def _useAttributes(self, attributes: dict[str, Any]) -> None:
        if "id" in attributes:
            self._id = self._makeIntAttribute(attributes["id"])
        if "image_details" in attributes:
            self._image_details = self._makeDictAttribute(attributes["image_details"])
        elif "image" in attributes:
            # Earlier API versions return the image under this key.
            self._image_details = self._makeDictAttribute(attributes["image"])
        if "image_gen" in attributes:
            self._image_gen = self._makeBoolAttribute(attributes["image_gen"])
        if "last_active_on" in attributes:
            self._last_active_on = self._makeDatetimeAttribute(attributes["last_active_on"])
        if "machine_size_details" in attributes:
            self._machine_size_details = self._makeDictAttribute(attributes["machine_size_details"])
        if "maximum_runners" in attributes:
            self._maximum_runners = self._makeIntAttribute(attributes["maximum_runners"])
        if "name" in attributes:
            self._name = self._makeStringAttribute(attributes["name"])
        if "platform" in attributes:
            self._platform = self._makeStringAttribute(attributes["platform"])
        if "public_ip_enabled" in attributes:
            self._public_ip_enabled = self._makeBoolAttribute(attributes["public_ip_enabled"])
        if "public_ips" in attributes:
            self._public_ips = self._makeListOfDictsAttribute(attributes["public_ips"])
        if "runner_group_id" in attributes:
            self._runner_group_id = self._makeIntAttribute(attributes["runner_group_id"])
        if "status" in attributes:
            self._status = self._makeStringAttribute(attributes["status"])
