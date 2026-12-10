# PWMS — Go-Live Readiness Evidence Report

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 02 — Go-Live Readiness Evidence Report (body of proof)
**Version:** 1.7
**Date:** 10 December 2026
**Status:** Pre-cutover evidence retained; live verification and CI run added
**Owner:** PWMS Technical Lead
**Classification:** Internal — Official
**Baseline:** commit `00d39d2990a83b9c7a9d0d481d77ce8617e3df6f` (`main`), application version `0.1.0`

---

## 1. Purpose, scope and audience

This report is the **body of proof** supporting the go-live decision. It answers
three questions for every material claim:

1. **What was required?** (requirement or control)
2. **How is it implemented?** (design and code location)
3. **How was it verified, and what was the result?** (test, check or manual
   evidence)

It covers the IRPD release scope: the workflow engine and four legislative
instruments, the Events/Meetings workflow, identity and organisation data,
referrals, auditing, documents, alerts and email, reporting and sharing, the
partner API, and the operational controls needed to run the service.

It does **not** cover: Motions and Questions (not built), SharePoint version
restore/pinning (not built), load/performance testing (not performed), or a
penetration test (not performed). Those are recorded as exclusions or gaps in §14.

Audience: the Business Owner, Project Sponsor, ICT governance, security,
internal audit, and the deployment and operations teams.

---

## 2. Readiness statement

> **Conditionally ready.**
>
> The release meets the agreed functional scope and passes the automated quality
> gates that can be reproduced on the evidence host. The security, audit and
> operational controls are implemented and described below. Go-live is
> recommended **only after** the six conditions in the
> [Executive Summary §8](./01%20Executive%20Summary.md)
> are met and signed.

The report distinguishes four evidence states throughout:

| State | Meaning |
| --- | --- |
| **Met — verified** | Implemented and exercised by an automated or reproducible check |
| **Met — configured** | Implemented and present in configuration, but depends on a production value or manual step |
| **Partial** | Implemented with a known limitation or dependency |
| **Not yet evidenced** | Not implemented, not tested, or no reproducible evidence on this host |

> **Post-cutover addendum (10 December 2026).** The service is live at
> <https://workflows.parliament.gov.za/>. The pre-cutover readiness evidence in
> this report is retained unchanged; the observed production evidence is added in
> [Document 10](./10%20Live%20Service%20Verification%20Record.md) and summarised
> in §3.2 (E-08). The readiness statement above describes the position at the
> baseline review, not the current service status.

---

## 3. Evidence methodology and baseline

### 3.1 Baseline

| Item | Value |
| --- | --- |
| Repository | `/opt/pwms` |
| Branch | `main` |
| Commit | `00d39d2990a83b9c7a9d0d481d77ce8617e3df6f` |
| Commit date | 10 December 2026 |
| CI run | #197 (`48537528013`) — **success** |
| Latest CI-verified commit | `c35294bb84e959b8a1d1d5ab8e120094acf3ab05` — CI run #202 (`48563230669`) and CodeQL run #32 (`48563230144`), both **success** |
| Application version | `0.1.0` (`pyproject.toml`) |
| Django | 6.1.3 |
| Python (evidence host) | 3.15.2 |
| Database | PostgreSQL (version reported by the live schema: 18.6) |
| Evidence date | 10 December 2026 |
| Evidence host OS | Linux |

### 3.2 Commands executed

All commands were run from the repository root with the project virtual
environment. The results below are the observed output, not a target.

| # | Command | Observed result |
| --- | --- | --- |
| E-01 | `.venv/bin/python manage.py check` | `System check identified no issues (0 silenced).` |
| E-02 | `DEBUG=False SECURE_SSL_REDIRECT=True .venv/bin/python manage.py check --deploy` | `System check identified no issues (0 silenced).` |
| E-03 | `.venv/bin/python manage.py makemigrations --check --dry-run` | `No changes detected` |
| E-04 | `.venv/bin/ruff check src/pwms` | `All checks passed!` |
| E-05 | `.venv/bin/ruff format --check src/pwms` | `330 files already formatted` |
| E-06 | `.venv/bin/python manage.py test <24 labels>` | `Ran 1227 tests in 550.581s` — `OK` (summary: [evidence/test-suite-2026-12-10.txt](./evidence/test-suite-2026-12-10.txt)) |
| E-07 | `manage.py check --deploy` with the current local `.env` | Two warnings: `security.W008` (`SECURE_SSL_REDIRECT` not True) and `security.W018` (`DEBUG` True) — expected for a local checkout; cleared by E-02 |
| E-08 | Live production probes (Document 10, 10 Dec 2026 09:33 UTC) | HTTPS login `200`; HTTP→HTTPS `301`; root `302` to sign-in; TLS valid; CSP/DENY/nosniff present; HSTS absent (O-01); API docs `200` |
| E-09 | GitHub Actions CI run #197 on `00d39d2` | `success` — Lint (ruff), Migrations up to date, and Tests (Python 3.15) all passed |
| E-10 | Dependency audit after regenerating `requirements.txt` | `uv audit --locked`: **0 vulnerabilities** in 90 packages; OSV scan: **0**; `pip-audit`: **no known vulnerabilities** |
| E-11 | Local CodeQL 2.27.6 rerun after code fixes (default + extended suites) | Python: **0**; GitHub Actions: **0**; tracked JavaScript: **0** |
| E-12 | CSP/`simpleline.js` remediation | `eval()` removed; parser unit checks pass; no `eval`/`new Function` remains in tracked JavaScript |
| E-13 | GitHub Actions CI run #202 on `c35294b` | `success` — requirements-freshness, OSV dependency audit, Lint (ruff), Migrations up to date and Tests (Python 3.15) all passed; no annotations ([evidence](./evidence/ci-run-202-codeql-32-2026-12-10.txt)) |
| E-14 | Hosted CodeQL run #32 on `c35294b` | `success` — Analyze (python), Analyze (javascript-typescript) and Analyze (actions) all completed |

The exact test label set for E-06 is:

```text
pwms.tests_api pwms.tests_attachments pwms.tests_authentication
pwms.tests_bill_folders pwms.tests_detail pwms.tests_detail_actions
pwms.tests_messages pwms.tests_notifications pwms.tests_referral_access
pwms.tests_referrals pwms.tests_reports pwms.tests_reset_groups
pwms.tests_reset_site_members pwms.tests_state_colors pwms.tests_transitions
pwms.tests_bill_webhooks pwms.tests_groups pwms.tests_management_commands
pwms.tests_meetings pwms.tests_notification_audience pwms.tests_workflow_share
```

### 3.3 Test-environment limitation

**Resolved by the Python 3.15.2 upgrade.** The evidence host previously ran
Python `3.15.0b1`, where collecting `pwms.tests` or `pwms.tests_executive`
imported `pwms.management.commands.sync_base` → `oracledb` and segfaulted in the
native extension. On **Python 3.15.2**, `import oracledb` succeeds
(`oracledb 26.2.0`) and both labels collect and run normally.

On 10 December 2026 the full suite executed **1,227 tests in 550.581 s**, all
passing. The repository now contains **1,227 test methods** across all test
files; no label is excluded locally. CI remains the authoritative full-suite gate
on its own Python 3.15 toolchain (with `redis:7` and `postgres:16` services).
**R-07 is closed** in the [Risk Register](./05%20Risk%20and%20Issue%20Register.md).

### 3.4 What counts as evidence

- **Automated evidence:** test results, system checks, lint/format results,
  migration drift checks, CI configuration.
- **Configuration evidence:** settings, service units, scripts and deployment
  files in the repository.
- **Documentary evidence:** runbooks, UAT forms, training material and API guides.
- **Manual evidence:** a named person records the observation, date and result in
  the deployment checklist or sign-off record.

No claim in this report relies on an unrecorded verbal assurance.

---

## 4. Requirements traceability

### 4.1 Business requirements

| ID | Requirement | Implementation | Verification evidence | Status |
| --- | --- | --- | --- | --- |
| BR-01 | Maintain current people, groups, roles and memberships from the ERP and the curated group tree | `pwms.models.users`, `groups`, `permissions`; `membership/resolver.py`; `sync_users_oracle`, `seed_structure`, `validate_memberships` | `tests_authentication`, `tests_groups`, `tests_reset_groups`, `tests_management_commands`; management-command documentation | **Met — verified** for tested paths; Oracle sync coverage is partial (see R-05) |
| BR-02 | Delegation report lifecycle, including the BR02.8 stages and ATC update | `DelegationReport`, seeded `WorkflowType`; `DelegationReportUpdate`; guards on ATC event | `tests_transitions`, `tests_detail`, `tests_detail_actions`; Functional Design §3 | **Met — verified** |
| BR-03 | International resolution lifecycle, optionally nested under a report | `InternationalResolution`; seeded machine | `tests_transitions`, `tests_detail`; Functional Design §3.1 | **Met — verified** |
| BR-04 | International agreement lifecycle | `InternationalAgreement`; seeded machine | `tests_transitions`, `tests_detail`; Functional Design §3.1 | **Met — verified** |
| BR-05 | Bill lifecycle, versions and public-facing status | `Bill`, `BillVersion`, `PublicStatus`; Bill tracker and webhook | `tests_bill_folders`, `tests_bill_webhooks`, `tests_detail`; Functional Design §3.1 | **Met — verified** |
| BR-06 | Meetings/Events workflow with calendar, agenda, minutes and attendance | `Meeting`, `MeetingAttendance`; calendar views; import/export | `tests_meetings`; Meetings Import & Export guide | **Met — verified** |
| BR-07 | Only the right people may view, edit or move a record | `WorkflowGroupAccess`, `WorkflowRolePermission`, `WorkflowStatePermission`; `services/permissions.py` | `tests_transitions`, `tests_referral_access`, `tests_workflow_share`, permission tests | **Met — verified** |
| BR-08 | Referrals with deadlines, responses and access scoping | `WorkflowReferral`, `WorkflowEvent`, `check_referral_deadlines` | `tests_referrals`, `tests_referral_access`, `tests_management_commands` | **Met — verified** |
| BR-09 | Complete, reliable audit history | `auditlog`, `TransitionLog`, `WorkflowEvent`; merged timeline | `tests` audit suites, `tests_detail`; Functional Design §5 | **Met — verified** |
| BR-10 | Alerts and email that tell the right people, with a durable log | `Notification`, `NotificationRule`, dispatch modules, background task | `tests_notifications`, `tests_notification_audience`, `tests_messages` | **Met — verified** |
| BR-11 | Documents stored beside records with version history | `Attachment`, `AttachmentVersion`; SharePoint service | `tests_attachments`; SharePoint Sync guide | **Met — verified**; restore/pinning partial (R-04) |
| BR-12 | Permission-scoped reporting, exports, formal documents and sharing | `reporting/` builder, exports, instruments, shares | `tests_reports`; Functional Design §8 | **Met — verified** |
| BR-13 | Read-only partner API with scoped, throttled access | `pwms/api/`; Ninja endpoints; tokens, scopes, usage log | `tests_api`; API Reference; partner user guides | **Met — verified** |
| BR-14 | Administration and data operations | Django admin; 32 management commands | `tests_management_commands`; Management Commands guide | **Met — verified** |
| BR-15 | Users trained and the system accepted | Training Manual, Induction Plan, Quick Reference, UAT pack | Documents exist; **UAT results not yet recorded** | **Partial — UAT pending** |

### 4.2 Non-functional requirements

