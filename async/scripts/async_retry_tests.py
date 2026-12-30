import asyncio
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import pytest

from githubasyncio import Github
from githubasyncio.AsyncRetryAdapter import AsyncRetryAdapter
from githubasyncio.GithubException import GithubException, RateLimitExceededExceedsMaxWait
from githubasyncio.GithubRetry import GithubRetry
from githubasyncio.Requester import HTTPSRequestsConnectionClass
from githubasyncio.requestlib import exceptions

SECONDARY_LIMIT: tuple[int, dict[str, str], dict[str, str]] = (
    403,
    {},
    {"message": "You have exceeded a secondary rate limit."},
)


@pytest.fixture
def server():
    responses = []
    hits = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def handle_request(self):
            self.connection.settimeout(5)
            length = int(self.headers.get("Content-Length", 0))
            received = self.rfile.read(length)
            hits.append((self.path, received))
            if len(received) != length:
                self.close_connection = True
                return
            # A broken retry budget must fail the test instead of replaying the last response forever.
            if len(hits) > len(responses):
                self.send_error(400, "Unexpected extra request")
                return
            reply = responses[len(hits) - 1]
            status, headers, payload = reply() if callable(reply) else reply
            body = json.dumps(payload).encode()
            self.send_response(status)
            for name, value in headers.items():
                self.send_header(name, value)
            self.send_header("Content-Type", "application/json")
            if "Content-Length" not in headers:
                self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST = handle_request

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as httpd:
        thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield f"http://127.0.0.1:{httpd.server_port}", responses, hits
        finally:
            httpd.shutdown()
            thread.join()


def get_branch(url, retry):
    async def run():
        client = Github(base_url=url, retry=retry, seconds_between_requests=0)
        try:
            return await client.get_repo("org/repo").default_branch
        finally:
            await client.close()

    return asyncio.run(run())


