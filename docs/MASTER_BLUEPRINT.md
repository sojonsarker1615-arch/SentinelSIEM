# SentinelSIEM

**Security Information and Event Management Platform**

**Collect. Analyze. Detect. Correlate. Respond.**

---

# 1. Project Overview

## 1.1 Project Identity

| Item | Description |
|---|---|
| Project Name | SentinelSIEM |
| Full Name | Security Information and Event Management Platform |
| Project Type | Custom-Built Web-Based SIEM |
| Project Level | Intermediate to Advanced |
| Primary Focus | Cybersecurity, SOC Operations, Blue Team, Security Engineering |
| Development Environment | Kali Linux |
| Remote Log Source | Ubuntu Server |
| Architecture | Modular Monolith + Remote Log Collection Agent |
| Primary Goal | Build a functional SIEM platform from the ground up |

## 1.2 Project Vision

SentinelSIEM is a custom-built Security Information and Event Management platform designed to collect security logs from remote Linux systems, process and normalize security events, identify suspicious activities, correlate related events, generate security alerts, and support incident investigation through a web-based SOC dashboard.

The project aims to demonstrate practical knowledge of:

- Linux system administration
- Network security
- Log collection and analysis
- Security event normalization
- Threat detection engineering
- Event correlation
- SIEM architecture
- REST API development
- Database design
- Secure software engineering
- SOC operations and incident investigation

SentinelSIEM will be developed as an actual functional application rather than a static dashboard or a simple integration of existing SIEM products.

## 1.3 Core Objectives

1. Collect Linux security logs from remote systems.
2. Securely transmit logs to a centralized SIEM server.
3. Validate, sanitize, parse, and normalize incoming events.
4. Store security events with unique identities.
5. Prevent duplicate event ingestion.
6. Detect suspicious activities using configurable detection rules.
7. Correlate related security events.
8. Generate and manage security alerts.
9. Preserve evidence supporting each alert.
10. Support incident investigation and reporting.
11. Provide a professional SOC dashboard.
12. Maintain event integrity and operational reliability.

---

# 2. Scope and Development Principles

## 2.1 Initial Scope

The initial implementation focuses on Linux security monitoring.

Primary log categories:

- SSH authentication events
- Failed authentication attempts
- Successful authentication attempts
- Privileged command activity
- Sudo and su activity
- Firewall events
- Network connection-related events

SSH authentication monitoring is the first operational collection target.

Firewall and sudo/su monitoring will be introduced in Phase 08.

## 2.2 Non-Negotiable Principles

1. Build the core functionality instead of presenting simulated functionality as complete.
2. Treat all incoming log content as untrusted input.
3. Never persist unredacted sensitive log content.
4. Never silently discard queued events.
5. Prevent duplicate event ingestion.
6. Maintain source-specific authentication.
7. Use UTC timestamps throughout the system.
8. Maintain database integrity and traceability.
9. Keep security operations auditable.
10. Avoid unnecessary dependencies and premature complexity.
11. Do not introduce microservices without a demonstrated need.
12. Do not claim performance or security guarantees without testing.
13. Keep implementation aligned with the approved phase sequence.
14. Do not perform automatic destructive response actions in the initial release.
15. Every database schema change must be controlled through Alembic migrations.

## 2.3 Development Constraints

The development environment is a Kali Linux virtual machine with limited hardware resources.

Therefore:

- Prefer lightweight dependencies.
- Start with SQLite.
- Avoid unnecessary Elasticsearch, Logstash, Kibana, or heavy container stacks.
- Do not introduce background workers until actual workload measurements justify them.
- Keep database write transactions short.
- Use a modular monolith.
- Maintain compatibility with a future PostgreSQL migration.

---

# 3. System Architecture

## 3.1 High-Level Architecture

The system consists of three primary components:

1. Ubuntu Remote Log Source
2. SentinelSIEM Backend on Kali Linux
3. Web-Based SOC Dashboard

### Architecture Flow

```text
                  UBUNTU SERVER
                Remote Log Source
                        |
                        |
             Linux Security Logs
                        |
                        v
             SentinelSIEM Agent
                        |
              Local Persistent Queue
                        |
               Checkpoint Management
                        |
               HTTPS Communication
                        |
                        v
              KALI LINUX SIEM SERVER
                        |
                FastAPI Backend
                        |
              Source Authentication
                        |
              Payload Validation
                        |
                Secret Redaction
                        |
                 Log Processing
                        |
              Event Normalization
                        |
              Event Identification
                        |
               Duplicate Prevention
                        |
                  SQLite DB
                        |
                Detection Engine
                        |
               Correlation Engine
                        |
                 Alert Manager
                        |
                Incident Manager
                        |
                        v
               SOC WEB DASHBOARD
                        |
              Analyst Investigation
```

## 3.2 Remote Log Source

Ubuntu Server provides the security logs.

Responsibilities:

- Generate system and authentication logs.
- Run the SentinelSIEM Agent.
- Collect configured log sources.
- Maintain persistent checkpoints.
- Store events in a bounded local queue.
- Transmit queued events securely.
- Retry temporary transmission failures.
- Remove successfully acknowledged events from the queue.

## 3.3 SentinelSIEM Agent

The agent is a lightweight Python application.

Responsibilities:

- Collect configured Linux logs.
- Track source-specific record identities.
- Maintain checkpoints.
- Handle log rotation and restart recovery.
- Maintain a bounded persistent queue.
- Send events through HTTPS.
- Authenticate using a source-specific API key.
- Retry temporary failures using exponential backoff.
- Process per-event ingestion responses.
- Avoid logging event contents in operational logs.

The agent must use one sender thread initially.

Additional sender threads or parallel workers may be introduced only when measured performance requirements justify them.

## 3.4 Backend

The backend is responsible for:

- Source authentication
- Payload validation
- Secret redaction
- Parsing
- Event normalization
- Event identity
- Deduplication
- Database storage
- Integrity protection
- Detection rules
- Event correlation
- Alert generation
- Alert evidence management
- Incident management
- Reporting
- Audit logging

## 3.5 Frontend

The frontend provides a web-based interface for SOC analysts.

Initial dashboard pages:

1. Login
2. Overview
3. Events
4. Alerts

Additional pages will be developed in later stages.

