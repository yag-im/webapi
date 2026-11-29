from webapi.services import yagsvc
from webapi.services.dto.cluster_status import ClusterStatusResponseDTO


def cluster_status() -> ClusterStatusResponseDTO:
    return yagsvc.get_cluster_status()
