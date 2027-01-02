# Key Management & GitHub App (`key-management-and-github-app.md`)

* **GitHub App Auth:** `publisher` generates short-lived installation tokens on demand; the GitHub App private key resides in **`Azure Key Vault`** (never in repo secrets or `worker` env vars).
* **Service Identity:** `ACA` services authenticate via **`Entra ID` Managed Identities** in Slice 1 (`SPIFFE`/`mTLS` planned for V2).
* **Required Status Check:** Only the Agent Harness GitHub App is authorized to emit the PR integrity status check comparing `HEAD == published_commit_sha`.

