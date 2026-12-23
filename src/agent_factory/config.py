import os
from pathlib import Path

ROOT = Path(os.getenv("APP_ROOT") or Path(__file__).resolve().parents[2])
DEFINITIONS = ROOT / "definitions"
WEB = ROOT / "web"
REPO = Path(os.getenv("DEMO_REPO") or ROOT / "demo-repo")
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{ROOT / 'agent_factory.db'}"
# Vide : le travail est exécuté dans l'API, sans RabbitMQ.
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "")
LLM_PROVIDER = os.getenv("LLM_PROVIDER") or "mock"
