"""Simple smoke test for the service without DB init"""
from service import app
from service.common import status


def test_health_smoke():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.get_json()
    assert data["status"] == "OK"
