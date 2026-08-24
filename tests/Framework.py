############################ Copyrights and license ############################
#                                                                              #
# Copyright 2012 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2012 Zearin <zearin@gonk.net>                                      #
# Copyright 2013 AKFish <akfish@gmail.com>                                     #
# Copyright 2013 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2014 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2015 Uriel Corfa <uriel@corfa.fr>                                  #
# Copyright 2016 Peter Buckley <dx-pbuckley@users.noreply.github.com>          #
# Copyright 2017 Chris McBride <thehighlander@users.noreply.github.com>        #
# Copyright 2017 Hugo <hugovk@users.noreply.github.com>                        #
# Copyright 2017 Simon <spam@esemi.ru>                                         #
# Copyright 2018 Arda Kuyumcu <kuyumcuarda@gmail.com>                          #
# Copyright 2018 Jacopo Notarstefano <jacopo.notarstefano@gmail.com>           #
# Copyright 2018 Laurent Mazuel <lmazuel@microsoft.com>                        #
# Copyright 2018 Mike Miller <github@mikeage.net>                              #
# Copyright 2018 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2018 sfdye <tsfdye@gmail.com>                                      #
# Copyright 2019 Adam Baratz <adam.baratz@gmail.com>                           #
# Copyright 2019 Filipe Laíns <filipe.lains@gmail.com>                         #
# Copyright 2019 Isac Souza <isouza@daitan.com>                                #
# Copyright 2019 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2019 TechnicalPirate <35609336+TechnicalPirate@users.noreply.github.com>#
# Copyright 2019 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2020 Alice GIRARD <bouhahah@gmail.com>                             #
# Copyright 2020 Michał Górny <mgorny@gentoo.org>                              #
# Copyright 2020 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2021 Amador Pahim <apahim@redhat.com>                              #
# Copyright 2021 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2023 Denis Blanchette <dblanchette@coveo.com>                      #
# Copyright 2023 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2023 Jirka Borovec <6035284+Borda@users.noreply.github.com>        #
# Copyright 2023 Jonathan Leitschuh <jonathan.leitschuh@gmail.com>             #
# Copyright 2023 Trim21 <trim21.me@gmail.com>                                  #
# Copyright 2023 chantra <chantra@users.noreply.github.com>                    #
# Copyright 2025 Alex Olieman <alex@olieman.net>                               #
# Copyright 2025 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2025 Maja Massarini <2678400+majamassarini@users.noreply.github.com>#
# Copyright 2025 Matej Focko <mfocko@users.noreply.github.com>                 #
# Copyright 2025 Neel Malik <41765022+neel-m@users.noreply.github.com>         #
# Copyright 2026 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2026 Hugo van Kemenade <1324225+hugovk@users.noreply.github.com>   #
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

import contextlib
import functools
import importlib.util
import json
import os
import traceback
import unittest
import warnings
from collections.abc import Generator
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

import vcr
import vcr.cassette
from vcr.matchers import read_body, requests_match
from vcr.stubs import VCRConnection

import github
from github import Consts
from github.requestlib import CaseInsensitiveDict, Url

from . import VcrSerializer

APP_PRIVATE_KEY = """
-----BEGIN RSA PRIVATE KEY-----
MIICXAIBAAKBgQC+5ePolLv6VcWLp2f17g6r6vHl+eoLuodOOfUl8JK+MVmvXbPa
xDy0SS0pQhwTOMtB0VdSt++elklDCadeokhEoGDQp411o+kiOhzLxfakp/kewf4U
HJnu4M/A2nHmxXVe2lzYnZvZHX5BM4SJo5PGdr0Ue2JtSXoAtYr6qE9maQIDAQAB
AoGAFhOJ7sy8jG+837Clcihso+8QuHLVYTPaD+7d7dxLbBlS8NfaQ9Nr3cGUqm/N
xV9NCjiGa7d/y4w/vrPwGh6UUsA+CvndwDgBd0S3WgIdWvAvHM8wKgNh/GBLLzhT
Bg9BouRUzcT1MjAnkGkWqqCAgN7WrCSUMLt57TNleNWfX90CQQDjvVKTT3pOiavD
3YcLxwkyeGd0VMvKiS4nV0XXJ97cGXs2GpOGXldstDTnF5AnB6PbukdFLHpsx4sW
Hft3LRWnAkEA1pY15ke08wX6DZVXy7zuQ2izTrWSGySn7B41pn55dlKpttjHeutA
3BEQKTFvMhBCphr8qST7Wf1SR9FgO0tFbwJAEhHji2yy96hUyKW7IWQZhrem/cP8
p4Va9CQolnnDZRNgg1p4eiDiLu3dhLiJ547joXuWTBbLX/Y1Qvv+B+a74QJBAMCW
O3WbMZlS6eK6//rIa4ZwN00SxDg8I8FUM45jwBsjgVGrKQz2ilV3sutlhIiH82kk
m1Iq8LMJGYl/LkDJA10CQBV1C+Xu3ukknr7C4A/4lDCa6Xb27cr1HanY7i89A+Ab
eatdM6f/XVqWp8uPT9RggUV9TjppJobYGT2WrWJMkYw=
-----END RSA PRIVATE KEY-----
"""

