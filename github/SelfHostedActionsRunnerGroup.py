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

from typing import TYPE_CHECKING, Any

import github.HostedActionsRunner
import github.Repository
import github.SelfHostedActionsRunner
from github.GithubObject import (
    Attribute,
    CompletableGithubObject,
    NotSet,
    Opt,
    is_list,
    is_optional,
    is_optional_list,
)
from github.PaginatedList import PaginatedList

if TYPE_CHECKING:
    from github.HostedActionsRunner import HostedActionsRunner
    from github.Repository import Repository
    from github.SelfHostedActionsRunner import SelfHostedActionsRunner


class SelfHostedActionsRunnerGroup(CompletableGithubObject):
    """
    This class represents an organization's GitHub Actions runner group.

    The reference can be found at
    https://docs.github.com/en/rest/actions/self-hosted-runner-groups

    The OpenAPI schema can be found at

    - /components/schemas/runner-groups-org

    """

    def _initAttributes(self) -> None:
        super()._initAttributes()
        self._allows_public_repositories: Attribute[bool] = NotSet
        self._default: Attribute[bool] = NotSet
        self._hosted_runners_url: Attribute[str | None] = NotSet
        self._id: Attribute[int] = NotSet
        self._inherited: Attribute[bool] = NotSet
        self._inherited_allows_public_repositories: Attribute[bool | None] = NotSet
        self._name: Attribute[str] = NotSet
        self._network_configuration_id: Attribute[str | None] = NotSet
        self._restricted_to_workflows: Attribute[bool | None] = NotSet
        self._runners_url: Attribute[str] = NotSet
        self._selected_repositories_url: Attribute[str | None] = NotSet
        self._selected_workflows: Attribute[list[str] | None] = NotSet
        self._visibility: Attribute[str] = NotSet
        self._workflow_restrictions_read_only: Attribute[bool | None] = NotSet

    def __repr__(self) -> str:
        return self.get__repr__({"id": self._id.value, "name": self._name.value})

    @property
    def allows_public_repositories(self) -> bool:
        self._completeIfNotSet(self._allows_public_repositories)
        return self._allows_public_repositories.value

    @property
    def default(self) -> bool:
        self._completeIfNotSet(self._default)
        return self._default.value

    @property
    def hosted_runners_url(self) -> str | None:
        self._completeIfNotSet(self._hosted_runners_url)
        return self._hosted_runners_url.value

    @property
    def id(self) -> int:
        self._completeIfNotSet(self._id)
        return self._id.value

    @property
    def inherited(self) -> bool:
        self._completeIfNotSet(self._inherited)
        return self._inherited.value

    @property
    def inherited_allows_public_repositories(self) -> bool | None:
        self._completeIfNotSet(self._inherited_allows_public_repositories)
        return self._inherited_allows_public_repositories.value

    @property
    def name(self) -> str:
        self._completeIfNotSet(self._name)
        return self._name.value

    @property
    def network_configuration_id(self) -> str | None:
        self._completeIfNotSet(self._network_configuration_id)
        return self._network_configuration_id.value

    @property
    def restricted_to_workflows(self) -> bool | None:
        self._completeIfNotSet(self._restricted_to_workflows)
        return self._restricted_to_workflows.value

    @property
    def runners_url(self) -> str:
        self._completeIfNotSet(self._runners_url)
        return self._runners_url.value

    @property
    def selected_repositories_url(self) -> str | None:
        self._completeIfNotSet(self._selected_repositories_url)
        return self._selected_repositories_url.value

    @property
    def selected_workflows(self) -> list[str] | None:
        self._completeIfNotSet(self._selected_workflows)
        return self._selected_workflows.value

    @property
    def visibility(self) -> str:
        self._completeIfNotSet(self._visibility)
        return self._visibility.value

    @property
    def workflow_restrictions_read_only(self) -> bool | None:
        self._completeIfNotSet(self._workflow_restrictions_read_only)
        return self._workflow_restrictions_read_only.value

    def edit(
        self,
        name: str,
        visibility: Opt[str] = NotSet,
        allows_public_repositories: Opt[bool] = NotSet,
        restricted_to_workflows: Opt[bool] = NotSet,
        selected_workflows: Opt[list[str]] = NotSet,
        network_configuration_id: Opt[str | None] = NotSet,
    ) -> None:
        """
        Update the group. Pass None to detach a network configuration.

        :calls: `PATCH /orgs/{org}/actions/runner-groups/{runner_group_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#update-a-self-hosted-runner-group-for-an-organization>`_
        """
        assert isinstance(name, str), name
        assert is_optional(visibility, str), visibility
        assert is_optional(allows_public_repositories, bool), allows_public_repositories
        assert is_optional(restricted_to_workflows, bool), restricted_to_workflows
        assert is_optional_list(selected_workflows, str), selected_workflows
        assert network_configuration_id is None or is_optional(network_configuration_id, str), network_configuration_id

        params = NotSet.remove_unset_items(
            {
                "name": name,
                "visibility": visibility,
                "allows_public_repositories": allows_public_repositories,
                "restricted_to_workflows": restricted_to_workflows,
                "selected_workflows": selected_workflows,
                "network_configuration_id": network_configuration_id,
            }
        )
        headers, data = self._requester.requestJsonAndCheck("PATCH", self.url, input=params)
        # A visibility change can remove selected_repositories_url. Reset
        # fields omitted from the new representation only after a successful PATCH.
        data["url"] = self.url
        self._initAttributes()
        self._storeAndUseAttributes(headers, data)
        self._set_complete()

    def delete(self) -> None:
        """
        :calls: `DELETE /orgs/{org}/actions/runner-groups/{runner_group_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#delete-a-self-hosted-runner-group-from-an-organization>`_
        """
        self._requester.requestJsonAndCheck("DELETE", self.url)

    def get_hosted_runners(self) -> PaginatedList[HostedActionsRunner]:
        """
        :calls: `GET /orgs/{org}/actions/runner-groups/{runner_group_id}/hosted-runners <https://docs.github.com/rest/actions/self-hosted-runner-groups#list-github-hosted-runners-in-a-group-for-an-organization>`_
        """
        return PaginatedList(
            github.HostedActionsRunner.HostedActionsRunner,
            self._requester,
            f"{self.url}/hosted-runners",
            None,
            list_item="runners",
        )

    def get_repositories(self) -> PaginatedList[Repository]:
        """
        :calls: `GET /orgs/{org}/actions/runner-groups/{runner_group_id}/repositories <https://docs.github.com/rest/actions/self-hosted-runner-groups#list-repository-access-to-a-self-hosted-runner-group-in-an-organization>`_
        """
        return PaginatedList(
            github.Repository.Repository,
            self._requester,
            f"{self.url}/repositories",
            None,
            list_item="repositories",
        )

    def set_repositories(self, repository_ids: list[int]) -> None:
        """
        Replace the group's selected repositories. An empty list clears the selection.

        :calls: `PUT /orgs/{org}/actions/runner-groups/{runner_group_id}/repositories <https://docs.github.com/rest/actions/self-hosted-runner-groups#set-repository-access-for-a-self-hosted-runner-group-in-an-organization>`_
        """
        assert is_list(repository_ids, int), repository_ids
        self._requester.requestJsonAndCheck(
            "PUT", f"{self.url}/repositories", input={"selected_repository_ids": repository_ids}
        )

    def add_repository(self, repository_id: int) -> None:
        """
        :calls: `PUT /orgs/{org}/actions/runner-groups/{runner_group_id}/repositories/{repository_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#add-repository-access-to-a-self-hosted-runner-group-in-an-organization>`_
        """
        assert isinstance(repository_id, int), repository_id
        self._requester.requestJsonAndCheck("PUT", f"{self.url}/repositories/{repository_id}")

    def remove_repository(self, repository_id: int) -> None:
        """
        :calls: `DELETE /orgs/{org}/actions/runner-groups/{runner_group_id}/repositories/{repository_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#remove-repository-access-to-a-self-hosted-runner-group-in-an-organization>`_
        """
        assert isinstance(repository_id, int), repository_id
        self._requester.requestJsonAndCheck("DELETE", f"{self.url}/repositories/{repository_id}")

    def get_runners(self) -> PaginatedList[SelfHostedActionsRunner]:
        """
        :calls: `GET /orgs/{org}/actions/runner-groups/{runner_group_id}/runners <https://docs.github.com/rest/actions/self-hosted-runner-groups#list-self-hosted-runners-in-a-group-for-an-organization>`_
        """
        return PaginatedList(
            github.SelfHostedActionsRunner.SelfHostedActionsRunner,
            self._requester,
            f"{self.url}/runners",
            None,
            list_item="runners",
        )

    def set_runners(self, runner_ids: list[int]) -> None:
        """
        Replace the group's self-hosted runners. An empty list clears the selection.

        :calls: `PUT /orgs/{org}/actions/runner-groups/{runner_group_id}/runners <https://docs.github.com/rest/actions/self-hosted-runner-groups#set-self-hosted-runners-in-a-group-for-an-organization>`_
        """
        assert is_list(runner_ids, int), runner_ids
        self._requester.requestJsonAndCheck("PUT", f"{self.url}/runners", input={"runners": runner_ids})

    def add_runner(self, runner_id: int) -> None:
        """
        :calls: `PUT /orgs/{org}/actions/runner-groups/{runner_group_id}/runners/{runner_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#add-a-self-hosted-runner-to-a-group-for-an-organization>`_
        """
        assert isinstance(runner_id, int), runner_id
        self._requester.requestJsonAndCheck("PUT", f"{self.url}/runners/{runner_id}")

    def remove_runner(self, runner_id: int) -> None:
        """
        :calls: `DELETE /orgs/{org}/actions/runner-groups/{runner_group_id}/runners/{runner_id} <https://docs.github.com/rest/actions/self-hosted-runner-groups#remove-a-self-hosted-runner-from-a-group-for-an-organization>`_
        """
        assert isinstance(runner_id, int), runner_id
        self._requester.requestJsonAndCheck("DELETE", f"{self.url}/runners/{runner_id}")

    def _useAttributes(self, attributes: dict[str, Any]) -> None:
        super()._useAttributes(attributes)
        if "allows_public_repositories" in attributes:
            self._allows_public_repositories = self._makeBoolAttribute(attributes["allows_public_repositories"])
        if "default" in attributes:
            self._default = self._makeBoolAttribute(attributes["default"])
        if "hosted_runners_url" in attributes:
            self._hosted_runners_url = self._makeStringAttribute(attributes["hosted_runners_url"])
        if "id" in attributes:
            self._id = self._makeIntAttribute(attributes["id"])
        if "inherited" in attributes:
            self._inherited = self._makeBoolAttribute(attributes["inherited"])
        if "inherited_allows_public_repositories" in attributes:
            self._inherited_allows_public_repositories = self._makeBoolAttribute(
                attributes["inherited_allows_public_repositories"]
            )
        if "name" in attributes:
            self._name = self._makeStringAttribute(attributes["name"])
        if "network_configuration_id" in attributes:
            self._network_configuration_id = self._makeStringAttribute(attributes["network_configuration_id"])
        if "restricted_to_workflows" in attributes:
            self._restricted_to_workflows = self._makeBoolAttribute(attributes["restricted_to_workflows"])
        if "runners_url" in attributes:
            self._runners_url = self._makeStringAttribute(attributes["runners_url"])
        if "selected_repositories_url" in attributes:
            self._selected_repositories_url = self._makeStringAttribute(attributes["selected_repositories_url"])
        if "selected_workflows" in attributes:
            self._selected_workflows = self._makeListOfStringsAttribute(attributes["selected_workflows"])
        if "visibility" in attributes:
            self._visibility = self._makeStringAttribute(attributes["visibility"])
        if "workflow_restrictions_read_only" in attributes:
            self._workflow_restrictions_read_only = self._makeBoolAttribute(
                attributes["workflow_restrictions_read_only"]
            )
