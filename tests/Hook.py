############################ Copyrights and license ############################
#                                                                              #
# Copyright 2012 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2012 Zearin <zearin@gonk.net>                                      #
# Copyright 2013 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2014 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2016 Jannis Gebauer <ja.geb@me.com>                                #
# Copyright 2016 Peter Buckley <dx-pbuckley@users.noreply.github.com>          #
# Copyright 2017 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2018 sfdye <tsfdye@gmail.com>                                      #
# Copyright 2019 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2019 TechnicalPirate <35609336+TechnicalPirate@users.noreply.github.com>#
# Copyright 2019 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2020 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2023 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2023 Jirka Borovec <6035284+Borda@users.noreply.github.com>        #
# Copyright 2025 Enrico Minack <github@enrico.minack.dev>                      #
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


class Hook(Framework.TestCase):
    def setUp(self):
        super().setUp()
        self.hook = self.g.withLazy(lazy=True).get_repo("EnricoMi/PyGithub").get_hook(720162395).complete()

    def testAttributes(self):
        self.assertTrue(self.hook.active)
        self.assertEqual(
            self.hook.config, {"insecure_ssl": "0", "url": "https://github.com/EnricoMi/", "content_type": "form"}
        )
        self.assertEqual(self.hook.created_at, datetime(2026, 12, 3, 15, 34, 43, tzinfo=timezone.utc))
        self.assertEqual(
            self.hook.deliveries_url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395/deliveries"
        )
        self.assertEqual(self.hook.events, ["push"])
        self.assertEqual(self.hook.id, 720162395)
        self.assertIsNone(self.hook.last_response.status)
        self.assertEqual(self.hook.last_response.message, "Invalid HTTP Response: 403")
        self.assertEqual(self.hook.last_response.code, 403)
        self.assertEqual(self.hook.name, "web")
        self.assertEqual(self.hook.ping_url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395/pings")
        self.assertEqual(self.hook.test_url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395/test")
        self.assertEqual(self.hook.type, "Repository")
        self.assertEqual(self.hook.updated_at, datetime(2026, 12, 3, 15, 34, 43, tzinfo=timezone.utc))
        self.assertEqual(self.hook.url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395")
        self.assertEqual(self.hook.test_url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395/test")
        self.assertEqual(self.hook.ping_url, "https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395/pings")
        self.assertEqual(
            repr(self.hook), 'Hook(url="https://api.github.com/repos/EnricoMi/PyGithub/hooks/720162395", id=720162395)'
        )
        self.assertEqual(repr(self.hook.last_response), "HookResponse(status=None)")

    def testLazyAttributes(self):
        hook = self.g.withLazy(True).get_repo("lazy/repo").get_hook(42)
        self.assertEqual(str(hook), 'Hook(url="/repos/lazy/repo/hooks/42", id=42)')
        self.assertEqual(hook.id, 42)
        self.assertEqual(hook.url, "/repos/lazy/repo/hooks/42")

    def testEditNameRepositoryHook(self):
        with self.assertWarns(DeprecationWarning) as warning:
            self.hook.edit("web", {"url": "http://foobar.com/hook"})
        self.assertWarning(warning, "Argument name is deprecated")
        self.assertEqual(
            self.hook.config, {"content_type": "form", "insecure_ssl": "0", "url": "http://foobar.com/hook"}
        )
        self.assertEqual(
            self.hook.updated_at,
            datetime(2026, 12, 3, 16, 1, 24, tzinfo=timezone.utc),
        )

    def testEditNameOrganizationHook(self):
        hook = self.g.withLazy(True).get_organization("example").get_hook(42)
        hook.edit("web", {"url": "http://foobar.com/hook"})
        self.assertEqual(hook.config, {"content_type": "form", "insecure_ssl": "0", "url": "http://foobar.com/hook"})
        self.assertEqual(
            hook.updated_at,
            datetime(2026, 12, 3, 16, 1, 24, tzinfo=timezone.utc),
        )

    def testEditWithMinimalParametersRepositoryHook(self):
        self.hook.edit(config={"url": "http://foobar.com/hook"})
        self.assertEqual(
            self.hook.config, {"content_type": "form", "insecure_ssl": "0", "url": "http://foobar.com/hook"}
        )
        self.assertEqual(
            self.hook.updated_at,
            datetime(2026, 12, 3, 16, 1, 24, tzinfo=timezone.utc),
        )

    def testEditWithMinimalParametersOrganizationHook(self):
        hook = self.g.withLazy(True).get_organization("example").get_hook(42)
        hook.edit("web", {"url": "http://foobar.com/hook"})
        self.assertEqual(hook.config, {"content_type": "form", "insecure_ssl": "0", "url": "http://foobar.com/hook"})
        self.assertEqual(
            self.hook.updated_at,
            datetime(2026, 12, 3, 15, 34, 43, tzinfo=timezone.utc),
        )

    def testEditActiveOnlyRepositoryHook(self):
        self.hook.edit(active=False)
        self.assertFalse(self.hook.active)

    def testEditActiveOnlyOrganizationHook(self):
        hook = self.g.withLazy(True).get_organization("example").get_hook(42)
        hook.edit(active=False)
        self.assertFalse(hook.active)

    def testEditRejectsNone(self):
        with self.assertRaises(AssertionError):
            self.hook.edit(None, {})
        with self.assertRaises(AssertionError):
            self.hook.edit("web", None)

    def testCreate(self):
        repo = self.g.withLazy(lazy=True).get_repo("EnricoMi/PyGithub")
        hook = repo.create_hook("web", {"url": "https://github.com/EnricoMi/"})
        self.assertEqual(hook.id, 720162395)

    def testDelete(self):
        self.hook.delete()

    def testTest(self):
        self.hook.test()  # This does not update attributes of hook

    def testPing(self):
        self.hook.ping()  # This does not update attributes of hook

    def testEditWithAllParameters(self):
        self.hook.edit(config={"url": "http://foobar.com"}, events=["fork", "push"])
        self.assertEqual(self.hook.events, ["push", "fork"])
        self.hook.edit(config={"url": "http://foobar.com"}, add_events=["push"])
        self.assertEqual(self.hook.events, ["fork", "push"])
        self.hook.edit(config={"url": "http://foobar.com"}, remove_events=["fork"])
        self.assertEqual(self.hook.events, ["push"])
        self.hook.edit(config={"url": "http://foobar.com"}, active=True)
        self.assertTrue(self.hook.active)