# Signing JWTs with a private key requires the optional dependency PyJWT (PyGithub[jwt])
jwt_available = importlib.util.find_spec("jwt") is not None
requires_jwt = unittest.skipUnless(jwt_available, "requires PyJWT, install PyGithub[jwt]")
requires_no_jwt = unittest.skipIf(jwt_available, "tests behaviour without PyJWT")

# Creating or updating secrets requires optional dependency PyNaCl via encryption support (PyGithub[encryption])
nacl_available = importlib.util.find_spec("nacl") is not None
requires_nacl = unittest.skipUnless(nacl_available, "requires PyNaCl, install PyGithub[encryption]")
requires_no_nacl = unittest.skipIf(nacl_available, "tests behaviour without PyNaCl")


@dataclass
class Request:
    protocol: str
    verb: str
    host: str
    port: int | None
    url: str
    request_headers: dict[str, Any]
    input: Any

    def with_response(self, status: int, response_headers: dict[str, Any], output: bytes) -> RequestResponse:
        return RequestResponse(
            self.protocol,
            self.verb,
            self.host,
            self.port,
            self.url,
            self.request_headers,
            self.input,
            status,
            response_headers,
            output,
        )


@dataclass
class RequestResponse(Request):
    protocol: str
    verb: str
    host: str
    port: int | None
    url: str
    request_headers: dict[str, Any]
    input: Any
    status: int
    response_headers: dict[str, Any]
    output: bytes


class OrderedCassette(vcr.cassette.Cassette):
    """
    Same as vcrpy's ``Cassette``, but only ever considers the next not-yet-played interaction as a candidate match,
    instead of searching the whole cassette for any not-yet-played interaction that matches.

    vcrpy's default behavior replays same-shaped requests in recording order (since
    it always returns the earliest unplayed match), but happily serves requests out of order
    relative to *other*, differently-shaped requests -- e.g. cassette [A, B, C] replays fine as
    [B, A, C] as long as each of A, B, C individually matches something unplayed. That would let a
    refactor that accidentally reorders API calls pass silently. Requiring an exact match against
    the next interaction turns that into a hard ``CannotOverwriteExistingCassetteException``.

    """

    def _responses(self, request):
        request = self._before_record_request(request)
        for index, (stored_request, response) in enumerate(self.data):
            if self.play_counts[index] == 0:
                if requests_match(request, stored_request, self._match_on):
                    yield index, response
                return


class OrderedVCR(vcr.VCR):
    def _use_cassette(self, with_current_defaults=False, **kwargs):
        if with_current_defaults:
            config = self.get_merged_config(**kwargs)
            return OrderedCassette.use(**config)
        args_getter = functools.partial(self.get_merged_config, **kwargs)
        return OrderedCassette.use_arg_getter(args_getter)


def request_body(request, recorded):
    actual_body = read_body(request) or b""
    recorded_body = read_body(recorded) or b""
    try:
        # Normalize key order and whitespace, but keep types distinct (true != 1 != 1.0),
        # which comparing the decoded values with == would not.
        actual_value = json.dumps(json.loads(actual_body), sort_keys=True)
        recorded_value = json.dumps(json.loads(recorded_body), sort_keys=True)
    except ValueError:
        # The replay format stores non-JSON bodies on a single line.
        actual_value = VcrSerializer._body_to_input_line(actual_body)
        recorded_value = VcrSerializer._body_to_input_line(recorded_body)
    assert actual_value == recorded_value, f"Request body differs: {actual_value!r} != {recorded_value!r}"


