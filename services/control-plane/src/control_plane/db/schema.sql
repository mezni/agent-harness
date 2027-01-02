-- Agent Harness Slice 1 PostgreSQL Schema (Flexible Server)
-- Enforces tenant isolation, DB-level SoD, canonical bundle binding, and auditability.

CREATE TABLE IF NOT EXISTS runs (
    run_id               TEXT PRIMARY KEY,
    tenant_id            TEXT NOT NULL,
    team                 TEXT NOT NULL,
    ticket_ref           TEXT NOT NULL,
    requester_id         TEXT NOT NULL,
    mode                 TEXT NOT NULL CHECK (mode IN ('managed', 'vscode_submit')),
    agent_name           TEXT NOT NULL,
    agent_version        TEXT NOT NULL,
    repo                 TEXT NOT NULL,
    target_branch        TEXT NOT NULL,
    base_commit_sha      TEXT NOT NULL,
    status               TEXT NOT NULL,
    trace_id             TEXT NOT NULL,
    patch_sha256         TEXT,
    report_sha256        TEXT,
    bundle_sha256        TEXT,
    published_commit_sha TEXT,
    pr_number            INTEGER,
    pr_url               TEXT,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_runs_tenant_status ON runs (tenant_id, status);
CREATE INDEX IF NOT EXISTS idx_runs_repo_pr ON runs (repo, pr_number);

CREATE TABLE IF NOT EXISTS sandbox_attestations (
    attestation_id       TEXT PRIMARY KEY,
    tenant_id            TEXT NOT NULL,
    run_id               TEXT NOT NULL REFERENCES runs (run_id),
    patch_sha256         TEXT NOT NULL,
    report_sha256        TEXT NOT NULL,
    exit_code            INTEGER NOT NULL,
    supervisor_id        TEXT NOT NULL,
    supervisor_signature TEXT NOT NULL,
    attested_at          TIMESTAMPTZ NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS approvals (
    approval_id          TEXT PRIMARY KEY,
    tenant_id            TEXT NOT NULL,
    run_id               TEXT NOT NULL REFERENCES runs (run_id),
    requester_id         TEXT NOT NULL,
    approver_id          TEXT NOT NULL,
    bundle_sha256        TEXT NOT NULL,
    approved             BOOLEAN NOT NULL,
    rejection_reason     TEXT,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_approvals_sod CHECK (approver_id <> requester_id)
);

CREATE TABLE IF NOT EXISTS agent_kill_switches (
    tenant_id            TEXT NOT NULL,
    agent_name           TEXT NOT NULL,
    is_enabled           BOOLEAN NOT NULL DEFAULT TRUE,
    reason               TEXT NOT NULL,
    updated_by           TEXT NOT NULL,
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (tenant_id, agent_name)
);

CREATE TABLE IF NOT EXISTS audit_trail (
    seq_id               BIGSERIAL PRIMARY KEY,
    event_id             TEXT NOT NULL UNIQUE,
    tenant_id            TEXT NOT NULL,
    run_id               TEXT NOT NULL,
    actor_id             TEXT NOT NULL,
    event_type           TEXT NOT NULL,
    trace_id             TEXT NOT NULL,
    payload_json         JSONB NOT NULL,
    prev_event_hash      TEXT NOT NULL,
    event_hash           TEXT NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_tenant_run ON audit_trail (tenant_id, run_id, seq_id);

