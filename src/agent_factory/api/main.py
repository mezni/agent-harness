"""API REST et service de la web app."""
import logging
from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent_factory import config
from agent_factory.adapters import queue
from agent_factory.core import registry, tasks
from agent_factory.worker.main import process


@asynccontextmanager
async def lifespan(_: FastAPI):
    tasks.init()
    yield


app = FastAPI(title="Agent Factory", lifespan=lifespan)
# Démo sans authentification : accès local uniquement.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])


class TaskRequest(BaseModel):
    agent: str = "dev-agent"
    request: str = Field(min_length=3, max_length=4000)


def dispatch(task_id: str, background: BackgroundTasks) -> None:
    if not config.RABBITMQ_URL:
        background.add_task(process, task_id)
        return
    try:
        queue.publish(task_id)
    except Exception:
        logging.exception("Publication impossible")
        tasks.transition(task_id, tasks.QUEUED, status=tasks.FAILED, result="File indisponible")


def find(task_id: str) -> dict:
    task = tasks.get(task_id)
    if not task:
        raise HTTPException(404, "Tâche inconnue")
    return task


@app.get("/api/agents")
def agents():
    return [{"name": a.name, "version": a.version, "description": a.description}
            for a in registry.list_agents()]


@app.get("/api/tasks")
def history():
    return tasks.recent()


@app.post("/api/tasks", status_code=202)
def create_task(body: TaskRequest, background: BackgroundTasks):
    try:
        agent = registry.get_agent(body.agent)
    except KeyError:
        raise HTTPException(404, "Agent inconnu")
    task_id = tasks.create(agent, body.request, source="web")
    dispatch(task_id, background)
    return {"task_id": task_id}


@app.get("/api/tasks/{task_id}")
def read_task(task_id: str):
    return find(task_id)


@app.post("/api/tasks/{task_id}/approve", status_code=202)
def approve(task_id: str, background: BackgroundTasks):
    find(task_id)
    if not tasks.transition(task_id, tasks.WAITING, status=tasks.QUEUED):
        raise HTTPException(409, "La tâche n'attend pas de validation")
    dispatch(task_id, background)
    return {"task_id": task_id}


@app.post("/api/tasks/{task_id}/reject")
def reject(task_id: str):
    find(task_id)
    if not tasks.transition(task_id, tasks.WAITING, status=tasks.CANCELLED):
        raise HTTPException(409, "La tâche n'attend pas de validation")
    return {"task_id": task_id}


app.mount("/", StaticFiles(directory=config.WEB, html=True), name="web")