# Headers as PyGithub sends them: without those added by requests / niquests, see VcrSerializer.TRANSPORT_HEADERS.
def _comparable_headers(headers):
    result = {}
    for name, value in headers.items():
        name = name.lower()
        value = value[0] if isinstance(value, (list, tuple)) else value
        value = value.decode("latin-1") if isinstance(value, bytes) else str(value)
        if VcrSerializer.isTransportHeader(name, value):
            continue
        result[name] = value
    if "authorization" in result:
        # mask credentials the same way the replay data does
        masked = {"Authorization": result["authorization"]}
        VcrSerializer.fixAuthorizationHeader(masked)
        result["authorization"] = masked["Authorization"]
    return result


def request_headers(request, recorded):
    actual_headers = _comparable_headers(request.headers)
    recorded_headers = _comparable_headers(recorded.headers)
    # requests / niquests add Content-Length to every request with a body, which older replay data does not
    # contain; PyGithub sets it itself for uploads, so compare it whenever it is recorded
    if "content-length" not in recorded_headers:
        actual_headers.pop("content-length", None)
    # dicts compare regardless of header order
    if actual_headers != recorded_headers:
        differing = {
            name: (actual_headers.get(name), recorded_headers.get(name))
            for name in sorted(actual_headers.keys() | recorded_headers.keys())
            if actual_headers.get(name) != recorded_headers.get(name)
        }
        raise AssertionError(
            f"Request headers differ: {dict(sorted(actual_headers.items()))!r} != "
            f"{dict(sorted(recorded_headers.items()))!r}, (sent, recorded): {differing!r}"
        )


# A single VCR instance, shared across all tests: it patches http.client/urllib3 generically
# enough that it transparently intercepts both "requests" and "niquests" traffic (see
# https://niquests.readthedocs.io/en/latest/community/extensions.html), unlike "responses",
# which required fooling it into believing niquests IS requests via sys.modules aliasing.
# OrderedVCR additionally enforces that requests are replayed in exactly the order they were
# recorded (see OrderedCassette above).
_vcr = OrderedVCR(
    serializer="pygithub-replaydata",
    record_mode="none",
    match_on=("method", "scheme", "host", "port", "path", "query", "request_headers", "request_body"),
)
_vcr.register_matcher("request_headers", request_headers)
_vcr.register_matcher("request_body", request_body)
_vcr.register_serializer("pygithub-replaydata", VcrSerializer)
_vcr.register_persister(VcrSerializer.Utf8FilesystemPersister)


# urllib3-future >= 2.25.902 (niquests) peeks into an idle pooled connection for unsolicited data
# before reusing it (``HTTPConnection.peek_and_react``). vcrpy's connection stubs inherit that
# method, but during playback it runs against vcrpy's ``VCRFakeSocket`` (fails on missing
# ``gettimeout()``, or on Windows on ``select()`` of a non-socket) and the stub's ``_protocol``
# (which vcrpy uses for the URL scheme string). Like vcrpy's own ``is_connection_dropped`` patch,
# report an idle connection during playback and peek into the real connection while recording.
def _vcrConnectionPeekAndReact(self: VCRConnection, *args: Any, **kwargs: Any) -> bool:
    if getattr(self.real_connection, "sock", None) is None:
        return False
    return self.real_connection.peek_and_react(*args, **kwargs)


if not hasattr(VCRConnection, "peek_and_react"):
    VCRConnection.peek_and_react = _vcrConnectionPeekAndReact  # type: ignore[attr-defined]


class CassetteConnection:
    """
    Base for the classes injected via ``Requester.injectConnectionClasses``.

    All the actual HTTP interception (matching, recording, replaying) is done by ``vcrpy``,
    patched in transparently underneath ``self._realConnection`` (an unmodified
    ``HTTP[S]RequestsConnectionClass``, i.e. the real ``requests``/``niquests`` ``Session``).
    The only thing this class does is make sure the *correct* cassette -- matching the
    currently running setUp/test/tearDown method, or a ``replayData()`` override -- is active
    before the connection is used, mirroring how many real requests happen to reuse a
    single connection per test (``Requester.__persist`` is disabled while testing, so a new
    connection is created for every single HTTP request).

    """

    def __init__(self, host, port, *args, **kwds):
        BasicTestCase.ensureCassette()
        self.__cnx = self._realConnection(host, port, *args, **kwds)

    @property
    def host(self):
        return self.__cnx.host

    def request(self, verb, url, input, headers, stream=False):
        self.__cnx.request(verb, url, input, headers, stream=stream)

    def getresponse(self):
        return self.__cnx.getresponse()

    def close(self):
        return self.__cnx.close()