| ID | Requirement | Implementation / position | Evidence | Status |
| --- | --- | --- | --- | --- |
| NFR-01 | Secure authentication and transport | AD/LDAP with local fallback; TLS redirect; HSTS; secure cookies; CSP; frame denial | `check --deploy` clean with production flags; settings review | **Met — configured** (production values required) |
| NFR-02 | Protect sensitive personal data | ID numbers encrypted with Fernet + keyed HMAC; access controlled; audit | `settings.py`, `User.set_idno`, tests; no plaintext ID field | **Met — verified** |
| NFR-03 | High availability | Single application host in the current design; no HA claim | Architecture review | **Not yet evidenced** — single-host risk R-06 |
| NFR-04 | Performance | Gunicorn sync workers (`2 × CPU + 1`), PostgreSQL, Redis cache; no load test | `gunicorn_config.py`; no load-test result | **Not yet evidenced** — measure in hypercare |
| NFR-05 | Scalability | Stateless web workers; shared Redis; PostgreSQL primary; SharePoint for files | Architecture review | **Partial** — horizontal scale needs shared static/media and session strategy |
| NFR-06 | Recoverability | Backup/restore procedure required; no automated backup in repo | Deployment checklist; restore rehearsal pending | **Not yet evidenced** — condition C5 |
| NFR-07 | Auditability | Append-only event log, transition log, CRUD audit, outbound-email log | Test suites and model design | **Met — verified** |
| NFR-08 | Operability | systemd units, worker supervisor, log rotation, 32 commands, runbooks | Repository files; Management Commands | **Met — configured**; logrotate unit-name mismatch (R-08) |
| NFR-09 | Maintainability | Single `pwms` package; split views/models/admin/forms/API; ruff clean; 1,227 test methods | `ruff`, test inventory, `TODO.md` | **Met — verified** |
| NFR-10 | Compatibility | Server-rendered Bootstrap 5 + HTMX; modern browser assumed | Templates/static; no formal browser matrix | **Partial** — browser matrix not recorded |
| NFR-11 | Accessibility | Not formally assessed | — | **Not yet evidenced** — out of scope for this release |
| NFR-12 | Data retention | Not formally defined in the repository | — | **Not yet evidenced** — policy owner required |

---

## 5. Functional evidence by capability

### 5.1 Identity and organisation management

**Implementation.** `User` (custom `AUTH_USER_MODEL`), hierarchical `Group`
(MPTT), `Role`, `GroupMembership` with start/end dates and soft deletion.
Active Directory is authoritative for credentials; the local backend provides a
break-glass path. Authorisation stays with `Role`/`GroupMembership`, not AD.

**Evidence.** `tests_authentication` exercises AD sign-in and fallback;
`tests_groups`, `tests_reset_groups`, `tests_reset_site_members` exercise group
and membership behaviour; `tests_executive` covers executive-branch identity
rules (not collected locally — see §3.3). The group hierarchy and resolver are
documented in the [Group Overhaul Checklist](../Group%20Overhaul%20Checklist.md).

**Result.** Met — verified for tested paths. Oracle sync remains the soft spot:
unresolved organisation pairs are left untouched rather than forced (R-05).

### 5.2 Workflow engine and instruments

**Implementation.** `WorkflowType` owns `State` and `Transition`; concrete
instruments store only `workflow_type` and `current_state`. Guards include
required events, no-open-referrals, all-children-closed and field-set
conditions. Transitions write a `TransitionLog`, are captured by `auditlog`, and
raise alerts.

**Evidence.** `tests_transitions` (13 tests in isolation; included in the 1,227),
`tests_detail`, `tests_detail_actions`, `tests_referrals`; the seeded machines are
documented in Functional Design §3.1. The four instruments and the Meeting
workflow are present in `models/workflows/instruments.py` and
`models/meetings.py`.

**Result.** Met — verified.

### 5.3 Access control (RBAC)

**Implementation.** Three layers per instance:
`WorkflowGroupAccess` (can this group access the record at all?),
`WorkflowRolePermission` (what may this role do?), and
`WorkflowStatePermission` (what may be done in this state?). One
`PermissionResolver` is shared by the UI and API. Creation is gated at the type
level by `WorkflowType.can_create` and `create_roles`. Referrals grant view/edit
but explicitly **not** transition.

**Evidence.** `tests_transitions`, `tests_referral_access`,
`tests_workflow_share`, `tests_permissions` (inside `pwms.tests`), and the
negative cases in the view tests. The design is stated in Functional Design §4.

**Result.** Met — verified. Automated negative tests exist for forbidden
transitions and cross-referral answering; the API permission matrix would benefit
from more outright-negative cases (NFR-09 observation).

### 5.4 Audit and history

**Implementation.** `auditlog` records create/update/delete with actor and field
diffs; `TransitionLog` records semantic moves; `WorkflowEvent` is append-only.
The record Timeline merges all three, newest first. Audit history is intentionally
not exposed through the external partner API.

**Evidence.** `tests_detail`, the audit suites in `pwms.tests`, and the model
design. A sample `auditlog_logentry` table is present in the local schema dump.

**Result.** Met — verified.

### 5.5 Alerts, notifications and email

**Implementation.** `Notification` backs both the navbar bell and the
append-only outbound-email log. Audience is resolved per event and per named
group, with a stored reason on every row. Delivery is queued through
`django-background-tasks`; explicit shares send inline. Failed sends retain the
error and attempt count. Users can mute channels, but never widen them.

**Evidence.** `tests_notifications`, `tests_notification_audience`,
`tests_messages`, `tests_management_commands` (deadline reminders and scheduled
shares). Background-task entry points are in `pwms/tasks.py`.

**Result.** Met — verified. Operational dependency: the worker must run (R-03).

### 5.6 Documents (SharePoint)

**Implementation.** `Attachment` is a generic FK to any workflow instance; files
stay in SharePoint. Version history is mirrored into `AttachmentVersion` on
demand. Attach/detach/revise emit `document-*` events.

**Evidence.** `tests_attachments`; SharePoint Sync guide; Graph client in
`utils/sharepoint.py`. Access is gated twice: record RBAC and SharePoint site
membership.

**Result.** Met — verified for attach/link/version/download. Restoring a
superseded version and pinning “the version tabled” are **not** built (R-04).

### 5.7 Reporting, exports and sharing

**Implementation.** A permission-scoped report builder over all registers, with
filters, HTMX preview, xlsx/pdf/html/csv exports, per-instrument documents,
token-addressed read-only shares, optional expiry and scheduled delivery. Every
figure is computed from the same `visible_instances` queryset as the lists.

**Evidence.** `tests_reports`; Functional Design §8. The PDF/HTML export uses
WeasyPrint and the same document model, so screen and file do not drift.

