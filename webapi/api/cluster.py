from fastapi import APIRouter
from fastapi_rfc9457.server import problems

import webapi.biz.cluster as biz_cluster
from webapi.biz.errors import YagSvcProblem
from webapi.services.dto.cluster_status import ClusterStatusResponseDTO

bp = APIRouter(tags=["cluster_status"])


@bp.get("/api/status", summary="Get cluster status by region.", responses=problems(YagSvcProblem))
def status() -> ClusterStatusResponseDTO:
    return biz_cluster.cluster_status()
