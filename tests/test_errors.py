import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from fastapi_rfc9457.server import problems

from webapi.biz import errors

PROBLEM_MEDIA_TYPE = "application/problem+json"


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    errors.init_app(app)

    @app.get("/biz", responses=problems(errors.YagSvcProblem))
    def biz() -> None:
        raise errors.YagSvcProblem(detail="yagsvc is down")

    @app.get("/http")
    def http() -> None:
        raise HTTPException(401)

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("sensitive internals")

    @app.get("/echo/{n}")
    def echo(n: int) -> int:
        return n

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.unit
class TestErrors:
    def test_biz_problem(self, client):
        resp = client.get("/biz")
        assert resp.status_code == 409
        assert resp.headers["content-type"] == PROBLEM_MEDIA_TYPE
        body = resp.json()
        assert body["type"] == f"{errors.PROBLEM_DOCS_PREFIX}/yag-svc"
        assert body["title"] == "yagsvc error"
        assert body["status"] == 409
        assert body["detail"] == "yagsvc is down"
        assert body["instance"] == "/biz"

    def test_http_exception(self, client):
        resp = client.get("/http")
        assert resp.status_code == 401
        assert resp.headers["content-type"] == PROBLEM_MEDIA_TYPE
        assert resp.json()["status"] == 401

    def test_unhandled_exception_is_redacted(self, client):
        resp = client.get("/boom")
        assert resp.status_code == 500
        assert resp.headers["content-type"] == PROBLEM_MEDIA_TYPE
        assert "sensitive internals" not in resp.text

    def test_request_validation(self, client):
        resp = client.get("/echo/not-a-number")
        assert resp.status_code == 422
        assert resp.headers["content-type"] == PROBLEM_MEDIA_TYPE
        assert resp.json()["errors"]

    def test_problem_type_is_dereferenceable(self, client):
        resp = client.get(f"{errors.PROBLEM_DOCS_PREFIX}/yag-svc")
        assert resp.status_code == 200
