import typing as t
from http import HTTPStatus

import httpx2

from webapi.biz.errors import BizProblem

CLIENT_TIMEOUT = httpx2.Timeout(10, connect=3)


class ClientResponse(t.Protocol):
    """Common shape of the `Response` returned by generated clients' `sync_detailed`."""

    @property
    def status_code(self) -> HTTPStatus: ...

    @property
    def content(self) -> bytes: ...

    @property
    def parsed(self) -> t.Any: ...


def parsed_or_raise[T](resp: ClientResponse, expected: type[T], exc: type[BizProblem]) -> T:
    if resp.status_code != HTTPStatus.OK or not isinstance(resp.parsed, expected):
        raise exc(detail=resp.content.decode(errors="replace"))
    return resp.parsed


def raise_for_status(resp: ClientResponse, exc: type[BizProblem]) -> None:
    if resp.status_code != HTTPStatus.OK:
        raise exc(detail=resp.content.decode(errors="replace"))
