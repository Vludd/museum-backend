from fastapi.testclient import TestClient
from app import app, state
from app.services import osc

def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_status_shape():
    original = state.devices_status
    state.devices_status = [{"deviceId": "x", "status": 1}]
    try:
        with TestClient(app) as client:
            assert client.get("/action/getStatus/").json() == {"data": [{"deviceId": "x", "status": 1}]}
    finally:
        state.devices_status = original

# def test_volume_validation():
#     with TestClient(app) as client:
#         response = client.post("/action/SetVolumeBigKino/", json={})
#         assert response.status_code == 422

# def test_route_catalog_reports_duplicate():
#     with TestClient(app) as client:
#         data = client.get("/api/routes").json()
#         assert data["totalHttpInNodes"] == 36
#         duplicate = [r for r in data["routes"] if r["path"] == "/action/PlayBalet/"]
#         assert duplicate[0]["duplicateNodes"] == 2

def test_versioned_openapi_schemas_only_include_their_routes():
    with TestClient(app) as client:
        v1 = client.get("/openapi/v1.json").json()["paths"]
        v2 = client.get("/openapi/v2.json").json()["paths"]

        assert "/api/v1/action/getStatus/" in v1
        assert "/api/v2/info" not in v1
        assert "/api/v2/info" in v2
        assert "/api/v1/action/getStatus/" not in v2

def test_versioned_swagger_pages_use_their_openapi_schema():
    with TestClient(app) as client:
        assert "/openapi/v1.json" in client.get("/docs/v1").text
        assert "/openapi/v2.json" in client.get("/docs/v2").text

def test_swagger_docs_can_select_versioned_schemas():
    with TestClient(app) as client:
        docs = client.get("/docs").text
        assert "/openapi/v1.json" in docs
        assert "/openapi/v2.json" in docs
        assert "urls.primaryName" in docs

# def test_osc_route_is_mockable(monkeypatch):
#     calls = []
#     monkeypatch.setattr(osc, "trigger", lambda *args: calls.append(args))
#     with TestClient(app) as client:
#         response = client.get("/action/PlayBigKino1/")
#         assert response.status_code == 200
#         assert calls[0][2] == "/composition/columns/1/connect"