**Result.** Met — verified. A share re-renders the creator's figures, so a link
cannot widen access.

### 5.8 Meetings / Events workflow

**Implementation.** `Meeting` and `MeetingAttendance`; month/week/day calendar;
agenda rich text (sanitised), minutes status, attendance register, CSV/XLSX
import/export, JSON feed.

**Evidence.** `tests_meetings`; Meetings Import & Export guide. Rich-text
sanitisation is covered by tests for script removal, event handlers and unsafe
URLs.

**Result.** Met — verified.

### 5.9 Partner API

**Implementation.** Django-Ninja API under `/api/v1/`; app clients with hashed
secrets, 60-minute access tokens, rotating 24-hour refresh tokens, scopes for
users/groups/memberships/bills, usage logging, per-key throttling, IP-scoped token
throttle and OpenAPI/Swagger docs. The previous DRF API is retired.

**Evidence.** `tests_api`; [API Reference](../API%20Reference.md); partner
[Bills API User Guide](../Bills%20API%20User%20Guide.pdf) and
[Users API User Guide](../Users%20API%20User%20Guide.pdf). Throttling is exact
across workers when `REDIS_URL` is set; it fails open with a logged error if
Redis is unreachable.

**Result.** Met — verified. Initial partner registrations (Parking System, Main
Website, eNominations) are documented as seeded; secrets must be issued by
rotation in production.

### 5.10 Administration and data operations

**Implementation.** Django admin for users, groups, roles, memberships, workflow
definitions, SharePoint mirror and the read-only notification log; 32 management
commands for Oracle sync, SharePoint sync, group seeding, bill versions, meetings,
notifications, diagrams and maintenance.

**Evidence.** `tests_management_commands`; [Management Commands](../Management%20Commands.md).
The command inventory is reproduced in §8.4.

**Result.** Met — verified.

---

## 6. Security and privacy evidence

### 6.1 Control evidence

