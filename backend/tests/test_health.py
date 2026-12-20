from fastapi.testclient import TestClient

from agent_harness.main import create_application


def test_liveness_endpoint() -> None:
    application = create_application()

    with TestClient(application) as client:
        response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_readiness_endpoint() -> None:
    application = create_application()

    with TestClient(application) as client:
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
