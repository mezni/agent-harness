"""États et stockage des tâches."""
import time
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, MetaData, String, Table, Text, create_engine, insert, select, update
from sqlalchemy.exc import DBAPIError

from agent_factory import config

QUEUED, RUNNING, WAITING = "en_attente", "en_cours", "attente_validation"
DONE, FAILED, CANCELLED = "reussie", "echouee", "annulee"

metadata = MetaData()
tasks = Table(
    "tasks", metadata,
    Column("id", String(36), primary_key=True),
    Column("created_at", String(40)),
    Column("source", String(20)),
    Column("agent", String(80)),
    Column("agent_version", String(20)),
    Column("request", Text),
    Column("status", String(30)),
    Column("plan", Text, default=""),
    Column("diff", Text, default=""),
    Column("result", Text, default=""),
    Column("tokens", Integer, default=0),
)
engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)


def init() -> None:
    try:
        metadata.create_all(engine)
    except DBAPIError:
        time.sleep(1)  # un autre service crée la table en même temps
        metadata.create_all(engine)


def create(agent, request: str, source: str, status: str = QUEUED, result: str = "") -> str:
    task_id = str(uuid.uuid4())
    with engine.begin() as db:
        db.execute(insert(tasks).values(
            id=task_id, created_at=datetime.now(timezone.utc).isoformat(), source=source,
            agent=agent.name, agent_version=agent.version, request=request,
            status=status, result=result,
        ))
    return task_id


def get(task_id: str) -> dict | None:
    with engine.connect() as db:
        row = db.execute(select(tasks).where(tasks.c.id == task_id)).mappings().first()
    return dict(row) if row else None


def recent(limit: int = 20) -> list[dict]:
    with engine.connect() as db:
        query = select(tasks).order_by(tasks.c.created_at.desc()).limit(limit)
        return [dict(r) for r in db.execute(query).mappings()]


def transition(task_id: str, expected: str, **values) -> bool:
    """Modifie la tâche seulement si elle est dans l'état attendu (évite les doublons)."""
    with engine.begin() as db:
        result = db.execute(
            update(tasks).where(tasks.c.id == task_id, tasks.c.status == expected).values(**values)
        )
    return result.rowcount == 1