## 3.6 Network Architecture

The backend listens on an isolated lab network interface over HTTPS.

Network requirements:

- Communication between Ubuntu Agent and Kali SIEM must use HTTPS.
- The agent must verify the SIEM server certificate.
- The agent must trust the local Certificate Authority created for the lab.
- The backend must not expose unauthenticated protected services.
- Until Phase 09, alert read APIs must accept requests only from the SIEM server itself.
- Sources are registered using a local CLI script before Phase 09.
- Remote agent access must be limited to its required ingestion functionality.

The backend may bind to the isolated lab interface. However, this does not mean its alert read APIs are available to other lab clients.

---

# 4. Technology Stack

## 4.1 Backend

| Technology | Purpose |
|---|---|
| Python | Primary backend language |
| FastAPI | REST API framework |
| Pydantic | Data validation |
| Pydantic Settings | Configuration management |
| SQLAlchemy | ORM and database operations |
| Alembic | Database migrations |
| SQLite | Initial database |
| PostgreSQL | Future database |
| Pytest | Automated testing |
| HTTPX | API testing |
| Argon2id | Analyst password hashing |
| JWT | Analyst authentication |
| PyYAML | Detection rule configuration |
| Scapy | Optional future network analysis |
| Watchdog | Optional future file monitoring |

## 4.2 Frontend

| Technology | Purpose |
|---|---|
| Next.js | Frontend framework |
| TypeScript | Type-safe development |
| Tailwind CSS | Styling |
| shadcn/ui | UI components |
| REST API | Backend communication |

## 4.3 Agent

| Technology | Purpose |
|---|---|
| Python | Agent implementation |
| systemd | Agent service management |
| journald | Journal log collection |
| HTTPS | Secure communication |
| SQLite or controlled local storage | Persistent queue and checkpoints |

## 4.4 Development Tools

- Kali Linux
- Ubuntu Server
- Git
- GitHub
- VS Code or another suitable editor
- VMware
- Pytest
- Browser developer tools

---

# 5. Core System Modules

## 5.1 Log Collector

Collects configured security logs from Linux systems.

Initial target:

- SSH authentication logs

Later targets:

- Firewall logs
- Sudo logs
- Su logs

Exactly one collection method must be configured for each log type:

- journald, or
- file-based collection.

The same log type must never be collected through both methods simultaneously.

## 5.2 Remote Agent

Handles:

- Log collection
- Checkpoint tracking
- Persistent queue management
- HTTPS communication
- Retry and recovery
- Agent operational status

## 5.3 Log Parser

Extracts structured information from raw log payloads.

Examples:

- Username
- Source IP
- Authentication result
- Event timestamp
- Authentication method
- Relevant process or service information

Parsing must not assume that every field exists.

## 5.4 Event Normalizer

Converts different log formats into the canonical event schema.

Responsibilities:

- Normalize event types.
- Normalize severity.
- Normalize timestamps to UTC.
- Preserve relevant original timestamp information.
- Handle malformed timestamps explicitly.
- Avoid inventing missing fields.

## 5.5 Event Identity and Deduplication

Every source record must have a stable identity.

The ingestion system must prevent the same source record from creating multiple stored events.

Event identity:

`UNIQUE(source_id, source_record_identity)`

## 5.6 Event Storage

Stores:

- Sanitized raw event payloads
- Normalized security events
- Event identities
- Source references
- Ingestion timestamps
- Integrity information

## 5.7 Detection Engine

Evaluates normalized events against configured YAML detection rules.

## 5.8 Correlation Engine

Connects multiple related events to identify suspicious sequences or combinations.

## 5.9 Alert Manager

Creates and maintains alerts based on detection and correlation results.

Responsibilities:

- Alert creation
- Alert grouping
- Occurrence counting
- Evidence association
- Status updates
- Alert history

## 5.10 Incident Manager

Supports:

- Incident creation
- Incident assignment
- Severity management
- Event and alert association
- Analyst notes
- Investigation timeline
- Resolution tracking

## 5.11 Reporting Engine

Provides security summaries and reports.

## 5.12 Audit and Integrity Module

Maintains:

- Audit logs
- HMAC-based event integrity
- Integrity checkpoints
- Verification results
- Retention integrity

---

# 6. Database Design

## 6.1 Database Strategy

Initial database: SQLite.

Future database: PostgreSQL.

Requirements:

- UUID identifiers where appropriate.
- UTC timestamps.
- Explicit foreign keys.
- Unique constraints.
- Appropriate indexes.
- Separate event and ingestion timestamps.
- Migration-controlled schema changes.
- No plaintext source API keys.

## 6.2 Core Database Tables

### 1. users

Stores analyst accounts.

Suggested fields:

- id
- username
- email
- password_hash
- role
- is_active
- created_at
- updated_at

### 2. hosts

Stores monitored systems.

Suggested fields:

- id
- hostname
- operating_system
- ip_address
- status
- created_at
- updated_at

### 3. log_sources

Stores registered log sources.

Suggested fields:

- id
- host_id
- source_name
- source_type
- collection_method
- configuration
- status
- created_at
- updated_at

### 4. api_keys

Stores source authentication metadata.

Fields:

- id
- source_id
- key_prefix
- key_hash
- created_at
- expires_at
- revoked_at
- last_used_at

API key requirements:

- Generate a cryptographically secure random 256-bit key.
- Display plaintext only once during creation.
- Store only its SHA-256 hash.
- Use key_prefix to identify the key record.
- Compare hashes using constant-time comparison.
- Use `hmac.compare_digest`.
- Enforce expiration.
- Enforce revocation.
- Verify that the associated source is active.
- Update last_used_at after successful authentication.
- Never log or store plaintext API keys.

### 5. raw_events

Stores sanitized raw event payloads received from agents.

Suggested fields:

- id
- source_id
- source_record_identity
- sanitized_payload
- event_timestamp
- ingestion_timestamp
- processing_status
- created_at

Constraints:

- Unique `(source_id, source_record_identity)`.
- Appropriate source and timestamp indexes.
- Foreign key to log_sources.

Important:

The raw_events table must never contain unredacted passwords, tokens, session identifiers, API keys, or other recognized sensitive values.

Secret redaction is mandatory in Phase 03 before persistent storage.

### 6. events

Stores normalized security events.

