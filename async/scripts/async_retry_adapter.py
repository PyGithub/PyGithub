"""Handle GitHub rate-limit responses that require an asynchronous body read."""

from contextvars import ContextVar
from typing import Any

from niquests import AsyncResponse

from githubasyncio.GithubException import GithubException
from githubasyncio.GithubRetry import GithubRetry
from githubasyncio.requestlib import PreparedRequest, Retry, adapters, exceptions, urllib3, utils


class AsyncRetryAdapter(adapters.AsyncHTTPAdapter):
    # niquests reads max_retries from the shared adapter on each send. Keep the
    # updated budget private to this request, including retries made by urllib3.
    _current_retry: ContextVar[tuple["AsyncRetryAdapter", Retry] | None] = ContextVar("current_retry", default=None)

    @property
    def max_retries(self) -> int | Retry:
        current = self._current_retry.get()
        if current is not None and current[0] is self:
            return current[1]
        return self._default_retry

    @max_retries.setter
    def max_retries(self, value: int | Retry) -> None:
        self._default_retry = value

    async def send(self, request: PreparedRequest, *args: Any, **kwargs: Any) -> AsyncResponse:
        if not isinstance(self._default_retry, GithubRetry):
            return await super().send(request, *args, **kwargs)

        token = self._current_retry.set((self, self._default_retry))
        try:
            while True:
                response = await super().send(request, *args, **kwargs)
                if response.raw is None or response.status_code is None or request.method is None:
                    return response
                retry = response.raw.retries
                if not isinstance(retry, GithubRetry) or not retry.should_inspect(
                    request.method, response.status_code, bool(response.headers.get("Retry-After"))
                ):
                    return response

                # Keep the body on this response so existing increment overrides can use the same signature.
                try:
                    response.raw._awaited_body = await response.content or b""
                except exceptions.RequestException as exc:
                    raise GithubException(response.status_code, response.reason, dict(response.headers)) from exc

                try:
                    next_retry = retry.increment(
                        request.method, request.path_url, response.raw, _pool=response.raw._pool
                    )
                except urllib3.exceptions.MaxRetryError as exc:
                    if retry.raise_on_status:
                        raise exceptions.RetryError(exc, request=request) from exc
                    return response
                await next_retry.async_sleep()
                if request._body_position is not None:
                    utils.rewind_body(request)
                self._current_retry.set((self, next_retry))
        finally:
            self._current_retry.reset(token)
