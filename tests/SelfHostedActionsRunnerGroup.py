# SPDX-License-Identifier: LGPL-3.0-or-later

"""Exercise runner group requests without an organization or live runner fleet."""

from __future__ import annotations

import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from requests import Response, Session

from github import Github, GithubException, UnknownObjectException
from github.HostedActionsRunner import HostedActionsRunner
from github.Repository import Repository
from github.SelfHostedActionsRunner import SelfHostedActionsRunner
from github.SelfHostedActionsRunnerGroup import SelfHostedActionsRunnerGroup

BASE = "https://ghe.example.test/api/v3"
GROUPS = "/orgs/sample/actions/runner-groups"
GROUP = f"{GROUPS}/12"
WORKFLOW = "sample/app/.github/workflows/build.yml@refs/heads/main"


def group_data(group_id=12, **attributes):
    # The API supplies membership links, but no URL for the group itself.
    return {
        "id": group_id,
        "name": "builders",
        "default": False,
        "visibility": "private",
        "runners_url": f"{BASE}{GROUPS}/{group_id}/runners",
        "inherited": False,
        "allows_public_repositories": False,
        **attributes,
    }


def response(data=None, status=200, next_url=None):
    result = Response()
    result.status_code = status
    result.headers["Content-Type"] = "application/json"
    if next_url:
        result.headers["Link"] = f'<{next_url}>; rel="next"'
    result._content = json.dumps(data).encode() if data is not None else b""
    return result


