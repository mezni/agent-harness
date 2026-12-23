"""Accès au modèle : simulé, Ollama ou Azure OpenAI."""
import os

import httpx

from agent_factory import config

MOCK_PLAN = """[Réponse simulée, identique quelle que soit la demande]
1. Ajouter la route GET /tasks/export dans app/main.py.
2. Générer le CSV avec le module standard csv.
3. Ajouter un test dans tests/test_tasks.py."""

MOCK_DIFF = """--- a/app/main.py
+++ b/app/main.py
@@ -1,4 +1,7 @@
-from fastapi import FastAPI
+import csv
+import io
+
+from fastapi import FastAPI, Response
 from pydantic import BaseModel
 
 app = FastAPI(title="Tâches")
@@ -20,3 +23,12 @@
     item = {"id": len(TASKS) + 1, "title": task.title, "done": False}
     TASKS.append(item)
     return item
+
+
+@app.get("/tasks/export")
+def export_tasks() -> Response:
+    buffer = io.StringIO()
+    writer = csv.DictWriter(buffer, fieldnames=["id", "title", "done"])
+    writer.writeheader()
+    writer.writerows(TASKS)
+    return Response(buffer.getvalue(), media_type="text/csv")
--- a/tests/test_tasks.py
+++ b/tests/test_tasks.py
@@ -7,3 +7,9 @@
 
 def test_list_tasks():
     assert client.get("/tasks").status_code == 200
+
+
+def test_export_tasks():
+    response = client.get("/tasks/export")
+    assert response.status_code == 200
+    assert response.text.startswith("id,title,done")
"""


def complete(system: str, user: str, step: str) -> tuple[str, int]:
    """Retourne (texte, nombre de jetons). `step` vaut "plan" ou "diff"."""
    provider = config.LLM_PROVIDER
    if provider == "mock":
        return (MOCK_PLAN if step == "plan" else MOCK_DIFF), 0

    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if provider == "ollama":
        response = httpx.post(
            f"{os.environ['OLLAMA_URL']}/api/chat",
            json={"model": os.environ["OLLAMA_MODEL"], "messages": messages, "stream": False},
            timeout=300,
        )
        response.raise_for_status()
        data = response.json()
        tokens = data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
        return data["message"]["content"], tokens

    if provider == "azure":
        response = httpx.post(
            f"{os.environ['AZURE_OPENAI_ENDPOINT'].rstrip('/')}/openai/v1/chat/completions",
            headers={"api-key": os.environ["AZURE_OPENAI_API_KEY"]},
            json={"model": os.environ["AZURE_OPENAI_DEPLOYMENT"], "messages": messages},
            timeout=300,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"], data["usage"]["total_tokens"]

    raise ValueError(f"LLM_PROVIDER inconnu : {provider}")
