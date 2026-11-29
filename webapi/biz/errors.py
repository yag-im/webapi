import logging

from fastapi import (
    FastAPI,
    Request,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import Response
from fastapi_rfc9457 import Problem
from fastapi_rfc9457.handlers import make_handlers
from fastapi_rfc9457.server import (
    add_problem_handlers,
    get_problem_docs_router,
)

PROBLEM_DOCS_PREFIX = "/api/problems"

log = logging.getLogger("webapi")


class BizProblem(Problem, abstract=True):
    """Base for errors raised by webapi's business layer."""

    status = 409


class YagOpProblem(BizProblem):
    """webapi failed to perform the requested operation."""

    title = "webapi operational error"


class YagSvcProblem(BizProblem):
    """The yagsvc call failed."""

    title = "yagsvc error"


def init_app(app: FastAPI) -> None:
    """Inits RFC 9457 error handlers: every error answers with application/problem+json.

    `strip_debug=True` keeps 500 bodies generic and redacts the offending input on 422s.
    """
    add_problem_handlers(app, strip_debug=True)
    app.include_router(get_problem_docs_router(), prefix=PROBLEM_DOCS_PREFIX)

    # the library's handlers don't log, so wrap the ones webapi logs from
    handlers = make_handlers(strip_debug=True, instance_from_request=True)

    @app.exception_handler(Exception)
    async def handle_exception(request: Request, e: Exception) -> Response:
        log.exception(e)
        return await handlers[Exception](request, e)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, e: RequestValidationError) -> Response:
        log.error(e.errors())
        return await handlers[RequestValidationError](request, e)

    @app.exception_handler(Problem)
    async def handle_problem(request: Request, e: Problem) -> Response:
        log.error(str(e))
        return await handlers[Problem](request, e)
