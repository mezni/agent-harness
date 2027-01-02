from __future__ import annotations

import hashlib
import json

_BUNDLE_FIELDS = (
    "agent_version",
    "base_commit_sha",
    "patch_sha256",
    "repo",
    "report_sha256",
    "run_id",
    "target_branch",
)


def compute_bundle_sha256(
    *,
    agent_version: str,
    base_commit_sha: str,
    patch_sha256: str,
    repo: str,
    report_sha256: str,
    run_id: str,
    target_branch: str,
) -> str:
    """Compute the canonical Agent Harness bundle digest.

    The digest is SHA-256 over deterministic UTF-8 JSON (sorted keys, compact
    separators) containing the exact bundle fields.
    """
    payload = {
        "agent_version": agent_version,
        "base_commit_sha": base_commit_sha,
        "patch_sha256": patch_sha256,
        "repo": repo,
        "report_sha256": report_sha256,
        "run_id": run_id,
        "target_branch": target_branch,
    }
    # Defensive: ensure only the canonical fields are hashed.
    canonical_payload = {k: payload[k] for k in _BUNDLE_FIELDS}
    canonical = json.dumps(
        canonical_payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
