"""Génère le plan, puis le diff après validation."""
import logging

from agent_factory import config
from agent_factory.adapters import llm, queue
from agent_factory.core import registry, tasks

SOURCES = ("app/main.py", "tests/test_tasks.py")


def repo_context() -> str:
    return "\n\n".join(
        f"### {name}\n{(config.REPO / name).read_text(encoding='utf-8')}" for name in SOURCES
    )


def process(task_id: str) -> None:
    if not tasks.transition(task_id, tasks.QUEUED, status=tasks.RUNNING):
        return  # déjà traitée ou inconnue
    task = tasks.get(task_id)
    try:
        agent = registry.get_agent(task["agent"])
        system = f"{agent.instructions}\n\n{agent.standards}"
        step = "diff" if task["plan"] else "plan"
        ask = (
            f"Plan validé :\n{task['plan']}\nRéponds avec un diff unifié uniquement."
            if step == "diff" else "Propose un plan court. N'écris pas encore de code."
        )
        prompt = f"Demande : {task['request']}\n\n{ask}\n\n{repo_context()}"
        text, tokens = llm.complete(system, prompt, step)
        tasks.transition(
            task_id, tasks.RUNNING,
            status=tasks.DONE if step == "diff" else tasks.WAITING,
            tokens=task["tokens"] + tokens, **{step: text},
        )
    except Exception as error:
        logging.exception("Tâche %s en échec", task_id)
        tasks.transition(task_id, tasks.RUNNING, status=tasks.FAILED,
                         result=f"Erreur : {type(error).__name__} (voir les journaux)")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    tasks.init()
    queue.consume(process)


if __name__ == "__main__":
    main()
