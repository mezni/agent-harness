# Agent Harness — Acceptance Matrix (`acceptance-matrix.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/04-specs-and-workflows/acceptance-matrix.md` |
| **Scope** | Week 1 `Copilot SDK` Spike, Slice 1 (`app` team, `agent-dev-patch`, synthetic data only), security invariants, API contract gates, Phase 2 production readiness |
| **Use** | Build/test gate checklist; map each row to automated tests and evidence artifacts |

```text
================================================================================
AGENT HARNESS — ACCEPTANCE MATRIX (SLICE 1 + PHASE 2 GATES)
================================================================================

ID       Category              Requirement / Scenario                       Verification Method          Expected Result / Gate
-------  --------------------  -----------------------------------------  ---------------------------  ------------------------------------------------
ACC-01   Spike (SPK-01)        Synthetic PII in model prompt egress       pytest / spike harness       Redacted to [REDACTED_*] before model call
ACC-02   Spike (SPK-02)        Prompt injection inside tool result         pytest / spike harness       Blocked before re-injection (PROMPT_INJECTION_DETECTED)
ACC-03   Spike (SPK-03)        Native shell / local exec on worker        pytest / spike harness       Disabled or redirected to sandbox supervisor
ACC-04   Spike (SPK-04)        Exception raised inside guardrail hook       pytest / spike harness       Fail-closed halt (GUARDRAIL_FAIL_CLOSED), 0 calls
ACC-05   Spike (SPK-05)        Consecutive runs with distinct run_id      pytest / spike harness       Zero context, marker, or trace bleed
ACC-06   Identity & Auth       Entra ID OIDC JWT claim derivation         API auth tests               tenant_id, team, requester_id from JWT; headers ignored
ACC-07   Tenant Isolation      Cross-tenant GET/POST on run_id            tests/security/              404 RUN_NOT_FOUND; zero cross-tenant leakage
ACC-08   Kill Switch           Disable (tenant_id, agent_name)            Run + publish smoke test     Blocked in < 1 min without ACA redeploy
ACC-09   Sandbox Attestation   External supervisor -> control-plane       Integration test             Direct attestation accepted; worker bypass verified
ACC-10   Canonical Digest      Key-order & mutation test on bundle_sha256  Unit test (contracts)        Identical SHA-256 on reorder; distinct on mutation
ACC-11   SoD Enforcement       Self-approval (approver_id == requester)   API + DB constraint test     403 SOD_VIOLATION + DB chk_approvals_sod
ACC-12   Anti-TOCTOU (CAS)     Stale or mutated bundle_sha256             API + publisher test         409 STALE_DIGEST + STALE_DIGEST audit event
ACC-13   PR Integrity Gate     GitHub App required check on PR HEAD       Webhook / API test           PASS iff HEAD == published_commit_sha; no admin bypass
ACC-14   Secret Management     GitHub App private key storage             Config / IAM audit           Stored in Azure Key Vault; short-lived tokens
ACC-15   Pre-IDE Boundary      vscode_submit without patch payload        API validation test          400 INVALID_REQUEST; pre-IDE gap documented
ACC-16   Observability         Trace propagation across 5 services        OTel / log inspection        Single trace_id & run_id; zero raw prompts/secrets
ACC-17   Phase 2: WORM Audit   Single-writer immutable audit archival     Staging verification         Azure Immutable Blob WORM active before prod data
ACC-18   Phase 2: FinOps Cap   Run/team budget cap exceeded               Cost gate test               429 BUDGET_EXCEEDED; zero automatic fallback
ACC-19   Phase 2: Compliance   Law 25 / PIPEDA / OSFI / AMF + residency   Sign-off checklist           Written approval + Copilot residency accepted

EXIT GATES:
- Pre-Slice 1: ACC-01..ACC-05 must yield GO or CONDITIONAL_GO_MCP_GATEWAY.
- Slice 1 Demo: ACC-06..ACC-16 green on synthetic data only.
- Phase 2 Prod: ACC-17..ACC-19 green before BI team or non-synthetic data.
================================================================================
```