class CassetteHttpConnection(CassetteConnection):
    _realConnection = github.Requester.HTTPRequestsConnectionClass


class CassetteHttpsConnection(CassetteConnection):
    _realConnection = github.Requester.HTTPSRequestsConnectionClass


class BasicTestCase(unittest.TestCase):
    recordMode = False
    replayDataFolder = os.path.join(os.path.dirname(__file__), "ReplayData")

    # The test currently running, i.e. the one whose stack `ensureCassette()` should inspect
    # to resolve the active replay file. `CassetteConnection.__init__` cannot reach this any
    # other way, since `Requester.injectConnectionClasses` only takes classes, not instances.
    __activeInstance: BasicTestCase | None = None

    def __init__(self, methodName="runTest") -> None:
        super().__init__(methodName)
        self.authMode = "token"
        self.per_page = Consts.DEFAULT_PER_PAGE
        self.retry = None
        self.pool_size = None
        self.seconds_between_requests: float | None = None
        self.seconds_between_writes: float | None = None

    def setUp(self):
        super().setUp()
        self.__customFilename: str | None = None
        self.__cassettePath: str | None = None
        self.__loadedCassettePaths: set[str] = set()
        self.__cassetteCm = None
        self.__cassette = None
        self.__capturedRequests: list[RequestResponse] | None = None
        self.__previousInteractions: list[tuple[Any, Any]] = []
        self.__noRecord = False
        BasicTestCase.__activeInstance = self

        github.Requester.Requester.injectConnectionClasses(
            CassetteHttpConnection,
            CassetteHttpsConnection,
        )
        if (
            self.recordMode
        ):  # pragma no cover (Branch useful only when recording new tests, not used during automated tests)
            import GithubCredentials  # type: ignore

            self.oauth_token = (
                github.Auth.Token(GithubCredentials.oauth_token) if GithubCredentials.oauth_token else None
            )
            self.jwt = github.Auth.AppAuthToken(GithubCredentials.jwt) if GithubCredentials.jwt else None
            self.app_auth = (
                github.Auth.AppAuth(GithubCredentials.app_id, GithubCredentials.app_private_key)
                if GithubCredentials.app_id and GithubCredentials.app_private_key
                else None
            )
        else:
            self.oauth_token = github.Auth.Token("oauth_token")
            self.jwt = github.Auth.AppAuthToken("jwt")
            self.app_auth = github.Auth.AppAuth(123456, APP_PRIVATE_KEY)

    def setPerPage(self, per_page):
        self.per_page = per_page

    def setRetry(self, retry):
        self.retry = retry

    def setPoolSize(self, pool_size):
        self.pool_size = pool_size

    def setSecondsBetweenRequests(self, seconds_between_requests):
        self.seconds_between_requests = seconds_between_requests

    def setSecondsBetweenWrites(self, seconds_between_writes):
        self.seconds_between_writes = seconds_between_writes

    @property
    def thisTestFailed(self) -> bool:
        if hasattr(self._outcome, "errors"):  # type: ignore
            # Python 3.4 - 3.10
            result = self.defaultTestResult()
            self._feedErrorsToResult(result, self._outcome.errors)  # type: ignore
            ok = all(test != self for test, text in result.errors + result.failures)
            return not ok
        else:
            # Python 3.11+
            return self._outcome.result._excinfo is not None and self._outcome.result._excinfo  # type: ignore

    def tearDown(self):
        super().tearDown()
        failed = self.thisTestFailed
        self.__closeCassetteIfNeeded(silent=failed)
        github.Requester.Requester.resetConnectionClasses()
        BasicTestCase.__activeInstance = None
        if not self.recordMode and not failed:
            self.__assertOwnReplayDataLoaded()

    def __assertOwnReplayDataLoaded(self) -> None:
        """
        Replay data that the test (or its setUp) would load, but does not, because it sends no request.

        Replay data that no test can load at all is detected statically by tests/ReplayDataFiles.py.
        """
        methods = [self._testMethodName]
        # only a setUp defined by a test class (not the one of this framework) can load <Class>.setUp.txt
        if any(
            "setUp" in vars(cls)
            for cls in type(self).__mro__
            if issubclass(cls, BasicTestCase) and cls.__module__ != __name__
        ):
            methods.append("setUp")
        for method in methods:
            fileName = f"{self.__class__.__name__}.{method}.txt"
            path = os.path.join(self.replayDataFolder, fileName)
            if os.path.exists(path) and path not in self.__loadedCassettePaths:
                self.fail(f"Replay data {fileName} is not used by {method}, remove it")

    def assertWarning(self, warning, expected):
        self.assertWarnings(warning, expected)

    def assertWarnings(self, warning, *expecteds):
        actual = [(type(message), type(message.message), message.message.args) for message in warning.warnings]
        expected = [(warnings.WarningMessage, DeprecationWarning, (expected,)) for expected in expecteds]
        self.assertSequenceEqual(actual, expected)

    @contextlib.contextmanager
    def ignoreWarning(self, category=Warning, module=""):
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=category, module=module)
            yield

    @contextlib.contextmanager
    def replayData(self, filename: str):
        previous = self.__customFilename
        self.__customFilename = filename
        try:
            yield
        finally:
            self.__customFilename = previous

    @contextlib.contextmanager
    def captureRequests(self) -> Generator[list[RequestResponse]]:
        requests: list[RequestResponse] = []
        previous = self.__capturedRequests
        self.__capturedRequests = requests
        try:
            yield requests
        finally:
            self.__capturedRequests = previous

    @contextlib.contextmanager
    def noRecord(self) -> Generator[None]:
        """
        While recording (``--record``), serve the requests made inside this block from the replay data
        that was recorded before, instead of calling the Github API. The replayed interactions are written
        to the new replay data like any other interaction.

        Use this for requests that cannot be recorded again, for instance because they depend on a repository
        that no longer exists, or because they change something (like adding a comment).
        Outside of recording mode, this does nothing: requests are replayed as usual.
        """
        previous = self.__noRecord
        self.__noRecord = True
        try:
            yield
        finally:
            self.__noRecord = previous

    @classmethod
    def ensureCassette(cls) -> None:
        """
        Called once per HTTP connection (i.e. once per request, connection reuse is disabled while testing) to make
        sure the vcrpy cassette matching the currently running setUp/test/tearDown method -- or a ``replayData()``
        override -- is the active one.
        """
        self = cls.__activeInstance
        if self is not None:
            self.__ensureCassette()

    def __resolveFileName(self) -> str | None:
        if self.__customFilename:
            return self.__customFilename
        fileName = None
        for _, _, functionName, _ in traceback.extract_stack():
            if functionName.startswith("test") or functionName == "setUp" or functionName == "tearDown":
                # because in class Hook(Framework.TestCase), method testTest calls Hook.test
                if functionName != "test":
                    fileName = f"{self.__class__.__name__}.{functionName}.txt"
        return fileName

    def __ensureCassette(self) -> None:
        fileName = self.__resolveFileName()
        path = os.path.join(self.replayDataFolder, fileName) if fileName else None
        if path == self.__cassettePath:
            return
        self.__closeCassetteIfNeeded()
        self.__cassettePath = path
        if path is None:
            self.__previousInteractions = []
            return
        self.__loadedCassettePaths.add(path)
        record_mode = "all" if self.recordMode else "none"
        # vcrpy's "all" record mode never plays back existing interactions, but it still loads them
        # from disk. drop_unused_requests makes it write only the interactions of this run, instead
        # of keeping the stale ones.
        cassetteCm = _vcr.use_cassette(path, record_mode=record_mode, drop_unused_requests=self.recordMode)
        self.__cassette = cassetteCm.__enter__()
        self.__cassetteCm = cassetteCm
        # the interactions loaded from disk, which noRecord() serves while recording
        self.__previousInteractions = (
            list(zip(self.__cassette.requests, self.__cassette.responses)) if self.recordMode else []
        )
        # wired unconditionally (not just while captureRequests() is active) and exactly once per
        # cassette: __recordInteraction() itself checks __capturedRequests, so this single wiring
        # transparently reflects whatever captureRequests() call is active by the time each
        # request actually happens, without ever double-wrapping play_response/append.
        self.__wireCaptureHook(self.__cassette)

    def __closeCassetteIfNeeded(self, silent=False):
        if self.__cassetteCm is not None:
            if (
                not self.recordMode and not silent
            ):  # pragma no branch (Branch useful only when recording new tests, not used during automated tests)
                self.assertTrue(
                    self.__cassette.all_played,
                    f"Not all replay data was used in {self.__cassettePath}",
                )
            self.__cassetteCm.__exit__(None, None, None)
            self.__cassetteCm = None
            self.__cassette = None

    def __wireCaptureHook(self, cassette) -> None:
        originalPlayResponse = cassette.play_response
        originalAppend = cassette.append

        def play_response(request):
            response = originalPlayResponse(request)
            self.__recordInteraction(request, response)
            return response

        def append(request, response):
            originalAppend(request, response)
            self.__recordInteraction(request, response)

        originalCanPlay = cassette.can_play_response_for

        def previous_index(request) -> int | None:
            request = cassette._before_record_request(request)
            for index, (stored, _) in enumerate(self.__previousInteractions):
                if requests_match(request, stored, cassette._match_on):
                    return index
            return None

        def can_play_response_for(request) -> bool:
            if self.recordMode and self.__noRecord:  # pragma no cover (only used when recording)
                if previous_index(request) is None:
                    raise AssertionError(
                        f"noRecord() has been used, but the existing replay data has no response for "
                        f"{request.method} {request.uri}. Adjust the request to match the existing data, "
                        f"or remove noRecord() to record new data."
                    )
                return True
            return originalCanPlay(request)

        def play_response_noRecord(request):
            if self.recordMode and self.__noRecord:  # pragma no cover (only used when recording)
                index = previous_index(request)
                _, response = self.__previousInteractions.pop(index)
                # keep the interaction in the new replay data
                append(request, response)
                return response
            return play_response(request)

        cassette.play_response = play_response_noRecord
        cassette.can_play_response_for = can_play_response_for
        cassette.append = append

    def __recordInteraction(self, request, response) -> None:
        if self.__capturedRequests is None:
            return
        parts = urlsplit(request.uri)
        url = parts.path + (f"?{parts.query}" if parts.query else "")
        response_headers = CaseInsensitiveDict(
            {name: values[0] if isinstance(values, list) else values for name, values in response["headers"].items()},
        )
        self.__capturedRequests.append(
            RequestResponse(
                parts.scheme,
                request.method,
                parts.hostname,
                parts.port,
                url,
                dict(request.headers),
                request.body,
                response["status"]["code"],
                {k: v for k, v in response_headers.lower_items()},
                response["body"]["string"],
            ),
        )

    def assertListKeyEqual(self, elements, key, expectedKeys):
        realKeys = [key(element) for element in elements]
        self.assertEqual(realKeys, expectedKeys)

    def assertListKeyBegin(self, elements, key, expectedKeys):
        realKeys = [key(element) for element in elements[: len(expectedKeys)]]
        self.assertEqual(realKeys, expectedKeys)


