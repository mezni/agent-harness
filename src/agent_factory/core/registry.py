"""Charge et valide les agents déclarés en YAML."""
import yaml
from pydantic import BaseModel, ConfigDict

from agent_factory import config


class Agent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    version: str
    description: str
    instructions: str
    standards: str


def list_agents() -> list[Agent]:
    agents = []
    for path in sorted((config.DEFINITIONS / "agents").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for key in ("instructions", "standards"):
            data[key] = (config.DEFINITIONS / data[key]).read_text(encoding="utf-8")
        agents.append(Agent(**data))
    return agents


def get_agent(name: str) -> Agent:
    for agent in list_agents():
        if agent.name == name:
            return agent
    raise KeyError(f"Agent inconnu : {name}")