@pytest.mark.parametrize(
    ("headers", "message", "expected_wait"),
    [
        ({"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "0"}, "API rate limit exceeded", 0),
        ({}, "You have exceeded a secondary rate limit.", 15),
        ({"Retry-After": "0"}, "You have exceeded a secondary rate limit.", 0),
    ],
)
def test_rate_limit_retry(server, headers, message, expected_wait):
    url, responses, hits = server
    responses.extend([(403, headers, {"message": message}), (200, {}, {"default_branch": "main"})])
    with patch.object(GithubRetry, "async_sleep", autospec=True) as sleep:
        assert get_branch(url, GithubRetry(total=1, secondary_rate_wait=15)) == "main"
    if expected_wait:
        sleep.assert_awaited_once()
        assert sleep.await_args.args[0].get_backoff_time() == expected_wait
    assert len(hits) == 2


def test_permission_error_is_printable(server):
    url, responses, hits = server
    message = "Resource not accessible by integration"
    responses.append((403, {}, {"message": message}))
    with pytest.raises(GithubException) as exc:
        get_branch(url, GithubRetry(total=3))
    assert exc.value.status == 403
    assert message in str(exc.value)
    assert message in repr(exc.value)
    assert len(hits) == 1


@pytest.mark.parametrize("statuses", [(403, 403), (500, 403), (403, 500)])
def test_retry_limit(server, statuses):
    url, responses, hits = server
    responses.extend((status, {}, {"message": "You have exceeded a secondary rate limit."}) for status in statuses)
    with pytest.raises(exceptions.RetryError):
        get_branch(url, GithubRetry(total=1, secondary_rate_wait=0))
    assert len(hits) == 2


def test_exhausted_retry_returns_response_when_configured(server):
    url, responses, hits = server
    responses.append(SECONDARY_LIMIT)
    with pytest.raises(GithubException) as exc:
        get_branch(url, GithubRetry(total=0, raise_on_status=False))
    assert exc.value.status == 403
    assert len(hits) == 1


def test_disallowed_method_is_not_retried(server):
    url, responses, hits = server
    responses.append(SECONDARY_LIMIT)
    with pytest.raises(GithubException):
        get_branch(url, GithubRetry(total=1, allowed_methods={"POST"}, secondary_rate_wait=0))
    assert len(hits) == 1


def test_max_rate_limit_wait(server):
    url, responses, hits = server
    headers = {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": str(int(time.time()) + 60)}
    responses.append((403, headers, {"message": "API rate limit exceeded"}))
    with pytest.raises(RateLimitExceededExceedsMaxWait):
        get_branch(url, GithubRetry(total=1, max_rate_limit_wait=1))
    assert len(hits) == 1


@pytest.mark.parametrize("statuses", [(403, 201), (500, 403, 201)])
def test_upload_body_is_resent_in_full(server, tmp_path, statuses):
    url, responses, hits = server
    responses.extend(SECONDARY_LIMIT if status == 403 else (status, {}, {}) for status in statuses)
    asset = tmp_path / "asset.bin"
    content = bytes(range(256)) * 800
    asset.write_bytes(content)

    async def run():
        retry = GithubRetry(total=2, secondary_rate_wait=0)
        async with Github(base_url=url, retry=retry, seconds_between_requests=0) as client:
            await client.requester.requestBlobAndCheck("POST", "/upload", input=str(asset))

    asyncio.run(run())
    assert hits == [("/upload", content)] * len(statuses)


def test_concurrent_requests_have_separate_budgets(server):
    url, responses, hits = server
    retry_started = threading.Event()
    release_retry = threading.Event()

    def hold_first_retry():
        retry_started.set()
        if not release_retry.wait(timeout=10):
            return 408, {}, {}
        return 200, {}, {}

    responses.extend([SECONDARY_LIMIT, hold_first_retry, SECONDARY_LIMIT, (200, {}, {})])

    async def run():
        retry = GithubRetry(total=1, secondary_rate_wait=0)
        async with Github(base_url=url, retry=retry, seconds_between_requests=0) as client:
            first = asyncio.create_task(client.requester.requestJsonAndCheck("GET", "/first"))
            try:
                assert await asyncio.to_thread(retry_started.wait, 5)
                await client.requester.requestJsonAndCheck("GET", "/second")
            finally:
                release_retry.set()
                await first

    asyncio.run(run())
    assert [path for path, _ in hits] == ["/first", "/first", "/second", "/second"]


def test_https_connections_use_the_retry_adapter():
    async def run():
        connection = HTTPSRequestsConnectionClass("api.github.com", retry=GithubRetry())
        try:
            assert isinstance(connection.session.get_adapter("https://api.github.com/"), AsyncRetryAdapter)
        finally:
            await connection.close()

    asyncio.run(run())


def test_unreadable_403_body_raises_github_exception(server):
    url, responses, hits = server
    responses.append((403, {"Content-Length": "100", "Connection": "close"}, {"message": "truncated"}))
    with pytest.raises(GithubException) as exc:
        get_branch(url, GithubRetry(total=1))
    assert exc.value.status == 403
    assert exc.value.data == "Forbidden"
    assert isinstance(exc.value.__cause__, exceptions.RequestException)
    assert len(hits) == 1


def test_subclass_with_existing_increment_signature(server):
    class CustomRetry(GithubRetry):
        def increment(self, method=None, url=None, response=None, error=None, _pool=None, _stacktrace=None):
            return super().increment(method, url, response, error, _pool, _stacktrace)

    url, responses, hits = server
    responses.extend([SECONDARY_LIMIT, (200, {}, {"default_branch": "main"})])
    assert get_branch(url, CustomRetry(total=1, secondary_rate_wait=0)) == "main"
    assert len(hits) == 2


def test_exhausted_retry_names_the_host(server):
    url, responses, hits = server
    responses.append(SECONDARY_LIMIT)
    with pytest.raises(exceptions.RetryError) as exc:
        get_branch(url, GithubRetry(total=0))
    assert "host='127.0.0.1'" in str(exc.value)
    assert "url: /repos/org/repo" in str(exc.value)
    assert len(hits) == 1
