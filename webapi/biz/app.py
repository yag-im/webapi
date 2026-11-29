import typing as t

from webapi.dto.app import SearchAppsRequestDTO
from webapi.services import yagsvc
from webapi.services.dto.appsvc import (
    GetAppReleaseResponseDTO,
    SearchAppsAclRequestDTO,
    SearchAppsAclResponseDTO,
    SearchAppsResponseDTO,
)


def get_app_release(app_release_uuid: str) -> GetAppReleaseResponseDTO:
    return yagsvc.get_app_release(app_release_uuid)


def search_apps(req: SearchAppsRequestDTO, user_id: t.Optional[int]) -> SearchAppsResponseDTO:
    return yagsvc.search_apps(req, user_id)


def search_apps_acl(req: SearchAppsAclRequestDTO) -> SearchAppsAclResponseDTO:
    return yagsvc.search_apps_acl(req)
