# SentinelSIEM

**Security Information and Event Management Platform**

*Collect. Analyze. Detect. Correlate. Respond.*

> **Status:** Planning and blueprint completed. Implementation not started.

## About the Project

SentinelSIEM is a planned custom-built, web-based SIEM platform. It aims to collect security logs from remote Linux systems, normalize events, detect and correlate suspicious activity, manage alerts, and support incident investigation through a SOC dashboard.

Rather than integrating an existing SIEM product, the core components will be built from the ground up.

## Planned Features

These features are not yet implemented.

- Centralized Linux security log collection
- Secure remote log transmission
- Event parsing, normalization and duplicate prevention
- YAML-based threat detection, including SSH brute force
- Event correlation
- Security alert management and evidence tracking
- Incident investigation
- SOC dashboard
- HMAC-based event integrity

## Planned Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Database | SQLite (initial), PostgreSQL (future) |
| Agent | Python |
| Detection Rules | YAML |
| Testing | Pytest, HTTPX |
| Environment | Kali Linux, Ubuntu Server |

## Development Roadmap

Development will proceed in 12 phases, from environment setup to security testing and release. Each phase will be tested before the next begins.

## Documentation

- [Master Blueprint](docs/MASTER_BLUEPRINT.md)

## Project Goals

To build a functional SIEM while developing practical skills in Blue Team operations, Linux administration, log analysis, detection engineering, secure backend development and SOC investigation.

## Disclaimer

This is an educational cybersecurity project. All security testing will be conducted only in an authorized, isolated lab.

