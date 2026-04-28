# Customer Portal Phase 1 - Simple Visual Roadmap

This version is written as a visual board. It avoids the detailed project-management language and shows the delivery in plain blocks.

## The Big Idea

```text
PHASE 1 = secure platform foundation + one working page

NOT the full portal.
NOT production rollout.
NOT every future MVP module.
```

## What We Are Building

```text
+----------------------+     +----------------------+     +----------------------+
| 1. Platform Base     | --> | 2. Data Engine       | --> | 3. MDR Threat Page   |
+----------------------+     +----------------------+     +----------------------+
| Cloud Run            |     | SOAR                 |     | BFF APIs             |
| Cloud SQL Postgres   |     | SIEM                 |     | Widget data          |
| GCP KMS              |     | Microsoft Sentinel   |     | Branded frontend     |
| WAF / VPC / DNS      |     | Vertex AI            |     | Customer view        |
+----------------------+     +----------------------+     +----------------------+
```

## What We Are Not Building In Phase 1

```text
+---------------------------+  +---------------------------+  +---------------------------+
| Executive Dashboard       |  | Support Ticket Portal     |  | Reports Page              |
| Operational Overview      |  | MDR Ingestion Page        |  | Threat Hunting Page       |
| MDR Service Health        |  | Threat Intelligence Pages |  | ASM Page                  |
| Customer Admin Console    |  | AI Chatbot                |  | Production Rollout        |
+---------------------------+  +---------------------------+  +---------------------------+
```

## 104 Days In 6 Waves

```text
Day 1                                                                        Day 104
|------------------------------------------------------------------------------|

[ 13d ]  Wave 1  Plan + Delivery Setup
         Architecture, scope, Azure DevOps, repositories, pipelines, boards

        [ 24d ]  Wave 2  Platform Skeleton
                 GCP infrastructure, tenant provisioning, backend API, database

                 [ 20d ]  Wave 3  Security + Access
                          SAML, JWT, RBAC, feature flags, CSP, KMS key service

                          [ 26d ]  Wave 4  Data Engine
                                   outbound orchestration, watcher, SOAR/SIEM/Sentinel/Vertex

                                   [ 16d ]  Wave 5  MDR Threat Overview
                                            BFF widget APIs, data aggregation, frontend integration

                                            [ 5d ]  Wave 6  QA + Handover
                                                    tests, SAST sign-off, documentation, handover
```

## Effort Split

| Wave | Days | Visual Weight | Simple Meaning |
| --- | ---: | --- | --- |
| 1. Plan + Delivery Setup | 13 | `#############` | Make the work controlled before build starts |
| 2. Platform Skeleton | 24 | `########################` | Create the cloud, API, and database foundation |
| 3. Security + Access | 20 | `####################` | Make the portal secure and tenant-aware |
| 4. Data Engine | 26 | `##########################` | Pull data safely from SOAR, SIEM, Sentinel, and Vertex |
| 5. MDR Threat Overview | 16 | `################` | Build the APIs and screen customers will see |
| 6. QA + Handover | 5 | `#####` | Prove it works and hand it over |
| Total | 104 |  | Phase 1 staging release |

## Wave 1 - Plan + Delivery Setup

```text
+----------------------+     +----------------------+     +----------------------+
| Architecture baseline| --> | Azure DevOps setup   | --> | Delivery rules       |
| 6 days               |     | 7 days               |     | PRs, scans, boards   |
+----------------------+     +----------------------+     +----------------------+
```

What gets done:

- Confirm exactly what Phase 1 includes.
- Confirm PostgreSQL as the Phase 1 database.
- Create Azure DevOps repositories, boards, pipelines, branch policies, and wiki.
- Make High/Critical security findings block the build.

Acceptance:

- Scope is agreed.
- Repositories and pipelines are ready.
- PR rules and security gates are active.

## Wave 2 - Platform Skeleton

