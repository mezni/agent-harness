# Démarrer Agent Factory

## Prérequis
- Docker avec Docker Compose (version récente).
- VS Code avec GitHub Copilot ; MCP autorisé par votre organisation.
- Python 3.11 ou plus, pour les tests du dépôt de démonstration.

## 1. Lancer la plateforme
Depuis la racine du projet :

    docker compose -f deploy/docker-compose.yml up --build

| Service | Adresse |
|---|---|
| Web app | http://localhost:8000 |
| Serveur MCP | http://localhost:8001/mcp |
| Console RabbitMQ (factory / factory) | http://localhost:15672 |

## 2. Démo par la web app
1. Envoyez la demande proposée.
2. Lisez le plan, puis **Valider le plan**.
3. Lisez le diff. Il n'est pas appliqué au code.

Par défaut le LLM est **simulé** : la réponse est toujours l'export CSV.

## 3. Démo par VS Code
1. Ouvrez le dossier `demo-repo` seul (`code demo-repo`).
2. Créez l'environnement : `python -m venv .venv`, activez-le, puis `pip install -r requirements.txt`.
3. Ouvrez `.vscode/mcp.json` et cliquez sur **Start**. Acceptez la confiance au serveur.
4. Dans Copilot Chat, choisissez l'agent **dev-agent**.
5. Demandez : « Ajoute un endpoint GET /tasks/export qui exporte les tâches en CSV, avec ses tests. »
6. Vérifiez avec `pytest`, puis regardez l'historique dans la web app.

## 4. Utiliser un vrai modèle (web app)
Copiez `.env.example` en `.env`, renseignez `LLM_PROVIDER` et ses variables, puis relancez.
Avec `azure`, le code de `demo-repo` est envoyé à votre ressource Azure OpenAI.

## 5. Modifier l'agent
Éditez `definitions/`, changez la version, puis reconstruisez avec `up --build`.

## Sans Docker (web app seule)

    python -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"
    pytest
    uvicorn agent_factory.api.main:app

Sous Windows, activez avec `.venv\Scripts\activate`. Sans RabbitMQ, les tâches s'exécutent dans l'API.

## Dépannage
| Symptôme | À vérifier |
|---|---|
| Agent ou outils absents dans VS Code | Dossier ouvert, serveur MCP démarré, politique Copilot |
| Tâche bloquée « en_attente » | `docker compose -f deploy/docker-compose.yml logs worker` |
| Port déjà utilisé | 8000, 8001 ou 15672 |

## Limites de la démo
Aucune authentification, accès local seulement. Un seul agent, pas d'écriture dans Git, pas de reprise automatique des tâches interrompues.
