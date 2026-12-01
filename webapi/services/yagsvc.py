import functools
import typing as t
from http import HTTPStatus

from webapi.biz.errors import YagSvcProblem
from webapi.dto.account import (
    GetUserResponseDTO,
    PatchUserRequestDTO,
    UpdateUserRequestDTO,
)
from webapi.dto.app import SearchAppsRequestDTO
from webapi.services.clients.yagsvc.yagsvc_client import Client
from webapi.services.clients.yagsvc.yagsvc_client import models as yagsvc_models
from webapi.services.clients.yagsvc.yagsvc_client.api.account import (
    get_user as _get_user,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.account import (
    oauth_sign_in as _oauth_sign_in,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.account import (
    patch_user as _patch_user,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.account import (
    replace_user as _replace_user,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.app import (
    get_app_release as _get_app_release,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.app import (
    search_apps as _search_apps,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.app import (
    search_apps_acl as _search_apps_acl,
)
from webapi.services.clients.yagsvc.yagsvc_client.api.jukebox import (
    get_cluster_status as _get_cluster_status,
)
from webapi.services.dto.appsvc import (
    GetAppReleaseResponseDTO,
    SearchAppsAclRequestDTO,
    SearchAppsAclResponseDTO,
    SearchAppsResponseDTO,
)
from webapi.services.dto.cluster_status import ClusterStatusResponseDTO
from webapi.services.helpers import (
    CLIENT_TIMEOUT,
    parsed_or_raise,
    raise_for_status,
)
from webapi.settings import get_settings


@functools.cache
def _client() -> Client:
    return Client(base_url=get_settings().yagsvc_url, timeout=CLIENT_TIMEOUT)


def get_user(user_id: int) -> GetUserResponseDTO:
    resp = _get_user.sync_detailed(user_id=user_id, client=_client())
    user = parsed_or_raise(resp, yagsvc_models.UserRead, YagSvcProblem)
    return GetUserResponseDTO.model_validate(user.to_dict())


def find_user(user_id: int) -> t.Optional[GetUserResponseDTO]:
    """Same as `get_user`, but returns None if the user doesn't exist."""
    resp = _get_user.sync_detailed(user_id=user_id, client=_client())
    if resp.status_code == HTTPStatus.NOT_FOUND:
        return None
    user = parsed_or_raise(resp, yagsvc_models.UserRead, YagSvcProblem)
    return GetUserResponseDTO.model_validate(user.to_dict())


def oauth_sign_in(
    provider: str,
    provider_user_id: str,
    token: dict[str, t.Any],
    email: t.Optional[str],
    name: t.Optional[str],
) -> GetUserResponseDTO:
    """Returns the user bound to the provider account; yagsvc creates both the binding and the user if missing."""
    body = yagsvc_models.OAuthSignIn(
        provider=provider,
        provider_user_id=provider_user_id,
        token=yagsvc_models.OAuthSignInToken.from_dict(token),
        email=email,
        name=name,
    )
    resp = _oauth_sign_in.sync_detailed(client=_client(), body=body)
    user = parsed_or_raise(resp, yagsvc_models.UserRead, YagSvcProblem)
    return GetUserResponseDTO.model_validate(user.to_dict())


def update_user(user_id: int, user: UpdateUserRequestDTO) -> None:
    body = yagsvc_models.UserUpdate.from_dict(user.model_dump(mode="json", exclude={"id"}))
    raise_for_status(_replace_user.sync_detailed(user_id=user_id, client=_client(), body=body), YagSvcProblem)


def patch_user(user_id: int, user: PatchUserRequestDTO) -> None:
    body = yagsvc_models.UserPatch.from_dict(user.model_dump(mode="json", exclude_unset=True))
    raise_for_status(_patch_user.sync_detailed(user_id=user_id, client=_client(), body=body), YagSvcProblem)


def search_apps_acl(req: SearchAppsAclRequestDTO) -> SearchAppsAclResponseDTO:
    # yagsvc has no kids_mode filter
    body = yagsvc_models.SearchAppsAclRequestDTO(app_name=req.app_name, publisher_name=req.company_name)
    resp = _search_apps_acl.sync_detailed(client=_client(), body=body)
    acl = parsed_or_raise(resp, yagsvc_models.SearchAppsAclResponseDTO, YagSvcProblem)
    return SearchAppsAclResponseDTO.model_validate(acl.to_dict())


def search_apps(req: SearchAppsRequestDTO, user_id: t.Optional[int]) -> SearchAppsResponseDTO:
    # MyStuffType is sent by member name (e.g. FAVORITES), as expected by yagsvc
    body = yagsvc_models.SearchAppsRequestDTO.from_dict({**req.model_dump(mode="json"), "user_id": user_id})
    resp = _search_apps.sync_detailed(client=_client(), body=body)
    apps = parsed_or_raise(resp, yagsvc_models.SearchAppsResponseDTO, YagSvcProblem)
    return SearchAppsResponseDTO.model_validate(apps.to_dict())


def get_app_release(app_release_uuid: str) -> GetAppReleaseResponseDTO:
    resp = _get_app_release.sync_detailed(app_release_uuid=app_release_uuid, client=_client())
    app_release = parsed_or_raise(resp, yagsvc_models.AppReleaseDetails, YagSvcProblem)
    return GetAppReleaseResponseDTO.model_validate(app_release.to_dict())


def get_cluster_status() -> ClusterStatusResponseDTO:
    resp = _get_cluster_status.sync_detailed(client=_client())
    status = parsed_or_raise(resp, yagsvc_models.ClusterUsageResponseDTO, YagSvcProblem)
    return ClusterStatusResponseDTO.model_validate(status.to_dict())