| ID | Control | Implementation | Evidence | Status |
| --- | --- | --- | --- | --- |
| SC-01 | Directory authentication | `GracefulLDAPBackend` then `FallbackModelBackend`; LDAP inert unless configured | `tests_authentication`; settings review | **Met** |
| SC-02 | Login-required by default | `SiteLoginRequiredMiddleware`; public pages opt out explicitly | `settings.py`; page tests | **Met — verified** |
| SC-03 | Least-privilege authorisation | Three-layer RBAC; one resolver; referrals do not confer transition | RBAC test suites | **Met — verified** |
| SC-04 | Transport encryption | `SECURE_SSL_REDIRECT` (env), `SECURE_PROXY_SSL_HEADER` for DEV/PROD | `check --deploy` clean when set True | **Met — configured**; must be True in production |
| SC-05 | HSTS | 1 year, include subdomains, preload | `settings.py`; deploy check | **Met — configured** |
| SC-06 | Secure cookies | `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `HttpOnly`, `SameSite=Lax` | `settings.py` | **Met — configured** |
| SC-07 | Content Security Policy | `django-csp`; strict policy outside DEBUG | `settings.py`; deploy check | **Met — configured**; `script-src-attr 'unsafe-inline'` is a temporary exception |
| SC-08 | Clickjacking / MIME sniffing | `X_FRAME_OPTIONS=DENY`, `SECURE_CONTENT_TYPE_NOSNIFF`, `SECURE_BROWSER_XSS_FILTER` | `settings.py` | **Met — configured** |
| SC-09 | CSRF protection | Django CSRF middleware; `CSRF_TRUSTED_ORIGINS` per `SERVER` | `settings.py`; forms | **Met — configured** |
| SC-10 | Sensitive data at rest | ID numbers stored as encrypted value + keyed HMAC; no plaintext field | `User.set_idno`; model review | **Met — verified** |
| SC-11 | Secret management | Secrets read from environment / `/etc/pwms/pwms.env`; `.env` git-ignored | `settings.py`; `.gitignore` | **Met — configured**; no secret scanner (R-09) |
| SC-12 | API authentication | Hashed client secrets; signed short-lived access tokens; rotating refresh tokens | `tests_api`; `api/tokens.py` | **Met — verified** |
| SC-13 | API abuse control | Per-key fixed-window throttle; token-endpoint IP throttle; usage log; `429` + `Retry-After` | `tests_api`; Redis-backed cache | **Met — verified** |
| SC-14 | Audit trail | CRUD, transitions, domain events, document events | Test suites; timeline | **Met — verified** |
| SC-15 | Outbound email accountability | Append-only `Notification` / `ReportShare`; envelope snapshot; read-only admin | `tests_notifications`, `tests_reports` | **Met — verified** |
| SC-16 | Upload limits | `FILE_UPLOAD_MAX_MEMORY_SIZE = 50 MB`; SharePoint holds content | `settings.py` | **Met — configured** |
| SC-17 | Directory transport validation | LDAP connection sets `OPT_X_TLS_REQUIRE_CERT = ALLOW` | `settings.py` | **Partial** — certificate validation is relaxed (R-10) |
| SC-18 | Dependency vulnerability scanning | Not configured | — | **Not yet evidenced** (R-09) |
| SC-19 | Secret scanning | Not configured | — | **Not yet evidenced** (R-09) |
| SC-20 | Penetration test | Not performed | — | **Not yet evidenced** — risk acceptance required |
| SC-21 | Backup confidentiality | Not defined in repository | — | **Not yet evidenced** — checklist item |
| SC-22 | Service least privilege | Units run as `admgelie`; `NoNewPrivileges`, `PrivateTmp`; no dedicated service user | `pwms.service`, `pwms-tasks.service` | **Partial** — recommend a dedicated `pwms` account |
| SC-23 | Admin protection | Django admin requires staff/superuser; session auth | `settings.py`, admin tests | **Met**; MFA not evidenced |
| SC-24 | Password policy (local accounts) | Four Django validators | `settings.py` | **Met** |
| SC-25 | Session security | Secure/HttpOnly/SameSite cookies; server-side sessions | `settings.py` | **Met — configured** |

### 6.2 Security observations for the go/no-go decision

1. **`DEBUG` must be `False` and `SECURE_SSL_REDIRECT` must be `True` in
   production.** The current local `.env` has `DEBUG=True`; `check --deploy`
   correctly warns. With production flags the check is clean (E-02).
2. **The AD/LDAP connection does not validate the server certificate.** This is
   acceptable only on a controlled internal network with a trusted path to the
   directory. Prefer a certificate-validating LDAPS/STARTTLS configuration where
   the directory supports it.
3. **CSP still permits inline script attributes** (`script-src-attr
   'unsafe-inline'`) as a documented temporary measure. This is weaker than a
   nonce-only policy. It should be removed after the remaining inline handlers
   are rewritten.
4. **No dependency or secret scanning is configured.** A `pip-audit` and a
   secret scanner should be added to CI before the first post-go-live release.
5. **A full local database dump (`local_pwms.sql`, ~11 MB) and a referral CSV
   exist on the host.** Both are git-ignored, but they contain operational data.
   They must be removed or secured after use, and must never be copied into a
   release artefact.
6. **The service account is `admgelie`.** A dedicated, non-login `pwms` service
   account with access only to the checkout, `.env`, `logs/` and `media/` is
   preferable.

---

## 7. Technical quality evidence

### 7.1 Automated gates

| Gate | Command | Result | Enforcement |
| --- | --- | --- | --- |
| Django checks | `manage.py check` | Pass | Local/CI |
| Production checks | `check --deploy` with production flags | Pass | Deployment checklist |
| Schema drift | `makemigrations --check --dry-run` | Pass | CI hard gate |
| Lint | `ruff check src/pwms` | Pass | CI hard gate |
| Format | `ruff format --check src/pwms` | Pass | CI hard gate |
| Tests | 24 labels | 1,227 passed | Full local suite and CI |
| CI run | GitHub Actions #197 on `00d39d2` and #202 on `c35294b` | Success | Lint, migrations, dependency audit and tests |
| CodeQL | Hosted run #32 on `c35294b` | Success | Python, JavaScript/TypeScript and Actions analyses |
| Migration apply | `migrate --no-input` | Configured in CI | CI hard gate |

The CI workflow is [`.github/workflows/ci.yml`](../../../../.github/workflows/ci.yml).
It installs from `uv.lock` with `uv sync --frozen`, starts PostgreSQL 16 and
Redis 7, and runs lint, migration and test jobs. The `Makefile` exposes the same
gates locally (`make lint`, `make migrate-check`, `make test`, `make coverage`,
`make check`).

### 7.2 Test inventory

| Measure | Count |
| --- | --- |
| Test methods across the suite | 1,227 |
| Test classes | 174 |
| Test modules / labels | 24 |
| Tests executed locally | 1,227 |
| Tests not collected locally | None — full suite runs on Python 3.15.2 |

Test coverage is measured in CI (`coverage run --source=pwms`) and uploaded as an
artefact, but **no coverage percentage is claimed here** and `fail_under` is not
enforced. The checked-in `.coverage` file references a developer path and cannot
be reported on this host. Enforcing coverage is an outstanding engineering item
in [`TODO.md`](../../../../TODO.md).

### 7.3 Schema and migrations

- **73 migration files** (`src/pwms/migrations/0*.py`).
- Data backfills exist (for example, the owner-group grant migrations and the
  email-envelope backfill).
- `makemigrations --check` is clean.
- There are **no automated migration reversibility tests**. The project’s stated
  development position is that the schema can be dropped and recreated in
  development; production rollback should prefer **restore from backup** over
  reverse migration (see the deployment checklist).

### 7.4 Dependency and build posture

- Dependencies are pinned in `uv.lock`; CI installs with `uv sync --frozen`.
- `requirements.txt` is a generated export of `uv.lock`. CI regenerates it and
  fails if the committed export differs, so Dependabot never scans stale pins.
- `uv audit --locked` runs in CI against OSV. On 10 December 2026 it reported
  **0 vulnerabilities in 90 packages** after the stale export was regenerated
  (see [dependency audit evidence](./evidence/dependency-audit-2026-12-10.txt)).
- `python-ldap` has no wheels and requires `libldap2-dev libsasl2-dev python3-dev
  build-essential` on every build host. This is documented in the CI workflow and
  must be in the deployment prerequisites.
- WeasyPrint requires system libraries (Cairo/Pango family); the host must have
  them for PDF exports.
- Graphviz is required only when generating workflow diagrams.
- There is no separate lockfile-drift check and no dependency vulnerability scan
  (R-09).

---

## 8. Operational readiness evidence

### 8.1 Runtime topology

```text
Browser / partner system
        │  HTTPS
        ▼
TLS-terminating reverse proxy (not in repository; host responsibility)
        │  HTTP 127.0.0.1:8000
        ▼
Gunicorn (sync workers, 2 × CPU + 1, 30 s timeout)
        │
        ├── PostgreSQL (primary data store)
        ├── Redis (shared throttle counters; optional but required for exact limits)
        ├── SMTP relay (alert and share email)
        ├── Active Directory (credentials)
        ├── Microsoft Graph / SharePoint (documents)
        └── Oracle ERP (synchronisation source)