class TestCase(BasicTestCase):
    def doCheckFrame(self, obj, frame):
        if obj._headers == {} and frame is None:
            return
        if obj._headers is None and frame == {}:
            return
        self.assertEqual(obj._headers, frame[2])

    def getFrameChecker(self):
        return lambda requester, obj, frame: self.doCheckFrame(obj, frame)

    def setUp(self):
        super().setUp()

        # Set up frame debugging
        github.GithubObject.GithubObject.setCheckAfterInitFlag(True)
        github.Requester.Requester.setDebugFlag(True)
        github.Requester.Requester.setOnCheckMe(self.getFrameChecker())

        self.g = self.get_github(self.authMode, self.retry, self.pool_size)

    def get_github(self, authMode, retry=None, pool_size=None):
        if authMode == "token":
            auth = self.oauth_token
        elif authMode == "jwt":
            auth = self.jwt
        elif authMode == "app":
            auth = self.app_auth
        elif self.authMode == "none":
            auth = None
        else:
            raise ValueError(f"Unsupported test auth mode: {authMode}")

        return github.Github(
            auth=auth,
            per_page=self.per_page,
            retry=retry,
            pool_size=pool_size,
            seconds_between_requests=self.seconds_between_requests,
            seconds_between_writes=self.seconds_between_writes,
        )


def activateRecordMode():  # pragma no cover (Function useful only when recording new tests, not used during automated tests)
    BasicTestCase.recordMode = True
