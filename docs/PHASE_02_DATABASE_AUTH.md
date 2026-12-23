# Phase 02 — Database Foundation and Source Authentication

**Project:** SentinelSIEM
**Phase:** 02 of 12

## 1. Objective

Implement the initial database schema, database migrations, local source registration and secure API key management.

## 2. Database Models

Implemented four SQLAlchemy models:

- `users` — user identity foundation.
- `hosts` — registered host information.
- `log_sources` — log source configuration and status.
- `api_keys` — API key metadata and authentication hashes.

The models use UUID identifiers, UTC timestamps, foreign keys, uniqueness constraints and indexes where appropriate.

## 3. Database Migrations

- Alembic configured under `backend/`.
- Initial schema migration generated and applied.
- Applied revision: `455c86c0b846`.
- Current migration status: `head`.

SQLite configuration includes WAL mode, foreign key enforcement and a 5-second busy timeout.

## 4. Source Management CLI

Implemented in `backend/app/cli.py`.

| Command | Purpose |
|---|---|
| `register-source` | Register a host, log source and API key |
| `set-source-status` | Activate or deactivate a log source |
| `revoke-api-key` | Revoke an API key |

Available CLI commands:

```bash
python -m app.cli register-source --help
python -m app.cli set-source-status --help
python -m app.cli revoke-api-key --help
```

## 5. API Key Security

- API keys use cryptographically secure random generation.
- The secret contains 256 bits of random data.
- SHA-256 hashes are stored; plaintext keys are not stored.
- Plaintext is displayed only once after successful registration.
- Authentication uses constant-time hash comparison.
- Invalid, malformed, expired and revoked keys are rejected.
- Keys belonging to inactive sources are rejected.
- Successful authentication updates `last_used_at`.
- Revocation is idempotent.

Save a newly displayed API key securely. It cannot be retrieved as plaintext from the database.

## 6. Validation Evidence

Final validation observed on 2026-12-23:

| Check | Result |
|---|---|
| Automated test suite | 23 passed |
| Dependency check | Passed |
| Alembic revision | `455c86c0b846 (head)` |
| Python compilation | Passed |
| CLI commands | 3 available |
| Git whitespace check | Passed |
| Tracked secret/database filename check | No matches |

## 7. Security and Scope Boundaries

- Source registration and key management use the local CLI.
- No public source-registration endpoint exists.
- No remote ingestion API or Ubuntu collection agent is implemented yet.
- No `raw_events` or normalized `events` tables are introduced in this phase.
- Analyst login, JWT and RBAC remain outside this phase.
- The Master Blueprint remains the authoritative specification.

## 8. Next Phase

**Phase 03 — Ubuntu Agent and SSH Collection**

Do not begin Phase 03 until Phase 02 has passed final review and received approval.