Suggested fields:

- id
- raw_event_id
- source_id
- host_id
- event_type
- event_category
- severity
- username
- source_ip
- destination_ip
- source_port
- destination_port
- protocol
- action
- outcome
- event_timestamp
- ingestion_timestamp
- event_identity
- normalized_data
- created_at

### 7. collector_checkpoints

Stores agent collection progress.

Suggested fields:

- id
- source_id
- checkpoint_type
- checkpoint_value
- updated_at

### 8. detection_rules

Stores detection rule metadata and configuration.

Suggested fields:

- id
- rule_id
- name
- version
- description
- severity
- category
- mitre_techniques
- rule_configuration
- is_enabled
- created_at
- updated_at

### 9. alerts

Stores generated security alerts.

Suggested fields:

- id
- rule_id
- source_id (nullable)
- host_id (nullable)
- severity
- title
- description
- status
- grouping_key
- occurrence_count
- first_seen
- last_seen
- created_at
- updated_at

Alert statuses:

- New
- Acknowledged
- Investigating
- Resolved
- False Positive

### 10. alert_events

Associates alerts with the events that support them.

Fields:

- alert_id
- event_id
- created_at

Constraints:

- Composite primary key: `(alert_id, event_id)`.
- Foreign key: `alert_id` references `alerts.id`.
- Foreign key: `event_id` references `events.id`.
- Index on alert_id.
- Index on event_id.

Relationship:

- One alert can reference multiple events.
- One event can support multiple alerts.

Example:

| alert_id | event_id |
|---|---|
| A1 | E1 |
| A1 | E2 |
| A1 | E3 |
| A1 | E4 |
| A1 | E5 |

For SIG-001, the five failed SSH authentication events that triggered an alert must be associated with that alert through `alert_events`.

Alert evidence must remain traceable during investigation.

Alert grouping and event deduplication are separate operations.

### 11. alert_history

Stores alert status changes and updates.

Suggested fields:

- id
- alert_id
- previous_status
- new_status
- changed_by
- note
- created_at

### 12. incidents

Stores investigation cases.

Suggested fields:

- id
- title
- description
- severity
- status
- assigned_to
- created_at
- updated_at
- resolved_at

Incident statuses:

- Open
- Investigating
- Contained
- Resolved
- Closed

### 13. incident_events

Associates incidents with related events.

Suggested fields:

- incident_id
- event_id
- created_at

### 14. audit_logs

Stores important analyst and system activities.

Suggested fields:

- id
- actor_id
- action
- resource_type
- resource_id
- details
- created_at

### 15. integrity_checkpoints

Stores signed event integrity and retention checkpoints.

Suggested fields:

- id
- checkpoint_sequence
- last_event_sequence
- checkpoint_hash
- signature
- key_id
- created_at

## 6.3 Deferred Database Tables

The following tables are not required in the initial implementation:

- source_heartbeats
- retention_jobs
- collector_status_history
- integrity_verification_runs

They may be introduced later if actual operational requirements justify them.

## 6.4 Database Implementation Schedule

| Phase | Tables |
|---|---|
| Phase 02 | users, hosts, log_sources, api_keys |
| Phase 03 | raw_events, collector_checkpoints |
| Phase 04 | events |
| Phase 05 | Integrity fields and integrity_checkpoints |
| Phase 06 | detection_rules |
| Phase 07 | alerts, alert_events, alert_history |
| Later | incidents, incident_events, audit_logs |

Every schema change must use an Alembic migration.

## 6.5 SQLite Configuration

Required configuration:

- WAL mode enabled.
- Busy timeout: 5 seconds.
- Short write transactions.
- Appropriate indexes.
- SQLite Backup API for database backups.
- Avoid unnecessary concurrent write operations.

---

# 7. Canonical Event Schema

The normalized event model must support the following fields:

| Field | Description |
|---|---|
| event_id | Unique event identifier |
| source_id | Log source identifier |
| host_id | Monitored host identifier |
| event_type | Specific event type |
| event_category | Event category |
| severity | Event severity |
| username | Associated username |
| source_ip | Source IP address |
| destination_ip | Destination IP address |
| source_port | Source port |
| destination_port | Destination port |
| protocol | Network protocol |
| action | Performed action |
| outcome | Result of the action |
| event_timestamp | Original event time, normalized to UTC |
| ingestion_timestamp | Time received by SIEM |
| raw_event_reference | Reference to sanitized raw event |
| event_identity | Unique source-record identity |
| normalized_data | Additional structured fields |

Not every event will contain every field.

Missing values must remain missing or null where appropriate.

The system must not invent information that was not present in the original event.

---

# 8. Agent Queue and Ingestion Architecture

## 8.1 Collection Methods

Each log type must use exactly one configured source:

- journald, or
- file-based collection.

### Journald

Use journal cursor information as the collection checkpoint and source-record identity where applicable.

### File-Based Collection

Maintain:

- File identity
- File offsets
- Rotation generation
- Relevant file metadata

Handle:

- File rename
- File recreation
- Copytruncate
- File shrink
- Inode changes
- Agent restart

Do not rely solely on inode and offset for record identity.

## 8.2 Persistent Queue

The agent must use a bounded persistent queue.

Requirements:

- Queue data readable only by the agent user.
- Queue survives agent restart.
- Queue size is bounded.
- Events are not discarded because of temporary network failures.
- Queue processing is checkpoint-aware.
- Event contents must never be written to ordinary agent operational logs.

## 8.3 Queue Acknowledgement Rules

The agent must remove an event from the queue only after the server confirms that the event is safely handled.

| Server status | Agent action |
|---|---|
| accepted | Remove event from queue |
| duplicate | Remove event from queue |
| rejected | Move event to controlled quarantine/dead-letter handling |
| Timeout | Keep event and retry |
| Connection failure | Keep event and retry |
| Server error | Keep event and retry |

Temporary errors must never cause queue deletion.

## 8.4 Agent Retry Strategy

Use exponential backoff.

Requirements:

- Retry temporary connection failures.
- Retry server errors.
- Avoid excessive request frequency.
- Preserve queued events.
- Recover after connectivity returns.

## 8.5 Agent Operational Logging

Allowed operational information:

- Connection status
- Queue size
- Retry count
- Checkpoint information
- Error category
- Agent health
- Service status