```text
+----------------------+     +----------------------+     +----------------------+
| GCP tenant shell     | --> | Backend API base     | --> | PostgreSQL schema    |
| 12 days              |     | 6 days               |     | 6 days               |
+----------------------+     +----------------------+     +----------------------+
```

What gets done:

- Build the staging tenant infrastructure.
- Create Cloud Run, Cloud SQL PostgreSQL, VPC, DNS, WAF, KMS, and load balancer path.
- Create backend API runtime, request IDs, error format, logging, routes, and throttling defaults.
- Create database tables and migrations.

Acceptance:

- A staging tenant can be created.
- The app is accessed through the tenant subdomain and WAF path.
- Cloud SQL is private.
- Backend connects to the database.
- Tenant data access is scoped.

## Wave 3 - Security + Access

```text
+----------------------+     +----------------------+     +----------------------+
| Identity             | --> | Tenant controls      | --> | App hardening        |
| SAML / JWT / RBAC    |     | Feature flags        |     | CSP / CORS / KMS     |
+----------------------+     +----------------------+     +----------------------+
```

What gets done:

- Add SAML login.
- Add backend JWT validation.
- Add RBAC permissions.
- Identify the tenant from the customer subdomain.
- Add feature flags.
- Add secure cookies, CORS, HSTS, CSP, dynamic nonces, and KMS-backed secrets.

Acceptance:

- Test users can log in.
- Users only see their own tenant data.
- Users without permission are blocked.
- Secrets come from KMS, not code or config files.
- Security headers and cookies are verified.

## Wave 4 - Data Engine

```text
                +----------------------+
                | Outbound Engine      |
                | retries / rate limit |
                | circuit breakers     |
                +----------+-----------+
                           |
      +--------------------+--------------------+
      |                    |                    |
+-----v------+      +------v------+      +------v------+
| SOAR       |      | SIEM        |      | Sentinel    |
| cases      |      | alerts      |      | KQL data    |
| responses  |      | rules       |      | trends      |
+------------+      +-------------+      +-------------+
                           |
                    +------v------+
                    | Vertex AI   |
                    | MDR insight |
                    +-------------+
```

What gets done:

- Create the shared outbound API engine.
- Add retries, backoff, adaptive rate limiting, circuit breakers, and vendor quotas.
- Store integration health and last successful update.
- Add watcher service for failures, stale data, and API/schema changes.
- Connect to Google SecOps SOAR, Google SecOps SIEM, Microsoft Sentinel, and Vertex AI.

Acceptance:

- Vendor calls use the shared outbound engine.
- Failed vendors do not break the whole portal.
- Stale data is visible.
- Scheduler jobs run in staging.
- Integration data is tenant-scoped.

## Wave 5 - MDR Threat Overview

```text
+----------------------+     +----------------------+     +----------------------+
| Raw integration data | --> | Aggregation layer    | --> | MDR widget APIs      |
+----------------------+     +----------------------+     +----------------------+
                                                               |
                                                               v
                                                     +----------------------+
                                                     | MDR Threat UI        |
                                                     | branded page         |
                                                     +----------------------+
```

What gets done:

- Convert SOAR/SIEM/Sentinel/Vertex data into widget-ready models.
- Build BFF APIs for the MDR Threat Overview widgets.
- Connect the provided frontend design to the BFF APIs.
- Show loading, empty, stale, error, and real data states.

MDR widgets covered:

| Widget Group | Examples |
| --- | --- |
| Performance KPIs | MTTA, MTTI, MTTR, MTTC, SLA percentage |
| Detection posture | Active rules, rules created, rules updated, rules deleted |
| AI insight | Vertex-generated monthly MDR insight |
| Operational workload | Open MDR tickets where available, SOAR resolution overview |
| Top entities | Top accounts, devices, IPs, alerting rules |
| Alert trends | Incident funnel, 12-month alerts, 30-day severity |
| Response activity | Security operations response actions, detection engineering changes |
| Phishing response | Benign, spam, malicious, simulation, top users, subjects, senders |

Acceptance:

- Each widget has a BFF endpoint or a documented unavailable state.
- APIs return only tenant-scoped data.
- Frontend uses APIs, not hardcoded data.
- UI matches the Reliance Cyber design and brand assets.

## Wave 6 - QA + Handover

```text
+----------------------+     +----------------------+     +----------------------+
| Test evidence        | --> | Security sign-off    | --> | Handover pack        |
| app + integrations   |     | zero High/Critical   |     | docs + runbooks      |
+----------------------+     +----------------------+     +----------------------+
```

What gets done:

- Run end-to-end acceptance tests.
- Capture QA logs and validation reports.
- Confirm SAST/dependency scans have zero High/Critical findings.
- Complete deployment, provisioning, decommissioning, key rotation, integration triage, watcher alert, rollback, API, and architecture documentation.

Acceptance:

- Staging demo works end to end.
- Security evidence is available.
- Documentation is in the wiki.
- Any remaining defects are documented.

## Simple Dependency Map

```text
Plan
  |
  v
DevOps + Infrastructure
  |
  v
Backend + Database
  |
  +------------+
  |            |
  v            v
Identity     Security + KMS
  |            |
  +-----+------+
        |
        v
Outbound Data Engine
        |
        v
SOAR / SIEM / Sentinel / Vertex
        |
        v
MDR BFF APIs
        |
        v
MDR Threat Overview UI
        |
        v
QA + Handover
```

## Final Acceptance Checklist

| Area | Must Be True |
| --- | --- |
| Infrastructure | Staging tenant can be created and removed using IaC/scripts. |
| Access path | Tenant app is accessed through subdomain and WAF/load balancer. |
| Identity | SAML, JWT, RBAC, tenant context, and feature flags work. |
| Backend | APIs have request IDs, logging, error format, throttling, and validation. |
| Database | PostgreSQL schema and migrations are version-controlled and automated. |
| Tenant isolation | Users cannot access another tenant's data. |
| Secrets | External API credentials come from KMS. |
| Security | CORS, HSTS, secure cookies, CSP, and nonces are verified. |
| Data engine | Rate limits, retries, backoff, circuit breakers, and quotas are active. |
| Health | Last success, failures, stale data, and circuit states are tracked. |
| Integrations | SOAR, SIEM, Sentinel, and Vertex run in staging. |
| MDR page | Widgets are powered by BFF APIs and tenant data. |
| DevOps | Repos, boards, pipelines, policies, SAST gates, and docs exist. |
| Sign-off | No High/Critical SAST or dependency findings remain. |
| Handover | QA logs, test evidence, runbooks, architecture notes, and API docs are delivered. |

## Main Risks

| Risk | Control |
| --- | --- |
| Later MVP features get pulled into Phase 1 | Keep the out-of-scope list visible and reject anything not needed for foundation or MDR Threat Overview. |
| Database confusion between PostgreSQL and MySQL | Record PostgreSQL as the Phase 1 decision. |
| Test integration credentials arrive late | Start with API contracts and mock payloads, but do not accept integration stories until real test calls work. |
| CSP/nonces break the frontend | Test CSP with a thin UI slice before finishing the whole page. |
| Vendor APIs fail or throttle | Use rate limiting, retries, circuit breakers, health store, and watcher service. |
| Tenant isolation fails | Require tenant-scoped tests, host-header validation, KMS per tenant, and WAF/subdomain checks. |

## Inputs Needed From Reliance Cyber

| Input | Needed For |
| --- | --- |
| Architecture approval | Start build with clear scope |
| Azure DevOps access | Repos, boards, pipelines |
| GCP staging access | Infrastructure and deployment |
| DNS and customer IP ranges | Tenant subdomain and WAF allowlist |
| Test tenant and users | Identity, RBAC, tenant tests |
| SAML IdP metadata | Authentication |
| SOAR, SIEM, Sentinel credentials | Data polling |
| Vertex AI details | Monthly MDR insight |
| Alert names, rule names, sample payloads | Correct widget mapping |
| Frontend design files and brand assets | MDR page implementation |
