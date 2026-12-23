import os
import tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["RABBITMQ_URL"] = ""
os.environ["LLM_PROVIDER"] = "mock"

from fastapi.testclient import TestClient  # noqa: E402

from agent_factory.api.main import app  # noqa: E402
from agent_factory.core import registry  # noqa: E402


def test_dev_agent_is_loaded():
    assert registry.get_agent("dev-agent").version == "1.0.0"


def test_plan_then_approval_then_diff():
    with TestClient(app) as client:
        task_id = client.post("/api/tasks", json={"request": "Export CSV"}).json()["task_id"]
        assert client.get(f"/api/tasks/{task_id}").json()["status"] == "attente_validation"
        assert client.post(f"/api/tasks/{task_id}/approve").status_code == 202
        task = client.get(f"/api/tasks/{task_id}").json()
        assert task["status"] == "reussie" and task["diff"]
        assert client.post(f"/api/tasks/{task_id}/approve").status_code == 409