Prohibited:

- Raw event contents
- Passwords
- Authentication tokens
- Session secrets
- API key plaintext

---

# 9. Secure Ingestion API

## 9.1 Endpoint

Bulk ingestion endpoint:

`POST /api/v1/ingest/bulk`

Single-event endpoint:

`POST /api/v1/ingest/events`

## 9.2 Bulk Limits

- Maximum 100 events per request.
- Maximum request payload size: 1 MB.
- Each event must be validated independently.
- Each event must receive an individual processing status.

## 9.3 Required Processing Pipeline

```text
Incoming Request
       |
       v
Source API Key Authentication
       |
       v
Payload Size Validation
       |
       v
Per-Event Validation
       |
       v
Secret Redaction
       |
       v
Event Identity Resolution
       |
       v
Duplicate Check
       |
       v
Sanitized Raw Event Storage
       |
       v
Per-Event Status Response
```

The Phase 04 parsing and normalization pipeline will extend this processing flow.

## 9.4 Mandatory Phase 03 Redaction

Secret redaction must be implemented before raw event persistence.

Sensitive values include:

- Passwords
- Authentication tokens
- API keys
- Session identifiers
- Recognized private credentials
- Other configured secret patterns

Requirements:

1. Treat log contents as untrusted input.
2. Apply redaction before database writes.
3. Store only sanitized raw payloads.
4. Ensure exception messages do not expose sensitive values.
5. Ensure operational logs do not contain original event contents.
6. Test that known secrets do not appear in persistent storage.

The system must describe stored data as sanitized raw event payloads, not as an exact unmodified copy of the original log.

## 9.5 Per-Event Response Format

Each event must receive one of these statuses:

- `accepted`
- `duplicate`
- `rejected`

Illustrative response:

```json
{
  "results": [
    {
      "source_record_identity": "record-001",
      "status": "accepted"
    },
    {
      "source_record_identity": "record-002",
      "status": "duplicate"
    },
    {
      "source_record_identity": "record-003",
      "status": "rejected",
      "reason": "Invalid event structure"
    }
  ]
}
```

The response must identify each submitted event reliably.

An accepted event must have been safely persisted before the server acknowledges it as accepted.

A duplicate response means the same source record has already been safely handled.

A rejected event must not be acknowledged as successfully stored.

## 9.6 Processing Model

Initially, events will be processed within the ingestion request.

The initial implementation will not require a separate background worker system.

Additional workers may be introduced only after measured workload or latency requirements justify them.

---

# 10. Event Integrity and Retention

## 10.1 HMAC-Based Integrity

Phase 05 introduces integrity protection.

Add the following fields to `raw_events`:

- chain_sequence
- previous_hmac
- event_hmac
- key_id

The HMAC key must be stored outside the database and Git repository.

## 10.2 Integrity Chain

The integrity chain follows ingestion order.

Requirements:

- Every stored event receives a sequence.
- Each event references the previous HMAC.
- HMAC calculation uses the configured secret key.
- Key identifiers support key rotation.
- Chain updates must be serialized safely.
- Late-arriving events are appended to the end of the chain.

The system must not insert late events into the middle of an existing integrity chain.

## 10.3 Retention

Retention may remove only a contiguous prefix of the integrity chain.

Requirements:

- Create signed retention checkpoints.
- Verify checkpoint signatures.
- Preserve chain continuity.
- Never delete arbitrary middle records.
- Document the retention process.

## 10.4 Verification

The integrity module must detect:

- Event payload modification
- HMAC mismatch
- Broken sequence
- Invalid previous-HMAC references
- Invalid retention checkpoints

---

# 11. Detection and Correlation Engine

## 11.1 Detection Rule Format

Rules will be stored as YAML.

Every rule must contain:

- ID
- Name
- Version
- Description
- Severity
- Category
- MITRE ATT&CK mapping
- Required fields
- Detection logic
- Threshold
- Time window
- Grouping keys
- False-positive notes
- Positive tests
- Negative tests
- Boundary tests

Rules must be validated before activation.

YAML rules must not execute arbitrary Python or shell commands.

## 11.2 Initial Detection Rules

### SIG-001 — SSH Brute Force Detection

Purpose:

Detect repeated failed SSH authentication attempts from the same source IP.

Condition:

- Five or more failed SSH login attempts.
- Same source IP.
- Within five minutes.

Engine: Detection Engine.

MITRE ATT&CK: T1110 — Brute Force.

The alert must preserve references to all supporting events through `alert_events`.

### SIG-002 — Successful Login After Repeated Failures

Purpose:

Detect a successful login after repeated failed authentication attempts.

Condition:

- Repeated failed SSH authentication attempts.
- Followed by a successful login.
- Relevant user and source IP must match.
- Events must fall within the configured correlation window.

Engine: Correlation Engine.

MITRE ATT&CK:

- T1110
- T1078

### SIG-003 — Unusual Login Source or Time

Purpose:

Identify potentially unusual successful authentication activity.

Possible conditions:

- Successful login from a previously unseen IP.
- Successful login outside configured baseline hours.

Requirements:

- Per-user and per-host baselines.
- Sufficient historical observations.
- Incomplete baseline handling.
- Configurable thresholds.
- False-positive documentation.

MITRE ATT&CK: T1078.

### SIG-004 — Port Scan Detection

Purpose:

Identify potential network reconnaissance.

Condition:

- Twenty or more distinct destination ports.
- Same source IP.
- Within one minute.
- Based on firewall logs.

Engine: Detection/Correlation as appropriate to implementation.

MITRE ATT&CK: T1046.

### SIG-005 — Suspicious Privilege Escalation

Purpose:

Identify potentially suspicious sudo/su activity.

Examples:

- Repeated failed su attempts.
- Suspicious privileged command patterns.
- Unusual privilege escalation combinations.
- Contextually suspicious privileged activity.

Normal sudo activity must not automatically generate an alert.

MITRE ATT&CK: T1548.

## 11.3 Phase Restrictions

Phases 03–07:

- SSH collection only.
- SIG-001 only.

Phase 08:

- Firewall collection.
- Sudo/su collection.
- SIG-002 through SIG-005.

## 11.4 Correlation Engine

The correlation engine must support:

- Multiple event sequences.
- Time windows.
- Grouping keys.
- Out-of-order events.
- Correlation state.
- State cleanup.
- Supporting event references.
- Configurable thresholds.

Detection and correlation must remain separate responsibilities.

---

# 12. Alert Management

## 12.1 Alert Creation

An alert is created when a detection rule or correlation condition is satisfied.

Alert information includes:

- Rule reference
- Severity
- Title
- Description
- Source reference, when applicable
- Host reference, when applicable
- Grouping key
- Occurrence count
- First seen
- Last seen
- Supporting event references
- Current status
- Creation and update timestamps

## 12.2 Alert Evidence

Every alert must be traceable to the events that support it.

The `alert_events` table provides this relationship.

For example:

SIG-001 identifies five failed SSH authentication events.

The system:

1. Evaluates the five events.
2. Confirms the detection condition.
3. Creates or updates the appropriate alert.
4. Associates the five supporting event IDs through `alert_events`.
5. Makes the evidence retrievable during investigation.

Evidence association must be idempotent.

Adding the same alert-event relationship twice must not create duplicate association records.

## 12.3 Alert Grouping

Alert grouping is separate from event deduplication.

Requirements:

- Group related alerts using a grouping key.
- Maintain occurrence count.
- Maintain first_seen and last_seen.
- Support cooldown behavior.
- Preserve evidence associations.
- Maintain alert history.

## 12.4 Alert Status

Supported statuses:

- New
- Acknowledged
- Investigating
- Resolved
- False Positive

Status changes must be recorded in alert_history.

## 12.5 Alert API Access Restriction

Before Phase 09:

- Alert read APIs accept requests only from the SIEM server itself.
- Remote agents must not access alert read APIs.
- Other lab clients must not access these APIs.
- Protected analyst access will be introduced in Phase 09.

---

# 13. Incident Management

The incident module supports structured security investigations.

Capabilities:

- Create incidents.
- Update incidents.
- Assign incidents.
- Change severity.
- Change status.
- Attach alerts.
- Attach events.
- Add analyst notes.
- Maintain investigation timelines.
- Record resolution details.
- Preserve audit history.

Incident statuses:

- Open
- Investigating
- Contained
- Resolved
- Closed

The initial release must not perform automatic destructive response actions.

Prohibited automatic actions:

- IP blocking
- Account disabling
- Remote shell execution
- Firewall configuration changes
- Destructive system modifications

---

# 14. REST API Design

All APIs use the `/api/v1/` prefix.

## 14.1 Health

- GET `/`
- GET `/health`
- GET `/api/v1/health`

## 14.2 Ingestion

- POST `/api/v1/ingest/events`
- POST `/api/v1/ingest/bulk`

## 14.3 Sources

- GET `/api/v1/sources`
- POST `/api/v1/sources`
- GET `/api/v1/sources/{id}`
- PATCH `/api/v1/sources/{id}`

Source registration before Phase 09 is performed through a local CLI script.

## 14.4 Events

- GET `/api/v1/events`
- GET `/api/v1/events/{id}`
- GET `/api/v1/events/stats`

## 14.5 Rules

- GET `/api/v1/rules`
- POST `/api/v1/rules`
- GET `/api/v1/rules/{id}`
- PUT `/api/v1/rules/{id}`
- PATCH `/api/v1/rules/{id}/toggle`

## 14.6 Alerts

- GET `/api/v1/alerts`
- GET `/api/v1/alerts/{id}`
- PATCH `/api/v1/alerts/{id}`
- GET `/api/v1/alerts/stats`

Alert detail responses must support retrieval of supporting event references.

These endpoints remain local-only until Phase 09.

## 14.7 Incidents

- GET `/api/v1/incidents`
- POST `/api/v1/incidents`
- GET `/api/v1/incidents/{id}`
- PATCH `/api/v1/incidents/{id}`
- POST `/api/v1/incidents/{id}/events`
- GET `/api/v1/incidents/{id}/timeline`

## 14.8 Reports

- GET `/api/v1/reports/summary`
- GET `/api/v1/reports/events`
- GET `/api/v1/reports/alerts`
- GET `/api/v1/reports/export`

## 14.9 Authentication

Introduced in Phase 09:

- POST `/api/v1/auth/login`
- POST `/api/v1/auth/logout`
- GET `/api/v1/auth/me`

## 14.10 API Requirements

- Source API keys and analyst JWTs must remain separate.
- Analyst passwords must use Argon2id.
- JWT authentication must be implemented securely.
- Role-based access control must be enforced.
- Input validation is mandatory.
- Pagination is required for collection endpoints.
- Filtering and sorting must be controlled.
- Error responses must follow a consistent format.
- Apply suitable rate limits.
- Maintain audit logs for important operations.
- Provide OpenAPI documentation.
- Do not expose protected APIs without authentication and authorization.

---

# 15. Security Requirements

## 15.1 Input Security

All incoming log data must be treated as untrusted.

Protect against:

- Log injection
- CRLF spoofing
- Stored XSS
- SQL injection
- Malformed payloads
- Oversized requests
- Unexpected data types
- Invalid timestamps

## 15.2 Authentication Security

- Unique API key per source.
- Random 256-bit source API keys.
- SHA-256 key hash storage.
- Constant-time hash comparison.
- Expiration and revocation.
- Separate analyst JWT authentication.
- Argon2id password hashing.
- RBAC enforcement.

## 15.3 Sensitive Data Protection

Mask sensitive data before persistent storage.

Sensitive data includes:

- Passwords
- Tokens
- API keys
- Session identifiers
- Other recognized secrets

Never log plaintext credentials or event payloads containing secrets.

## 15.4 Network Security

- HTTPS for remote agent communication.
- Local CA for the isolated lab.
- Server certificate verification.
- Restrictive network binding.
- No unnecessary public exposure.
- No unauthenticated protected API access.

## 15.5 Database Security

- Parameterized queries through SQLAlchemy.
- Explicit authorization checks.
- Restrictive file permissions.
- Secure database backup handling.
- Integrity verification.
- Secret keys stored outside the database.

## 15.6 Agent Security

- Least-privilege execution.
- Restrictive queue permissions.
- Restrictive configuration permissions.
- Secure API key storage.
- Certificate verification.
- No event content in operational logs.

---