class RunnerGroupTests(unittest.TestCase):
    def setUp(self):
        # Mock only the HTTP transport so URL construction, request bodies,
        # pagination and API exception handling use the normal SDK code.
        transport = patch.object(Session, "send")
        self.send = transport.start()
        self.addCleanup(transport.stop)
        self.client = Github(base_url=BASE, lazy=True, seconds_between_requests=0, seconds_between_writes=0)
        self.addCleanup(self.client.close)
        self.org = self.client.get_organization("sample")

    def assertRequest(self, method, path, body=None, query=None, index=-1):
        request = self.send.call_args_list[index].args[0]
        url = urlsplit(request.url)
        self.assertEqual(request.method, method)
        self.assertEqual(url.hostname, "ghe.example.test")
        self.assertEqual(url.path, f"/api/v3{path}")
        self.assertEqual(parse_qs(url.query), query or {})
        if body is None:
            self.assertFalse(request.body)
        else:
            self.assertEqual(json.loads(request.body), body)

    def testLazyGet(self):
        self.send.return_value = response(
            group_data(
                visibility="selected",
                selected_repositories_url=f"{BASE}{GROUP}/repositories",
                hosted_runners_url=f"{BASE}{GROUP}/hosted-runners",
                inherited=True,
                inherited_allows_public_repositories=False,
                restricted_to_workflows=True,
                selected_workflows=[WORKFLOW],
                workflow_restrictions_read_only=True,
                network_configuration_id="network-id",
            )
        )
        group = self.org.get_self_hosted_runner_group(12)
        self.assertIsInstance(group, SelfHostedActionsRunnerGroup)
        self.assertFalse(group.completed)
        self.assertTrue(group.url.endswith(GROUP))
        self.send.assert_not_called()
        self.assertEqual(group.id, 12)
        self.assertTrue(group.completed)
        self.assertEqual(group.name, "builders")
        self.assertIn("builders", repr(group))
        self.assertEqual(group.visibility, "selected")
        self.assertFalse(group.default)
        self.assertEqual(group.selected_repositories_url, f"{BASE}{GROUP}/repositories")
        self.assertEqual(group.runners_url, f"{BASE}{GROUP}/runners")
        self.assertEqual(group.hosted_runners_url, f"{BASE}{GROUP}/hosted-runners")
        self.assertTrue(group.inherited)
        self.assertFalse(group.inherited_allows_public_repositories)
        self.assertFalse(group.allows_public_repositories)
        self.assertTrue(group.restricted_to_workflows)
        self.assertTrue(group.workflow_restrictions_read_only)
        self.assertEqual(group.selected_workflows, [WORKFLOW])
        self.assertEqual(group.network_configuration_id, "network-id")
        self.send.assert_called_once()
        self.assertRequest("GET", GROUP)

    def testListAcrossPagesAndCompleteSecondGroup(self):
        self.send.side_effect = [
            response(
                {"total_count": 2, "runner_groups": [group_data(10, default=True)]},
                next_url=f"{BASE}{GROUPS}?visible_to_repository=app&page=2",
            ),
            response({"total_count": 2, "runner_groups": [group_data()]}),
            response(group_data(selected_workflows=[WORKFLOW])),
        ]
        pages = self.org.get_self_hosted_runner_groups(visible_to_repository="app")
        self.send.assert_not_called()
        first, second = pages
        self.assertEqual(pages.totalCount, 2)
        self.assertTrue(first.default)
        self.assertEqual([first.id, second.id], [10, 12])
        self.assertNotEqual(first, second)
        self.assertEqual(self.send.call_count, 2)
        self.assertRequest("GET", GROUPS, query={"visible_to_repository": ["app"]}, index=0)
        self.assertRequest("GET", GROUPS, query={"visible_to_repository": ["app"], "page": ["2"]})
        self.assertEqual(second.selected_workflows, [WORKFLOW])
        self.assertRequest("GET", GROUP)
        self.assertEqual(self.send.call_count, 3)

    def testListDoesNotSetAnImplicitFilter(self):
        self.send.return_value = response({"total_count": 0, "runner_groups": []})
        groups = self.org.get_self_hosted_runner_groups()
        self.assertEqual(list(groups), [])
        self.assertRequest("GET", GROUPS)

    def testCreateWithOnlyAName(self):
        self.send.return_value = response(group_data(), status=201)
        group = self.org.create_self_hosted_runner_group("builders")
        self.assertRequest("POST", GROUPS, {"name": "builders"})
        self.assertTrue(group.completed)
        self.assertEqual(group.id, 12)
        self.assertIsNone(group.selected_repositories_url)
        self.assertIsNone(group.network_configuration_id)
        self.assertIsNone(group.selected_workflows)
        self.send.assert_called_once()

    def testCreateSelectedGroup(self):
        self.send.return_value = response(group_data(visibility="selected", selected_workflows=[WORKFLOW]), status=201)
        group = self.org.create_self_hosted_runner_group(
            "builders",
            visibility="selected",
            selected_repository_ids=[34, 56],
            runners=[98],
            allows_public_repositories=False,
            restricted_to_workflows=True,
            selected_workflows=[WORKFLOW],
            network_configuration_id="network-id",
        )
        self.assertRequest(
            "POST",
            GROUPS,
            {
                "name": "builders",
                "visibility": "selected",
                "selected_repository_ids": [34, 56],
                "runners": [98],
                "allows_public_repositories": False,
                "restricted_to_workflows": True,
                "selected_workflows": [WORKFLOW],
                "network_configuration_id": "network-id",
            },
        )
        self.assertEqual(group.selected_workflows, [WORKFLOW])
        self.send.return_value = response(status=204)
        group.delete()
        self.assertRequest("DELETE", GROUP)
        self.assertEqual(self.send.call_count, 2)

    def testEditClearsRemovedFieldsAndKeepsGroupAddress(self):
        self.send.side_effect = [
            response(
                group_data(
                    visibility="selected",
                    selected_repositories_url=f"{BASE}{GROUP}/repositories",
                    network_configuration_id="network-id",
                    selected_workflows=[WORKFLOW],
                )
            ),
            response(group_data(name="new", selected_workflows=[], restricted_to_workflows=False)),
            response(status=204),
        ]
        group = self.org.get_self_hosted_runner_group(12).complete()
        self.assertIsNotNone(group.selected_repositories_url)
        group.edit(
            name="new",
            visibility="private",
            allows_public_repositories=False,
            restricted_to_workflows=False,
            selected_workflows=[],
            network_configuration_id=None,
        )
        self.assertRequest(
            "PATCH",
            GROUP,
            {
                "name": "new",
                "visibility": "private",
                "allows_public_repositories": False,
                "restricted_to_workflows": False,
                "selected_workflows": [],
                "network_configuration_id": None,
            },
        )
        self.assertTrue(group.completed)
        self.assertEqual(group.raw_data["name"], "new")
        self.assertEqual(group.name, "new")
        self.assertEqual(group.visibility, "private")
        self.assertIsNone(group.network_configuration_id)
        self.assertIsNone(group.selected_repositories_url)
        self.assertEqual(group.selected_workflows, [])
        group.add_runner(25)
        self.assertRequest("PUT", f"{GROUP}/runners/25")
        self.assertEqual(self.send.call_count, 3)

    def testEditLazyGroupDoesNotRequireARead(self):
        self.send.return_value = response(group_data(name="renamed"))
        group = self.org.get_self_hosted_runner_group(12)
        group.edit("renamed")
        self.assertRequest("PATCH", GROUP, {"name": "renamed"})
        self.assertEqual(group.name, "renamed")
        self.send.assert_called_once()

    def testFailedEditPreservesExistingData(self):
        self.send.side_effect = [
            response(group_data()),
            response({"message": "Validation Failed"}, status=422),
        ]
        group = self.org.get_self_hosted_runner_group(12).complete()
        with self.assertRaises(GithubException) as caught:
            group.edit(name="duplicate")
        self.assertEqual(caught.exception.status, 422)
        self.assertEqual(group.name, "builders")
        self.assertTrue(group.completed)
        self.assertEqual(self.send.call_count, 2)

    def testGetRepositories(self):
        self.send.side_effect = [
            response(
                {"total_count": 2, "repositories": [{"id": 34, "full_name": "sample/api"}]},
                next_url=f"{BASE}{GROUP}/repositories?page=2",
            ),
            response({"total_count": 2, "repositories": [{"id": 56, "full_name": "sample/ui"}]}),
        ]
        group = self.org.get_self_hosted_runner_group(12)
        repos = group.get_repositories()
        self.send.assert_not_called()
        self.assertEqual([repo.full_name for repo in repos], ["sample/api", "sample/ui"])
        self.assertEqual(repos.totalCount, 2)
        self.assertIsInstance(repos[1], Repository)
        self.assertRequest("GET", f"{GROUP}/repositories", index=0)
        self.assertRequest("GET", f"{GROUP}/repositories", query={"page": ["2"]})
        self.assertEqual(self.send.call_count, 2)

    def testManageSelectedRepositories(self):
        self.send.return_value = response(status=204)
        group = self.org.get_self_hosted_runner_group(12)
        group.set_repositories([34, 56])
        self.assertRequest("PUT", f"{GROUP}/repositories", {"selected_repository_ids": [34, 56]})
        group.add_repository(78)
        self.assertRequest("PUT", f"{GROUP}/repositories/78")
        group.remove_repository(34)
        self.assertRequest("DELETE", f"{GROUP}/repositories/34")
        group.set_repositories([])
        self.assertRequest("PUT", f"{GROUP}/repositories", {"selected_repository_ids": []})
        self.assertEqual(self.send.call_count, 4)

    def testGetSelfHostedRunners(self):
        self.send.return_value = response(
            {
                "total_count": 1,
                "runners": [
                    {
                        "id": 25,
                        "name": "builder-1",
                        "runner_group_id": 12,
                        "os": "linux",
                        "busy": False,
                        "status": "online",
                    }
                ],
            }
        )
        group = self.org.get_self_hosted_runner_group(12)
        runners = group.get_runners()
        runner = runners[0]
        self.assertIsInstance(runner, SelfHostedActionsRunner)
        self.assertEqual(runner.id, 25)
        self.assertEqual(runner.runner_group_id, 12)
        self.assertFalse(runner.busy)
        self.assertEqual(runners.totalCount, 1)
        self.assertRequest("GET", f"{GROUP}/runners")

    def testManageSelfHostedRunners(self):
        self.send.return_value = response(status=204)
        group = self.org.get_self_hosted_runner_group(12)
        group.set_runners([25, 26])
        self.assertRequest("PUT", f"{GROUP}/runners", {"runners": [25, 26]})
        group.add_runner(27)
        self.assertRequest("PUT", f"{GROUP}/runners/27")
        group.remove_runner(26)
        self.assertRequest("DELETE", f"{GROUP}/runners/26")
        group.set_runners([])
        self.assertRequest("PUT", f"{GROUP}/runners", {"runners": []})
        self.assertEqual(self.send.call_count, 4)

    def testHostedRunnersHaveTheirOwnRepresentation(self):
        machine = {"id": "4-core", "cpu_cores": 4, "memory_gb": 16, "storage_gb": 150}
        image = {"id": "ubuntu-24.04", "size_gb": 86}
        ips = [{"enabled": True, "prefix": "192.0.2.0", "length": 30}]
        self.send.return_value = response(
            {
                "total_count": 2,
                "runners": [
                    {
                        "id": 75,
                        "name": "linux-large",
                        "runner_group_id": 12,
                        "image_details": image,
                        "machine_size_details": machine,
                        "status": "Ready",
                        "platform": "linux-x64",
                        "maximum_runners": 10,
                        "public_ip_enabled": True,
                        "public_ips": ips,
                        "last_active_on": "2025-05-12T02:59:00Z",
                        "image_gen": False,
                    },
                    {
                        "id": 87,
                        "name": "linux-small",
                        "machine_size_details": machine,
                        "status": "Ready",
                        "platform": "linux-x64",
                        "image": {"id": "ubuntu-latest", "size": 86},
                        "public_ip_enabled": False,
                        "last_active_on": None,
                    },
                ],
            }
        )
        runners = self.org.get_self_hosted_runner_group(12).get_hosted_runners()
        large, small = runners
        self.assertRequest("GET", f"{GROUP}/hosted-runners")
        self.assertIsInstance(large, HostedActionsRunner)
        self.assertEqual(runners.totalCount, 2)
        self.assertEqual(large.id, 75)
        self.assertEqual(large.name, "linux-large")
        self.assertIn("linux-large", repr(large))
        self.assertEqual(large.runner_group_id, 12)
        self.assertEqual(large.image_details, image)
        self.assertEqual(large.machine_size_details, machine)
        self.assertEqual(large.status, "Ready")
        self.assertEqual(large.platform, "linux-x64")
        self.assertEqual(large.maximum_runners, 10)
        self.assertTrue(large.public_ip_enabled)
        self.assertEqual(large.public_ips, ips)
        self.assertEqual(large.last_active_on, datetime(2025, 5, 12, 2, 59, tzinfo=timezone.utc))
        self.assertFalse(large.image_gen)
        self.assertEqual(small.image_details, {"id": "ubuntu-latest", "size": 86})
        self.assertIsNone(small.last_active_on)
        self.assertIsNone(small.maximum_runners)
        self.assertIsNone(small.public_ips)
        self.send.assert_called_once()

    def testMissingGroupRaisesOnFirstRead(self):
        self.send.return_value = response({"message": "Not Found"}, status=404)
        group = self.org.get_self_hosted_runner_group(12)
        with self.assertRaises(UnknownObjectException):
            group.complete()
        self.assertFalse(group.completed)
        self.assertRequest("GET", GROUP)

    def testMembershipErrorIsPropagated(self):
        self.send.return_value = response({"message": "Access denied"}, status=403)
        group = self.org.get_self_hosted_runner_group(12)
        with self.assertRaises(GithubException) as caught:
            group.remove_repository(34)
        self.assertEqual(caught.exception.status, 403)
        self.assertRequest("DELETE", f"{GROUP}/repositories/34")
        self.send.assert_called_once()

    def testInvalidParametersDoNotSendRequests(self):
        group = self.org.get_self_hosted_runner_group(12)
        for method, args, kwargs in (
            (self.org.get_self_hosted_runner_groups, (34,), {}),
            (self.org.get_self_hosted_runner_group, ("12",), {}),
            (self.org.create_self_hosted_runner_group, ("test",), {"selected_repository_ids": [34, "56"]}),
            (self.org.create_self_hosted_runner_group, ("test",), {"runners": "25"}),
            (self.org.create_self_hosted_runner_group, ("test",), {"selected_workflows": [None]}),
            (self.org.create_self_hosted_runner_group, ("test",), {"network_configuration_id": None}),
            (group.edit, ("test",), {"restricted_to_workflows": "false"}),
            (group.edit, ("test",), {"selected_workflows": WORKFLOW}),
            (group.edit, ("test",), {"network_configuration_id": 5}),
            (group.add_runner, ("25",), {}),
            (group.remove_runner, (None,), {}),
            (group.set_runners, ([25, "27"],), {}),
            (group.add_repository, ("app",), {}),
            (group.remove_repository, ("34",), {}),
            (group.set_repositories, (["app"],), {}),
        ):
            with self.subTest(method=method.__name__, args=args, kwargs=kwargs):
                with self.assertRaises(AssertionError):
                    method(*args, **kwargs)
        self.send.assert_not_called()

    def testEagerClientUsesAbsoluteEnterpriseOrganizationURL(self):
        self.send.side_effect = [
            response({"login": "sample", "url": f"{BASE}/orgs/sample"}),
            response(group_data()),
            response({"total_count": 1, "runner_groups": [group_data()]}),
            response(status=204),
        ]
        with Github(base_url=BASE, seconds_between_requests=0, seconds_between_writes=0) as client:
            org = client.get_organization("sample")
            group = org.get_self_hosted_runner_group(12)
            self.assertTrue(group.completed)
            self.assertEqual(group.url, f"{BASE}{GROUP}")
            self.assertRequest("GET", GROUP)

            listed = org.get_self_hosted_runner_groups().get_page(0)[0]
            self.assertEqual(listed, group)
            listed.add_repository(34)
            self.assertRequest("PUT", f"{GROUP}/repositories/34")
            self.assertEqual(self.send.call_count, 4)

    def testDeleteDoesNotReadALazyGroup(self):
        self.send.return_value = response(status=204)
        self.org.get_self_hosted_runner_group(12).delete()
        self.assertRequest("DELETE", GROUP)
        self.send.assert_called_once()

    def testListedGroupCanChangeMembershipWithoutAnExtraRead(self):
        self.send.side_effect = [
            response({"total_count": 1, "runner_groups": [group_data()]}),
            response(status=204),
        ]
        group = self.org.get_self_hosted_runner_groups()[0]
        group.add_runner(20)
        self.assertRequest("PUT", f"{GROUP}/runners/20")
        self.assertFalse(group.completed)
        self.assertEqual(self.send.call_count, 2)
