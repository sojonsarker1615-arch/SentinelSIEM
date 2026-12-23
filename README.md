# SentinelSIEM

**Security Information and Event Management Platform**

*Collect. Analyze. Detect. Correlate. Respond.*

> **Status:** Phase 01 and Phase 02 implemented.
> Development and validation are proceeding phase by phase.

## About the Project

SentinelSIEM is a custom-built, modular-monolith, web-based SIEM platform. It is designed to collect security logs from remote Linux systems, normalize events, detect and correlate suspicious activity, manage alerts, and support incident investigation through a SOC dashboard.

Rather than integrating an existing SIEM product, the core components are built from the ground up.

## Project Goals

- Centralized Linux security log collection
- Secure remote log transmission
- Event parsing, normalization and duplicate prevention
- YAML-based threat detection
- Event correlation and security alert management
- Evidence tracking and incident investigation
- SOC dashboard
- HMAC-based event integrity

Features will be implemented progressively according to the Master Blueprint. A listed goal does not imply that the feature is already implemented.

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Database | SQLite initially, PostgreSQL planned |
| ORM and migrations | SQLAlchemy, Alembic |
| Testing | Pytest, HTTPX, HTTPX2 |
| Detection rules | YAML |
| Agent | Python |
| Development environment | Kali Linux |
| Remote log source | Ubuntu Server |

## Current Implementation

### Phase 01 — Project Foundation

Implemented:
- Python virtual environment
- Backend project structure
- Pinned backend dependencies
- Environment-based application configuration
- SQLite database engine foundation
- SQLite WAL mode and 5-second busy timeout
- Structured JSON logging
- FastAPI application entry point
- Liveness and database readiness endpoints
- Initial automated health tests
- Environment and local database ignore rules

Phase 01 validation results are documented in [Phase 01 Foundation](docs/PHASE_01_FOUNDATION.md).

### Phase 02 — Database Foundation and Source Authentication

Implemented:
- SQLAlchemy models for users, hosts, log sources and API keys
- Alembic migration configuration and initial schema migration
- SQLite foreign-key enforcement
- Local source registration and management CLI
- Secure API key generation and SHA-256 hash-only storage
- API key validation, expiration and revocation
- Automated database, authentication and CLI tests

Latest validation: 23 automated tests passed. See [Phase 02 Database and Source Authentication](docs/PHASE_02_DATABASE_AUTH.md).

## Development Roadmap

Development follows 12 phases, from project foundation to security testing and release. Each phase is reviewed and validated before proceeding.

See the [Master Blueprint](docs/MASTER_BLUEPRINT.md) for the authoritative architecture, requirements, security controls and implementation plan.

## Documentation

- [Master Blueprint](docs/MASTER_BLUEPRINT.md)
- [Phase 01 — Project Foundation](docs/PHASE_01_FOUNDATION.md)
- [Phase 02 — Database Foundation and Source Authentication](docs/PHASE_02_DATABASE_AUTH.md)

## Disclaimer

This is an educational cybersecurity project. All security testing will be conducted only in authorized, isolated lab environments.