# 16. Operational Requirements

## 16.1 Time Management

- Store timestamps in UTC.
- Preserve source timestamp information where relevant.
- Keep event_timestamp separate from ingestion_timestamp.

## 16.2 Reliability

- Persistent agent queue.
- Checkpoint recovery.
- Safe log rotation handling.
- Retry and backoff.
- Duplicate prevention.
- Controlled rejected-event handling.

## 16.3 Storage

- SQLite WAL.
- Five-second busy timeout.
- Short write transactions.
- SQLite Backup API.
- Disk usage monitoring.
- Retention and archival planning.

## 16.4 Performance Measurement

Measure actual:

- Event ingestion throughput.
- Detection latency.
- API response time.
- Duplicate prevention behavior.
- Detection precision and recall.
- Agent recovery behavior.
- Database growth.

Do not claim unmeasured performance benchmarks.

---

# 17. Authorized Testing Lab

Testing must take place only inside the isolated Kali Linux and Ubuntu Server lab.

## 17.1 SSH Testing

- Repeated failed SSH logins.
- Successful login.
- Failed logins followed by successful login.
- Different usernames.
- Different source IP scenarios where supported.

## 17.2 Detection Testing

- SIG-001 brute-force scenario.
- SIG-002 failure-then-success scenario.
- SIG-003 login baseline scenarios.
- SIG-004 authorized port scanning against the isolated Ubuntu target.
- SIG-005 benign and suspicious sudo/su scenarios.

## 17.3 Agent Reliability Testing

- SIEM server downtime.
- Network disconnection.
- Agent restart.
- Queue persistence.
- Checkpoint recovery.
- Duplicate delivery.
- Log rotation.
- File recreation.
- Copytruncate.
- Queue capacity handling.

## 17.4 Alert Testing

- Alert creation.
- Alert grouping.
- Occurrence count.
- Supporting event association.
- Duplicate evidence association prevention.
- Alert status changes.
- Alert history.
- Alert evidence retrieval.

## 17.5 Integrity Testing

- HMAC verification.
- Event tampering.
- Sequence validation.
- Retention checkpoint validation.
- Backup and recovery.

## 17.6 Security Testing

- Invalid API keys.
- Expired API keys.
- Revoked API keys.
- Invalid JWT.
- Unauthorized access.
- Oversized payload.
- Malformed input.
- SQL injection attempts.
- XSS payloads.
- CRLF injection.
- Secret masking verification.
- Rate-limit behavior.

Never test external systems without explicit authorization.

---

# 18. GitHub Repository Structure

```text
SentinelSIEM/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── collectors/
│   │   ├── parsers/
│   │   ├── normalizers/
│   │   ├── detection/
│   │   ├── correlation/
│   │   ├── alerts/
│   │   ├── incidents/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── core/
│   │   ├── security/
│   │   ├── integrity/
│   │   ├── reporting/
│   │   └── main.py
│   │
│   ├── migrations/
│   ├── tests/
│   ├── data/
│   ├── requirements.txt
│   └── pyproject.toml
│
├── agent/
│   ├── sentinel_agent/
│   │   ├── collectors/
│   │   ├── transport/
│   │   ├── queue/
│   │   ├── checkpoints/
│   │   ├── config/
│   │   ├── security/
│   │   └── main.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── services/
│   │   └── types/
│   ├── public/
│   └── package.json
│
├── detection-rules/
│   ├── authentication/
│   ├── network/
│   └── system/
│
├── sample-data/
│   ├── linux/
│   ├── firewall/
│   └── authentication/
│
├── docs/
│   ├── MASTER_BLUEPRINT.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_REFERENCE.md
│   ├── AGENT_DESIGN.md
│   ├── DETECTION_ENGINE.md
│   ├── CORRELATION_ENGINE.md
│   ├── SECURITY.md
│   ├── INTEGRITY.md
│   ├── TESTING.md
│   ├── LAB_SETUP.md
│   └── ROADMAP.md
│
├── scripts/
├── screenshots/
├── .env.example
├── .gitignore
├── LICENSE
├── CONTRIBUTING.md
└── README.md
```

`MASTER_BLUEPRINT.md` is the single source of truth.

Other documents should describe their respective technical areas without duplicating the entire master blueprint.

---

# 19. Implementation Roadmap

The project will be implemented in 12 phases.

## Phase 01 — Project Foundation and Environment

Objectives:

- Audit Kali Linux environment.
- Check Python, pip, Git, disk, memory, and CPU.
- Establish the repository structure.
- Create Python virtual environment.
- Install only essential dependencies.
- Configure FastAPI.
- Configure Pydantic Settings.
- Configure environment variables.
- Initialize SQLite.
- Implement database session management.
- Implement health endpoints.
- Configure structured logging.
- Configure Pytest and HTTPX.
- Create initial documentation.
- Initialize Git.

Acceptance criteria:

- Backend starts successfully.
- Health endpoints work.
- Database connection works.
- Tests pass.
- No secrets are committed.

## Phase 02 — Database Foundation and Source Authentication

Objectives:

- Introduce Alembic.
- Create users table.
- Create hosts table.
- Create log_sources table.
- Create api_keys table.
- Implement source registration CLI.
- Implement secure API key generation.
- Implement SHA-256 key hashing.
- Implement source activation/deactivation.
- Implement API key validation.
- Implement expiration and revocation checks.

Acceptance criteria:

- Alembic migrations work.
- Source registration works.
- Plaintext API keys are displayed only once.
- Invalid, expired, and revoked keys are rejected.
- API key hashes are stored correctly.

## Phase 03 — Ubuntu Agent and SSH Collection

Objectives:

- Establish agent architecture.
- Implement SSH log collection.
- Configure exactly one collection method for SSH logs.
- Implement source-record identity.
- Implement checkpoints.
- Implement bounded persistent queue.
- Implement one sender thread.
- Configure HTTPS transport.
- Create local Certificate Authority.
- Issue SIEM server certificate.
- Configure agent CA trust.
- Implement certificate verification.
- Implement retry and exponential backoff.
- Create raw_events table.
- Create event identity uniqueness constraint.
- Create collector_checkpoints table.
- Implement mandatory secret redaction before persistent storage.
- Store only sanitized raw event payloads.
- Implement per-event ingestion statuses:
  - accepted
  - duplicate
  - rejected