```

The reverse proxy is **not** managed by this repository, but a reference
configuration is provided at `deploy/nginx/pwms.conf.example`. It must serve
`/static/` from `staticfiles/` and `/media/` from `media/`, terminate or preserve
the forwarded protocol header (`X-Forwarded-Proto: https`), send HSTS, disable
`server_tokens`, and proxy to Gunicorn. This is a deployment prerequisite.

### 8.2 Service supervision

| Unit / script | Purpose | Evidence |
| --- | --- | --- |
| `pwms.service` | Gunicorn web application | `ExecStart=/opt/pwms/start_pwms.sh`; `Restart=always`; `EnvironmentFile=/etc/pwms/pwms.env`; `NoNewPrivileges`, `PrivateTmp` |
| `pwms-tasks.service` | Background task worker | `ExecStart=/opt/pwms/start_process_tasks.sh` → `manage.py process_tasks`; `Restart=always`; after `pwms.service` |
| `run_worker.sh` | Alternative supervisor for the worker | Forwards SIGTERM/SIGINT, restarts after a crash |
| `logrotate/pwms` | Daily rotation, 14 copies, compression | See observation R-08 |
| `my-systemd.pp` / `.te` | SELinux policy for the host | Allows `init_t` to read the script and home paths used by the units |

**Observation R-08:** the logrotate `postrotate` command references
`pwms-web.service` and `pwms-worker.service`, while the units in the repository
are named `pwms.service` and `pwms-tasks.service`. Because the command ends in
`|| true`, the mismatch is silent. Align the names (or the installed unit names)
before relying on log reopening after rotation.

### 8.3 Periodic jobs

| Job | Mechanism | Required? |
| --- | --- | --- |
| Alert email delivery | Worker task `deliver_notification_email` | Yes — otherwise alerts never send |
| Bill update webhook | Worker task `post_bill_update` | Yes if the webhook is enabled |
| Scheduled report shares | Worker task `deliver_scheduled_report_shares` | Yes if scheduling is used |
| Referral deadline reminders / expiry | `check_referral_deadlines` on a systemd timer (hourly recommended) | Yes for referral SLAs |
| Oracle and SharePoint synchronisation | Management commands on a schedule owned by operations | Per integration policy |

The worker and timer are conditions C4 in the executive summary.

### 8.4 Management-command inventory

There are **32** commands. The operational set includes:

- **Synchronisation:** `sync_users_oracle`, `sync_groups_oracle`,
  `sync_roles_oracle`, `sync_type_group_access`, `sync_base`.
- **SharePoint:** `populate_sites`, `reset_site_members`.
- **Groups and structure:** `seed_structure`, `seed_executive`,
  `audit_group_mapping`, `compare_org_hierarchy`, `validate_memberships`,
  `show_workflow_hierarchy`, `generate_group_tree`, `import_groups`,
  `reset_groups`, `fix_missing_group_access`, `audit_workflow_access`.
- **Workflow definitions:** `export_workflow_type`, `import_workflow_type`,
  `import_states`, `generate_diagrams`.
- **Bills, places and meetings:** `import_bill_versions`,
  `seed_parliament_bills`, `import_meetings`, `seed_meetings`, `load_places`.
- **Notifications and reports:** `check_referral_deadlines`,
  `send_scheduled_report_shares`.
- **Maintenance and testing:** `build_uat_workbook`, `seed_demo_data`,
  `scrape_parliament_committees`.

The authoritative list and usage are in [Management Commands](../Management%20Commands.md).

### 8.5 Logging and observability

- Application log: `logs/pwms.log` (file handler) plus console.
- Gunicorn: `/var/log/pwms/gunicorn/access.log` and `error.log`.
- Worker: `/var/log/pwms/process_tasks/process_tasks.log`.
- systemd: `journalctl -u pwms.service` / `pwms-tasks.service`.
- API usage: `ApiUsageLog` rows, including status, duration, IP, user agent and
  throttle flag.
- Email delivery: `Notification` rows with status, attempts and error.
- Queue: `background_task` rows (pending, locked, failed) — no dedicated
  dashboard or dead-letter view (R-11).

**Minimum monitoring for go-live:** service active state, HTTP 200 on the login
page, worker heartbeat (a processed test task), database connectivity, Redis
connectivity, disk space, error-log rate, failed `Notification` count, and
overdue referral count.

### 8.6 Backup and restore

There is **no automated backup** in the repository. The deployment checklist
requires:

- a pre-deployment `pg_dump` (custom format) and a copy of `media/`;
- a copy of `/etc/pwms/pwms.env` stored in the approved secret store;
- a restore rehearsal into a non-production database;
- a documented retention period and off-host copy.

A restore rehearsal is condition C5. Until it is done, NFR-06 is **not yet
evidenced**.

---

## 9. Integration evidence

| Integration | Direction | Implementation | Evidence | Status |
| --- | --- | --- | --- | --- |
| Active Directory | Inbound auth | `django-auth-ldap`, `GracefulLDAPBackend` | `tests_authentication`; settings | **Met — verified**; certificate validation relaxed (R-10) |
| Local fallback | Inbound auth | `FallbackModelBackend`, break-glass superuser | `tests_authentication` | **Met — verified** |
| Oracle ERP | Inbound sync | `oracledb`; `sync_*` commands; resolver + `group_aliases.csv` | Command docs; full suite collects locally on Python 3.15.2 (R-07 closed) | **Partial** — coverage depends on alias completeness (R-05) |
| SharePoint / Graph | Outbound files | `httpx` + Graph token; `populate_sites`; attachments | `tests_attachments`; SharePoint Sync guide | **Met — verified**; site membership manual (R-12) |
| SMTP | Outbound email | SMTP backend in PROD; console/local in DEV | `tests_notifications`; settings | **Met — configured**; relay must be tested |
| Redis | Shared cache | Django Redis cache; atomic throttle counters | `tests_api`; CI redis service | **Met — verified**; fail-open if unavailable |
| Partner API consumers | Inbound API | App keys, scopes, tokens, usage log | `tests_api`; partner guides | **Met — verified** |
| Bill update webhook | Outbound + inbound | `BillUpdateLog`, `post_bill_update`, testing receiver | `tests_bill_webhooks` | **Met — verified**; production endpoint must be set |
| ePetition | Uncertain | `EPETITION_BASE_URL` / `X_APP_KEY` appear in the local `.env` but are not referenced by application code | Code search | **Not evidenced / likely out of scope** — confirm and remove if obsolete |

---

## 10. Data migration and integrity evidence

- **Schema:** 73 migrations; `makemigrations --check` clean; migrations apply in
  CI against PostgreSQL 16.
- **Integrity rules:** group-name collisions are prevented by a `(name, parent)`
  uniqueness constraint; memberships and delegations are soft-delete-only with
  `PROTECT` foreign keys; workflow instances are audited.
- **Identity reconciliation:** `validate_memberships` checks active membership
  rows and can end duplicates with `--fix-duplicates`. `sync_users_oracle`
  resolves Oracle organisation pairs through the curated alias table and leaves
  unresolved pairs untouched by design.
- **Referral data:** the local backup CSV is a point-in-time export; it is not a
  migration artefact and must not be used as a production data source.
- **Rollback:** no migration reversibility tests; production rollback should
  restore the pre-deployment backup.

---

## 11. Non-functional evidence

### 11.1 Performance and capacity

No load test has been run. The design uses Gunicorn sync workers sized at
`2 × CPU + 1`, a 30-second worker timeout, PostgreSQL with server-side cursors
disabled, and Redis for shared counters. The following are **assumptions to be
validated in hypercare**, not measured results:

- a small-to-medium concurrent user population for the IRPD section;
- report exports (PDF/XLSX) are the heaviest synchronous request and should be
  monitored;
- SharePoint Graph latency affects attachment browsing and document operations;
- the worker is single-instance but can be duplicated safely (a task is claimed
  with a conditional update).

**Action:** measure response times for login, dashboard, record detail, report
preview, PDF export and attachment browse during the first two weeks; record the
results in the hypercare log.

### 11.2 Availability and recovery

- The current topology is a single application host. There is no automatic
  failover. This is acceptable for a controlled first release only with an
  agreed maintenance window and a tested restore path.
- **Proposed recovery objectives** (to be confirmed by the Business Owner):
  - **RPO:** 24 hours (daily database backup; shorter if WAL archiving is added).
  - **RTO:** 4 hours for a restore-to-service on a prepared host.
- These are proposals, not measured commitments. The restore rehearsal measures
  the actual time.

### 11.3 Usability and accessibility

- Server-rendered Bootstrap 5 + HTMX, with a consistent tabbed detail page and
  flash messages.
- The UAT form includes an expected-behaviour section and a defect severity scale.
- No formal accessibility audit (WCAG) has been performed. Record as an
  improvement item, not a go-live blocker unless the Business Owner requires it.

### 11.4 Localisation

`LANGUAGE_CODE = "en-za"`, `TIME_ZONE = "Africa/Johannesburg"`, `USE_TZ = True`.
Dates and times are rendered in South African local time.

---

## 12. User acceptance and user readiness

### 12.1 UAT

The [UAT Form](../UAT%20Form.pdf) contains **38 scenarios** across ten areas
(A–J), of which **10 are critical** (marked `*`):

| Area | Focus | Critical scenarios |
| --- | --- | --- |
| A | Access and sign-in | A1, A3 |
| B | Reading and monitoring a record | — |
| C | Capturing a delegation report | C1 |
| D | Capturing a resolution and an agreement | — |
| E | Moving a record on, and the ATC publication | E1, E2, E3 |
| F | Referrals | F2 |
| G | Documents | G3 |
| H | Notes | — |
| I | Reporting, exports and sharing | I1 |
| J | Records and accountability | J1 |

The form defines the acceptance rule: **all critical scenarios pass, no open
Severity 1 or 2 defect, and every other open defect has an agreed workaround**.
The results workbook ([UAT Form.xlsx](../UAT%20Form.xlsx)) rolls the results up.
As at this report, **the UAT results are not recorded**; this is condition C1.

### 12.2 Training and user material

| Material | Purpose | Status |
| --- | --- | --- |
| [Training Manual](../Training%20Manual.md) | Fifteen-module IRPD course, exercises and assessment | Available |
| [Introductory Lesson Plan](../Introductory%20Lesson%20Plan.md) | 90-minute induction with timed running order and exit ticket | Available |
| [Quick Reference Card](../Quick%20Reference%20Card.pdf) | Printable one-page wall card | Available |
| [User Manual Introduction](../User%20Manual%20Introduction.md) | Plain-language overview and purpose | Available |
| [Bills API User Guide](../Bills%20API%20User%20Guide.pdf) | Partner integration guide | Available |
| [Users API User Guide](../Users%20API%20User%20Guide.pdf) | Partner integration guide | Available |

Training delivery and attendance are tracked in
[Document 09](./09%20Communication%20and%20Training%20Plan.md).

---

## 13. Evidence register

| Ref | Artefact | Location | Owner | Supports |
| --- | --- | --- | --- | --- |
| EV-01 | CI workflow | `.github/workflows/ci.yml` | Technical Lead | Lint, migrations, tests |
| EV-02 | Makefile gates | `Makefile` | Technical Lead | Reproducible local gates |
| EV-03 | Test suites | `src/pwms/tests/`, `src/pwms/tests_*.py` | Technical Lead | Functional correctness |
| EV-04 | System check output | E-01/E-02 in §3.2 | Deployment team | Runtime and production config |
| EV-05 | Migration drift output | E-03 | Technical Lead | Schema integrity |
| EV-06 | Lint/format output | E-04/E-05 | Technical Lead | Code quality |
| EV-07 | UAT form and workbook | `src/pwms/docs/UAT Form.pdf`, `.xlsx` | IRPD Section Leader | Business acceptance |
| EV-08 | Training material | `src/pwms/docs/Training Manual.md`, etc. | IRPD / Change | User readiness |
| EV-09 | API guides | `src/pwms/docs/Bills API User Guide.pdf`, `Users API User Guide.pdf` | Technical Lead | Partner readiness |
| EV-10 | Service units | `pwms.service`, `pwms-tasks.service` | Operations | Supervision |
| EV-11 | Worker scripts | `start_process_tasks.sh`, `run_worker.sh` | Operations | Queue delivery |
| EV-12 | Gunicorn config | `src/pwms/gunicorn_config.py` | Operations | Runtime sizing |
| EV-13 | Log rotation | `logrotate/pwms` | Operations | Log retention |
| EV-14 | SELinux policy | `my-systemd.pp`, `my-systemd.te` | Operations | Host hardening |
| EV-15 | Architecture/design | `src/pwms/docs/System Design.md`, `Data Model.md`, `Functional Design.md` | Technical Lead | Design traceability |
| EV-16 | Management commands | `src/pwms/docs/Management Commands.md` | Operations | Operability |
| EV-17 | Roadmap/known gaps | `src/pwms/docs/Roadmap & Planned Integrations.md`, `TODO.md` | Technical Lead | Limitations |
| EV-18 | Database dump (local, sensitive) | `local_pwms.sql` (git-ignored) | DBA | Restore/testing only; secure or delete |
| EV-19 | Live service verification | `src/pwms/docs/go-live/10 Live Service Verification Record.md` | Technical Lead | Post-deployment proof of live |
| EV-20 | Raw live capture | `src/pwms/docs/go-live/evidence/live-verification-2026-12-10.txt` | Technical Lead | Availability, TLS and header evidence |
| EV-21 | Reverse proxy config | `deploy/nginx/pwms.conf.example`, `deploy/nginx/README.md` | Operations | HSTS, forwarded protocol, `server_tokens off` |
| EV-22 | Full test-suite evidence | `src/pwms/docs/go-live/evidence/test-suite-2026-12-10.txt` (SHA-256 `2ed32344…ff659`) | Technical Lead | 1,227 tests passed on Python 3.15.2 |
| EV-23 | GitHub Actions CI run | `src/pwms/docs/go-live/evidence/ci-run-197-48537528013.txt` (SHA-256 `f76d2213…0c74`) | Technical Lead | Run #197 success on `00d39d2` |
| EV-24 | Dependency audit and Dependabot remediation | `src/pwms/docs/go-live/evidence/dependency-audit-2026-12-10.txt` (SHA-256 `652ef60f…01f8`) | Technical Lead | 59 Dependabot alerts traced to stale export; post-fix scans clean |
| EV-25 | CodeQL code-scanning remediation | `src/pwms/docs/go-live/evidence/code-scanning-2026-12-10.txt` (SHA-256 `c6982119…da27`) | Technical Lead | Stack-trace, DOM-XSS, logging, log-injection and workflow-permission findings fixed; default and extended scans clean |
| EV-26 | CSP/`simpleline.js` remediation | `src/pwms/docs/go-live/evidence/csp-eval-fix-2026-12-10.txt` (SHA-256 `3495ee44…9958`) | Technical Lead | `eval()` removed; arithmetic parser unit-tested; cache-busted import; CSP unchanged |
| EV-27 | Final CI and CodeQL runs | `src/pwms/docs/go-live/evidence/ci-run-202-codeql-32-2026-12-10.txt` (SHA-256 `ffcdd5fd…15ba6`) | Technical Lead | CI run #202 and CodeQL run #32 success on `c35294b`; no annotations |

---

## 14. Known limitations, exclusions and accepted gaps

| ID | Limitation | Impact | Treatment |
| --- | --- | --- | --- |
| L-01 | UAT not completed | Business acceptance unproven | Condition C1; block go-live on S1/S2 |
| L-02 | No load/performance test | Capacity assumptions unvalidated | Measure in hypercare (R-13) |
| L-03 | No restore rehearsal yet | Recovery time unproven | Condition C5 |
| L-04 | No penetration test or vulnerability scan | Unknown external weaknesses | Risk acceptance or pre-go-live scan (R-09/R-14) |
| L-05 | Coverage not enforced | Silent regressions possible in critical paths | Add `fail_under` after a trusted baseline |
| L-06 | SharePoint version restore/pinning absent | Cannot roll back a superseded document or pin “the version tabled” | Roadmap; business workaround: keep the filed version separately |
| L-07 | Motions and Questions not built | Outside current release scope | Roadmap |
| L-08 | SharePoint site membership is curated manually | Access can drift between PWMS and SharePoint | Periodic access review (R-12) |
| L-09 | Oracle organisation mapping depends on aliases | Some users/groups may remain unresolved | `audit_group_mapping`, `validate_memberships` (R-05) |
| L-10 | Queue has no dead-letter dashboard | A stalled or failing queue is visible only in rows/logs | Monitor failed `Notification`/`BackgroundTask` (R-11) |
| L-11 | LDAP certificate validation relaxed | Man-in-the-middle risk on an untrusted network | Controlled internal network; prefer LDAPS (R-10) |
| L-12 | No dependency/secret scanning | Vulnerabilities or leaked secrets may go unnoticed | Add to CI (R-09) |
| L-13 | (Resolved) Local Python 3.15.0b1 + `oracledb` segfault | No longer applicable | Closed: Python 3.15.2 imports `oracledb` and runs the full 1,227-test suite (R-07 closed) |
| L-14 | Logrotate unit names do not match installed units | Log reopen after rotation is a no-op | Align names (R-08) |
| L-15 | No formal accessibility assessment | Accessibility conformance unknown | Schedule an assessment |
| L-16 | Data retention not defined | Unclear deletion/retention obligations | Policy owner to define |
| L-17 | ePetition variables present but unused | Configuration confusion | Confirm and remove if obsolete |

**Explicitly out of scope for this go-live:** Motions, Questions, SharePoint
version restore, version pinning, a public-facing citizen portal, and any
integration not listed in §9.

---

## 15. Attestation

I confirm that the evidence in this report was collected as described, that the
limitations in §14 are disclosed, and that the readiness statement in §2 is a fair
representation of the release at the stated baseline.

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Prepared by — Technical Lead |  |  |  |
| Reviewed by — ICT Governance |  |  |  |
| Reviewed by — Security / Information Officer |  |  |  |
| Accepted by — Business Owner |  |  |  |

**Attachments to this report:**

1. Completed UAT form and results workbook (to be attached on completion).
2. Deployment checklist with execution evidence (Document 03).
3. Restore rehearsal record (to be attached).
4. CI run record for the release commit — attached as item 7.
5. Live service verification record and raw capture (Document 10).
6. Full test-suite evidence summary (Python 3.15.2, 1,227 tests).
7. GitHub Actions CI run #197 record (`00d39d2`, success).
8. Dependency audit and Dependabot remediation record (0 vulnerabilities after fix).
9. CodeQL code-scanning remediation record (Python/Actions/tracked JS clean).
10. CSP/`simpleline.js` eval-removal record.
11. CI run #202 and CodeQL run #32 record on the final release commit `c35294b`.
