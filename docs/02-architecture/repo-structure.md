# Repo Structure — Target Monorepo (`repo-structure.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/repo-structure.md` |
| **Status** | Target structure (MVP / V2 / V3 markers indicate delivery phase) |
| **Note** | Slice 1 implements the MVP-marked subset; naming may converge as services are scaffolded (e.g. sandbox supervisor responsibilities may be split across `services/sandbox/` and control-plane attestation endpoints). |

## Target Tree

```text
agent-harness/
├── .github/
│   └── workflows/
│       ├── ci.yml                         # [MVP] uv/pytest, AgentSpec, pnpm/Vitest, SAST
│       ├── eval-gate.yml                  # [MVP] évaluations bloquantes avant publication d'un agent
│       └── security-adversarial.yml       # [MVP] SoD, TOCTOU, cross-tenant, SSRF, prompt-injection, WORM
│
├── packages/                              # Contrats partagés entre services (pas de duplication)
│   └── contracts/                         # [MVP] Pydantic / schémas partagés
│       ├── pyproject.toml
│       ├── agent_spec.py                  # Schéma AgentSpec (Git = source versions, opt-in modèles)
│       ├── messages.py                    # Enveloppes Service Bus, idempotence, trace ticket -> PR
│       ├── digests.py                     # Calcul/validation SHA-256 & base_commit_sha
│       ├── approvals.py                   # [MVP] États approbation (pending, approved, rejected, expired, cancelled)
│       └── audit_events.py                # Types d'événements d'audit (MCP -> control-plane)
│
├── services/                              # Architecture cible en 5 services séparés
│   ├── control-plane/                     # [MVP] Python / FastAPI (uv) — Autorité & audit WORM unique
│   │   ├── pyproject.toml
│   │   ├── main.py                        # FastAPI + OpenTelemetry + healthchecks
│   │   ├── shared/
│   │   │   ├── outbox.py                  # [MVP] Écriture transactionnelle outbox_events
│   │   │   ├── queue_relay.py             # [MVP] Dispatch Azure Service Bus (idempotence, DLQ)
│   │   │   ├── db.py                      # Session SQLAlchemy / pool PostgreSQL
│   │   │   └── errors.py                  # Codes PEP standards (401/403/409/429)
│   │   ├── auth/
│   │   │   ├── entra_oidc.py              # [MVP] Claims Entra ID serveur (tenant, team, roles)
│   │   │   ├── secrets_vault.py           # [MVP] Azure Key Vault + jetons éphémères par exécution
│   │   │   └── spiffe_mtls.py             # [V2] Identité inter-services SPIFFE/mTLS
│   │   ├── pap/
│   │   │   ├── compiler.py                # [MVP] AgentSpec YAML (Git) -> validation contrat
│   │   │   └── validators.py              # [MVP] Default Deny, SoD, branch_only, opt-in modèles
│   │   ├── pdp/
│   │   │   └── engine.py                  # [MVP] ALLOW/DENY + SoD + egress + résidence données
│   │   ├── pep/
│   │   │   ├── middleware.py              # [MVP] Garde HTTP FastAPI
│   │   │   └── idempotency.py             # [MVP] Clés d'idempotence
│   │   ├── cas/
│   │   │   └── locks.py                   # [MVP] SHA-256, base_commit_sha, STALE_DIGEST (409)
│   │   ├── guardrails/                    # [MVP] Défense amont (critique assurance)
│   │   │   ├── pii_guard.py               # [MVP] Masquage PII fail-closed avant toute sortie/cloud
│   │   │   └── prompt_injection.py        # [MVP] Détection/isolation injection de prompt + provenance
│   │   ├── knowledge/                     # [MVP socle / V2 connecteurs] Connaissances & traçabilité
│   │   │   ├── retriever.py               # [MVP] Filtrage tenant/team/ACL + fraîcheur
│   │   │   ├── provenance.py              # [MVP] Source, version, propriétaire, date d'indexation
│   │   │   └── connectors/                # [V2] Jira, Azure Boards, SharePoint
│   │   ├── worm/
│   │   │   ├── writer.py                  # [MVP] Seul écrivain/chaîneur WORM (prev_hash -> entry_hash)
│   │   │   ├── ingest.py                  # [MVP] Réception événements d'audit (dont mcp-gateway)
│   │   │   ├── blob_store.py              # [MVP] Persistance Azure Blob Storage immuable
│   │   │   └── siem_reconciler.py         # [V2] Réconciliation worm_seq <-> SIEM
│   │   ├── modules/
│   │   │   ├── executions/                # [MVP] Module cœur (SSE + lignage ticket -> run -> PR)
│   │   │   │   ├── router.py              # HTTP + SSE (/events) + soumission VS Code Copilot
│   │   │   │   ├── service.py             # Logique métier + corrélation source_ref (ticket/demande)
│   │   │   │   ├── schemas.py             # DTOs Pydantic
│   │   │   │   ├── models.py              # Entités ORM (source_ref, pr_url, etc.)
│   │   │   │   ├── repo.py                # Accès DB privé au module
│   │   │   │   └── events.py              # Flux SSE (Last-Event-ID, reconnexion)
│   │   │   ├── approvals/                 # [MVP] Cycle complet (notif, expiration, annulation, motif refus)
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py             # SoD, CAS, TTL expiration, cancel, rejection_reason
│   │   │   │   ├── notifications.py       # Dispatch notifications (Service Bus / webhook / mail)
│   │   │   │   ├── expiry_worker.py       # Expiration automatique des demandes échues
│   │   │   │   ├── schemas.py
│   │   │   │   ├── models.py
│   │   │   │   └── repo.py
│   │   │   ├── registry/                  # [MVP] Statut & arrêt d'urgence (versions depuis Git)
│   │   │   │   ├── router.py              # GET /agents, POST /agents/{id}/kill-switch
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── models.py
│   │   │   │   └── repo.py
│   │   │   ├── teams_governance/          # [MVP socle / V2 multi-équipes] Équipes, rétention & résidence
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py
│   │   │   │   ├── schemas.py
│   │   │   │   ├── models.py
│   │   │   │   └── repo.py
│   │   │   ├── policies/                  # [V2] Gestion politiques portail (historique & simulation)
│   │   │   │   ├── router.py
│   │   │   │   ├── simulator.py
│   │   │   │   └── versions.py
│   │   │   ├── finops/                    # [MVP limite simple / V2 budgets complets]
│   │   │   │   ├── router.py
│   │   │   │   ├── service.py             # MVP: plafond simple -> BUDGET_EXCEEDED (zéro repli)
│   │   │   │   ├── schemas.py
│   │   │   │   ├── models.py
│   │   │   │   └── repo.py
│   │   │   ├── bi_analytics/              # [V2] Parcours BI (SQL RO, Power BI / Fabric, qualité)
│   │   │   │   ├── router.py
│   │   │   │   ├── sql_readonly.py
│   │   │   │   └── fabric_powerbi.py
│   │   │   ├── metrics/                   # [V2] Valeur (adoption, délai, taux refus, défauts)
│   │   │   │   └── kpis.py
│   │   │   └── audit/                     # [MVP] Exports & vérification de chaîne WORM
│   │   │       ├── router.py
│   │   │       ├── service.py
│   │   │       └── schemas.py
│   │   └── tests/
│   │       ├── unit/
│   │       ├── integration/
│   │       └── security/                  # SoD, TOCTOU, cross-tenant, PII, prompt-injection, TTL/refus
│   │
│   ├── worker/                            # [MVP] Orchestration asynchrone (Azure Service Bus)
│   │   ├── pyproject.toml
│   │   ├── consumer.py                    # Consommateur Service Bus + DLQ + jeton éphémère
│   │   ├── orchestration/
│   │   │   ├── copilot_runner.py          # [MVP] Exécution linéaire (Copilot SDK seul)
│   │   │   └── ms_agent_adapter.py        # [V3] Adaptateur additionnel
│   │   ├── model_providers/               # Moteur remplaçable (zéro repli auto sur budget)
│   │   │   ├── base.py                    # [MVP] Interface unifiée
│   │   │   ├── copilot_sdk.py             # [MVP] Adaptateur unique par défaut
│   │   │   ├── ollama.py                  # [Optionnel] Uniquement si autorisé par le client
│   │   │   └── azure_openai.py            # [Optionnel] Uniquement si autorisé par le client
│   │   └── tests/
│   │       ├── unit/
│   │       └── integration/
│   │
│   ├── sandbox/                           # [MVP] Exécution isolée (réseau coupé, quotas CPU/RAM)
│   │   ├── pyproject.toml
│   │   ├── runner.py                      # [MVP] pytest / linters / SAST
│   │   ├── e2e_browser.py                 # [V2] Playwright
│   │   └── tests/
│   │       ├── unit/
│   │       └── integration/
│   │
│   ├── mcp-gateway/                       # [MVP] Passerelle MCP durcie (émet vers control-plane)
│   │   ├── pyproject.toml
│   │   ├── proxy.py                       # Allowlist + anti-SSRF + garde injection + envoi WORM
│   │   └── tests/
│   │       ├── unit/
│   │       └── security/                  # SSRF, allowlist bypass, prompt-injection
│   │
│   └── publisher/                         # [MVP] Publication Git + création Pull Request GitHub
│       ├── pyproject.toml
│       ├── verify.py                      # [MVP] Revérification approbation active + digest CAS
│       ├── git_publisher.py               # [MVP] Push agent/<slice>-<run_id>-<short_sha> (jamais main)
│       ├── github_pr.py                   # [MVP] Création PR GitHub (métadonnées SHA-256, ticket, SoD)
│       └── tests/
│           ├── unit/
│           └── security/                  # TOCTOU, refus main/force-push, échec PR si non approuvé
│
├── evals/                                 # [MVP] Évaluations bloquantes de publication d'agent
│   ├── datasets/                          # Jeux de référence + provenance RAG + cas injection
│   ├── feedback/                          # [V2] Retours utilisateurs vers jeux d'évaluation
│   └── runner.py                          # Score & porte bloquante CI avant activation
│
├── specs/                                 # Source de vérité GitOps
│   ├── agents/                            # AgentSpec YAML (versions, owners, opt-in modèles)
│   ├── workflows/                         # [V2] Workflows enchaînés (func -> arch -> dev -> UAT)
│   └── retention-residency/               # [MVP] Politiques de rétention et résidence Azure
│
├── migrations/                            # SQL / Alembic (executions, approvals, cas_locks, outbox_events, agent_registry, teams, worm_events)
│
├── frontend/                              # [MVP] React / TS / Vite / Tailwind / shadcn/ui (pnpm)
│   ├── src/apps/
│   │   ├── user/                          # Runs, SSE live, lignage ticket -> PR, provenance, [V2] retour
│   │   └── admin/                         # Registre/kill switch, approbations (motif/expire/cancel), WORM, [V2] politiques/BI/KPIs
│   └── tests/                             # Vitest (MVP) + Playwright (V2)
│
├── extensions/
│   └── vscode/                            # [MVP] Mode Copilot VS Code (soumission explicite + lien PR)
│
├── deploy/
│   ├── local-dev/                         # Dev/tests locaux uniquement (JAMAIS pour la prod)
│   └── azure/                             # Cible unique : Blob immuable, Service Bus, Key Vault
│       ├── infra/                         # [MVP] IaC : VNet, PostgreSQL, Blob WORM, Service Bus, Key Vault
│       ├── ha-drp/                        # [Pré-prod / V2] HA multi-AZ, sauvegarde, restauration, RPO/RTO
│       └── observability/                 # [MVP socle / V2 SIEM] OpenTelemetry, métriques, alertes
│
├── docs/                                  # Documentation marquée [MVP] / [V2] / [V3]
│   ├── README.md
│   ├── 01-vision-and-product/
│   ├── 02-architecture/
│   ├── 03-security-and-governance/
│   ├── 04-specs-and-workflows/
│   ├── 05-guides/
│   ├── 06-operations-and-runbooks/
│   └── 07-client-delivery/
│
└── Makefile                               # Commandes uv, pnpm, evals, tests et validation IaC
```

## Notes

- **`[MVP]` / `[V2]` / `[V3]`** markers indicate the intended delivery phase.
- **`control-plane` is the sole WORM writer**; other services emit audit events but do not write immutable audit storage directly.
- **`publisher` never pushes to `main`** and only publishes approved `agent/*` branches/PRs bound to `published_commit_sha`.
- **`deploy/local-dev/` is non-production only** (synthetic data, no production secrets). 
- The tree is a target; the authoritative Slice 1 invariants remain in `CONSTITUTION.md` and the architecture/security docs.