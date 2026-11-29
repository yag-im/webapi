import typing as t
from http import HTTPStatus

from fastapi import (
    APIRouter,
    Header,
    HTTPException,
    Response,
)
from fastapi_rfc9457.server import problems

from webapi.api.const import HTTP_HEADER_X_AUTH_UID
from webapi.biz.errors import YagSvcProblem
from webapi.dto.account import (
    GetUserResponseDTO,
    PatchUserRequestDTO,
    UpdateUserRequestDTO,
)
from webapi.services import yagsvc

bp = APIRouter(prefix="/api/accounts", tags=["account"])

# set by the gateway after a successful /auth/verify
AuthUid = t.Annotated[t.Optional[str], Header(alias=HTTP_HEADER_X_AUTH_UID)]

UNAUTHORIZED_RESPONSE: dict[int | str, dict[str, t.Any]] = {401: {"description": "Unauthorized user."}}
ACCOUNT_RESPONSES: dict[int | str, dict[str, t.Any]] = {**UNAUTHORIZED_RESPONSE, **problems(YagSvcProblem)}


def _require_uid(uid: t.Optional[str]) -> int:
    if not uid:
        raise HTTPException(HTTPStatus.UNAUTHORIZED)
    return int(uid)


@bp.get("/user", summary="Get user info.", responses=ACCOUNT_RESPONSES)
def get_user(x_auth_uid: AuthUid = None) -> GetUserResponseDTO:
    return yagsvc.get_user(_require_uid(x_auth_uid))


@bp.put(
    "/user",
    summary="Update user info.",
    response_description="User info was successfully updated.",
    responses=ACCOUNT_RESPONSES,
)
def update_user(user: UpdateUserRequestDTO, x_auth_uid: AuthUid = None) -> Response:
    yagsvc.update_user(_require_uid(x_auth_uid), user)
    return Response(status_code=HTTPStatus.OK)


@bp.patch(
    "/user",
    summary="Partially update user info.",
    response_description="User info was successfully updated.",
    responses=ACCOUNT_RESPONSES,
)
def patch_user(user: t.Optional[PatchUserRequestDTO] = None, x_auth_uid: AuthUid = None) -> Response:
    yagsvc.patch_user(_require_uid(x_auth_uid), user or PatchUserRequestDTO())
    return Response(status_code=HTTPStatus.OK)