- Ensure accepted events are persisted before acknowledgement.
- Ensure duplicate events are safely acknowledged.
- Ensure rejected events enter controlled quarantine/dead-letter handling.
- Ensure temporary failures never delete queued events.
- Implement agent restart and checkpoint recovery.

Acceptance criteria:

- Ubuntu SSH logs reach the SIEM through verified HTTPS.
- Source API key authentication works.
- Secrets are redacted before database storage.
- No unredacted event content is persisted.
- The agent correctly processes accepted, duplicate, and rejected statuses.
- Queue contents survive agent restart.
- Temporary network failures do not cause event loss.
- Duplicate source records are not stored twice.
- Log collection resumes correctly from checkpoints.

## Phase 04 — SSH Parsing, Normalization and Idempotent Ingestion

Objectives:

- Implement SSH log parser.
- Implement canonical event schema.
- Implement timestamp normalization.
- Implement structured event creation.
- Create events table.
- Link normalized events to sanitized raw records.
- Implement ingestion and deduplication integration.
- Handle malformed events.
- Expand secret redaction tests and parsing coverage.
- Implement bulk ingestion validation.
- Enforce maximum 100 events and 1 MB request size.
- Return per-event statuses consistently.

Acceptance criteria:

- Valid SSH events are normalized correctly.
- Normalized events are stored successfully.
- Duplicate events are suppressed.
- Malformed events are rejected safely.
- Sensitive values remain masked.
- Missing fields are not invented.
- Event and ingestion timestamps are handled correctly.

## Phase 05 — Storage Hardening and Event Integrity

Objectives:

- Review database models and indexes.
- Enable SQLite WAL.
- Configure five-second busy timeout.
- Implement short write transactions.
- Implement SQLite Backup API.
- Add chain_sequence to raw_events.
- Add previous_hmac to raw_events.
- Add event_hmac to raw_events.
- Add key_id to raw_events.
- Implement serialized HMAC chain updates.
- Implement integrity verification.
- Implement signed retention checkpoints.
- Implement contiguous-prefix retention.

Acceptance criteria:

- Event tampering is detected.
- HMAC verification works.
- Chain continuity is validated.
- Retention checkpoints are verified.
- Backup and recovery are tested.

## Phase 06 — Detection Engine and SIG-001

Objectives:

- Define YAML detection rule schema.
- Implement YAML loader.
- Implement rule validation.
- Implement rule registry.
- Implement detection evaluator.
- Implement thresholds and time windows.
- Implement grouping keys.
- Implement supporting event collection.
- Implement SIG-001 SSH brute-force detection.
- Create positive, negative, and boundary tests.

Acceptance criteria:

- Five or more failed SSH logins from the same IP within five minutes trigger SIG-001.
- Benign traffic does not incorrectly trigger the rule.
- Supporting event identities are traceable.
- Invalid rules are rejected.

## Phase 07 — Alert Management and Minimum Viable SIEM

Objectives:

- Create alerts table.
- Create alert_events association table.
- Create alert_history table.
- Implement alert creation.
- Implement alert grouping.
- Implement cooldown.
- Implement occurrence counting.
- Implement first_seen and last_seen.
- Associate supporting events with alerts.
- Prevent duplicate evidence associations.
- Implement alert status management.
- Implement alert history.
- Implement alert detail and evidence retrieval.
- Implement restricted alert read APIs.

The initial end-to-end pipeline must work:

```text
Ubuntu SSH Logs
      |
      v
SentinelSIEM Agent
      |
      v
HTTPS Transmission
      |
      v
Source Authentication
      |
      v
Validation and Secret Redaction
      |
      v
Sanitized Raw Event Storage
      |
      v
Parsing and Normalization
      |
      v
Event Identity and Deduplication
      |
      v
Normalized Event Storage
      |
      v
SIG-001 Detection
      |
      v
Alert Creation
      |
      v
Supporting Event Association
      |
      v
Alert Management
```

Acceptance criteria:

- Complete SSH-to-alert pipeline works.
- SIG-001 creates the expected alert.
- Every supporting event is associated through alert_events.
- Alert evidence can be retrieved.
- Duplicate evidence relationships are prevented.
- Alert grouping works.
- Queue retries and restarts do not create duplicate events.
- Alert read APIs accept requests only from the SIEM server itself.

**Milestone 1: Functional SIEM Core**

## Phase 08 — Correlation Engine and Advanced Detection

Objectives:

- Implement correlation state.
- Implement time-window correlation.
- Implement event sequence detection.
- Handle out-of-order events.
- Implement correlation state cleanup.
- Add firewall log collection.
- Add firewall parsing.
- Add sudo/su log collection.
- Add sudo/su parsing.
- Implement SIG-002.
- Implement SIG-003.
- Implement SIG-004.
- Implement SIG-005.
- Document false-positive scenarios.
- Add positive, negative, and boundary tests.

Acceptance criteria:

- All five detection rules work as specified.
- Correlation behavior is tested.
- False-positive limitations are documented.
- Supporting events remain traceable.

## Phase 09 — Secure Backend REST API

Objectives:

- Implement analyst login.
- Implement Argon2id password hashing.
- Implement JWT authentication.
- Implement logout.
- Implement analyst roles.
- Implement RBAC.
- Protect source APIs.
- Protect event APIs.
- Protect rule APIs.
- Protect alert APIs.
- Protect incident APIs.
- Protect report APIs.
- Implement pagination.
- Implement filtering.
- Implement sorting.
- Implement consistent error responses.
- Implement rate limiting.
- Implement audit logging.
- Complete OpenAPI documentation.
- Introduce controlled remote analyst access.

Acceptance criteria:

- Analyst authentication works.
- Protected APIs enforce authorization.
- Role restrictions work.
- Source and analyst authentication remain separate.
- Unauthorized access is rejected.
- API validation and rate limits work.

## Phase 10 — Initial SOC Dashboard

Objectives:

Build the frontend using:

- Next.js
- TypeScript
- Tailwind CSS
- shadcn/ui

Initial pages must include exactly:

1. Login
2. Overview
3. Events
4. Alerts

Requirements:

- Connect to actual backend APIs.
- Display real event data.
- Display real alert data.
- Provide loading states.
- Provide error states.
- Provide empty states.
- Support responsive layouts.
- Render untrusted content safely.
- Support alert investigation and evidence review.

Acceptance criteria:

- Analyst can log in.
- Overview displays actual backend data.
- Events page supports event investigation.
- Alerts page supports alert investigation.
- Supporting evidence is accessible.
- No fake dashboard data is presented as actual functionality.

## Phase 11 — Operational Hardening and Performance

Objectives:

- Implement source health monitoring.
- Implement source staleness handling.
- Add configurable heartbeat functionality if justified.
- Implement disk monitoring.
- Implement database monitoring.
- Improve retention and archival.
- Review backup and recovery.
- Implement API key rotation.
- Optimize measured bottlenecks.
- Measure event ingestion throughput.
- Measure detection latency.
- Measure API response time.
- Evaluate detection precision and recall.
- Review PostgreSQL compatibility.
- Complete operational documentation.

Acceptance criteria:

- Recovery procedures are documented and tested.
- Operational metrics are measured.
- Database and disk behavior are monitored.
- Key rotation is tested.
- Performance claims are based on actual results.

## Phase 12 — Lab Validation, Security Testing and GitHub Release

Objectives:

- Complete isolated Kali and Ubuntu lab setup.
- Register the Ubuntu source.
- Validate SSH collection.
- Validate SIG-001 through SIG-005.
- Test server downtime.
- Test agent retry.
- Test queue persistence.
- Test checkpoint recovery.
- Test log rotation.
- Test duplicate delivery.
- Test alert grouping.
- Test alert evidence association.
- Test HMAC tampering.
- Test retention behavior.
- Perform security testing.
- Perform regression testing.
- Record true-positive results.
- Record false-positive results.
- Record false-negative results.
- Audit repository for secrets.
- Review Git history.
- Complete README.
- Complete architecture diagrams.
- Add verified screenshots.
- Complete technical documentation.
- Prepare GitHub release.

Acceptance criteria:

- Initial system functionality is demonstrated in the isolated lab.
- Detection results are documented.
- Security tests are documented.
- Known limitations are disclosed.
- No real secrets are committed.
- GitHub documentation reflects actual implementation.

**Milestone 2: Complete Initial Release**

---

# 20. GitHub Documentation Requirements

The repository must provide:

## README.md

Include:

- Project introduction.
- Features.
- Architecture overview.
- Technology stack.
- Installation instructions.
- Lab setup.
- Configuration instructions.
- Screenshots.
- Detection rule examples.
- Testing instructions.
- Known limitations.

## ARCHITECTURE.md

Describe:

- System components.
- Data flow.
- Agent communication.
- Backend processing.
- Detection architecture.
- Network architecture.

## DATABASE_SCHEMA.md

Describe:

- Database tables.
- Relationships.
- Constraints.
- Indexes.
- Migration strategy.

## API_REFERENCE.md

Describe:

- API endpoints.
- Request formats.
- Response formats.
- Authentication.
- Error handling.

## SECURITY.md

Describe:

- Threat model.
- Authentication.
- Secret redaction.
- Input validation.
- Network security.
- Integrity protection.
- Known security limitations.

## TESTING.md

Describe:

- Test environment.
- Detection scenarios.
- Reliability tests.
- Security tests.
- Test results.

## LAB_SETUP.md

Describe:

- Kali configuration.
- Ubuntu configuration.
- Network setup.
- Certificate setup.
- Agent installation.
- Source registration.

Documentation must describe implemented behavior accurately. Planned features must not be presented as completed features.

---

# 21. Final Project Acceptance Criteria

SentinelSIEM will be considered a complete initial release when the following capabilities are implemented and verified:

1. Remote Linux security log collection.
2. Secure agent-to-server communication.
3. Source-specific API key authentication.
4. Persistent agent queue.
5. Checkpoint-based recovery.
6. Mandatory secret redaction before storage.
7. Per-event ingestion acknowledgement.
8. Sanitized raw event storage.
9. Structured event parsing.
10. Event normalization.
11. Duplicate event prevention.
12. SQLite database reliability.
13. HMAC-based event integrity.
14. YAML-based detection rules.
15. SSH brute-force detection.
16. Event correlation.
17. Advanced detection rules.
18. Alert creation and grouping.
19. Alert evidence association through alert_events.
20. Alert history and status management.
21. Incident investigation support.
22. Secure REST API.
23. Analyst authentication and RBAC.
24. Functional SOC dashboard.
25. Operational monitoring and recovery.
26. Isolated lab validation.
27. Security and regression testing.
28. Professional GitHub documentation.

All acceptance criteria must be supported by actual implementation and test results.

---

# 22. Project Development Rules

The project must be implemented phase by phase.

For every phase:

1. Read the relevant requirements in MASTER_BLUEPRINT.md.
2. Inspect the existing repository before making changes.
3. Prepare an implementation plan.
4. Identify required files and dependencies.
5. Implement only the approved phase.
6. Write meaningful automated tests.
7. Run the tests.
8. Review security implications.
9. Update relevant documentation.
10. Report the implementation results.
11. Identify unresolved limitations.
12. Stop and wait for approval before proceeding to the next phase.

Additional rules:

- Do not skip phases.
- Do not implement future phases prematurely.
- Do not create fake functionality.
- Do not use placeholder implementations as completed features.
- Do not introduce unnecessary dependencies.
- Do not expose secrets.
- Do not silently change approved architecture.
- Do not remove working functionality without justification.
- Do not claim tests passed without actually running them.
- Do not claim the project is production-ready merely because it works in a lab.

The actual lab environment is the final verification point for implementation claims.

---

# Final Project Definition

SentinelSIEM is a custom-built, modular, web-based Security Information and Event Management platform that collects security logs from remote Linux systems, securely processes and stores sanitized events, detects suspicious activities, correlates related events, manages evidence-backed security alerts, and supports incident investigation through a professional SOC dashboard.

The initial release focuses on reliable SSH security monitoring, followed by firewall and privilege-escalation monitoring, advanced detection, secure analyst access, operational hardening, and comprehensive lab validation.

The primary objective is to demonstrate practical cybersecurity engineering, SIEM development, Linux security monitoring, detection engineering, secure backend development, and SOC investigation capabilities through a working and documented project.
