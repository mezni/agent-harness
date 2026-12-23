from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Tâches")

TASKS: list[dict] = [{"id": 1, "title": "Préparer la démo", "done": False}]


class NewTask(BaseModel):
    title: str


@app.get("/tasks")
def list_tasks() -> list[dict]:
    return TASKS


@app.post("/tasks", status_code=201)
def create_task(task: NewTask) -> dict:
    item = {"id": len(TASKS) + 1, "title": task.title, "done": False}
    TASKS.append(item)
    return item
