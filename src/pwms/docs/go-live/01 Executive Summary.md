# PWMS — Executive Summary

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 01 — Executive Summary
**Version:** 1.3
**Date:** 10 December 2026
**Status:** Live — post-deployment confirmation
**Owner:** PWMS Technical Lead
**Classification:** Internal — Official
**Baseline:** commit `00d39d2`, application version `0.1.0`

---

## 1. The decision and current status

The Business Owner and Project Sponsor approved **go-live of PWMS for the IRPD
section**, and the service has been deployed. The production service is live at:

> **<https://workflows.parliament.gov.za/>**
>
> Verified live on **10 December 2026 at 09:33:32 UTC**. The HTTPS sign-in page
> returns `200`; HTTP redirects to HTTPS; the Parliament wildcard TLS certificate
> is valid; and the expected security headers are present except HSTS. Full
> evidence is in [Document 10](./10%20Live%20Service%20Verification%20Record.md).

The go-live decision was taken on the basis of the functional, quality, security
and operational evidence in this pack. This revision records that the service is
live and distinguishes what has been **verified externally** from the signed
records that remain **documentary conditions** for formal service acceptance.

---

## 2. What PWMS is

PWMS is a single, secure web application that manages the legislative work
Parliament processes — **delegation reports, international resolutions,
international agreements and bills** — from first draft to closure. Each
instrument follows a defined route of stages, and at every stage the system knows:

- **who may see it**;
- **who may edit it**; and
- **who may move it forward**.

It also manages the people side of the work: Members, staff, committees,
departments, roles and terms of service, linked to Parliament's normal
organisational sign-in. Supporting documents live beside each record, alerts and
email tell people when something happens or is due, and a complete history
records who did what, when, and what changed.

The **Events workflow** adds a colour-coded meetings calendar with agendas,
minutes, papers and an auditable attendance register. A permission-scoped
reporting layer turns the registers into filtered reports, exports and formal
per-instrument documents that can be shared safely. A read-only partner API gives
registered systems scoped access to users, groups, memberships and bills.

---

## 3. The problem being solved

Before PWMS, parliamentary workflow depended on scattered spreadsheets, shared
drives and email chains. In that model, items can be forgotten, duplicated, or
quietly changed without anyone noticing, and answering “where is this now?” or
“who approved it?” depends on reconstructing a paper trail.

PWMS replaces that with **one trustworthy, shared place** where:

- progress is visible to the people who need it;
- only the right people can act at the right stage;
- every decision leaves a reliable record; and
- nothing falls through the cracks.

This directly supports **transparency, accountability and reduced operational
error** in parliamentary workflow.

---

## 4. Scope delivered

The following capabilities are in the release baseline:

| Capability | What is delivered |
| --- | --- |
| **Workflow engine** | Reusable `WorkflowType` → `State` → `Transition` machine; four seeded instruments (Delegation Report, International Resolution, International Agreement, Bill) plus the Meeting/Events workflow |
| **Access control** | ContentType-based RBAC at group, role and state level, with a single permission resolver shared by the web UI and API; referral-scoped access |
| **Audit and history** | Automatic CRUD audit (`auditlog`), semantic transition log, append-only domain events, merged timeline on every record |
| **Referrals** | Raise, respond, withdraw, deadline reminders and expiry; referral grants access without conferring transition rights |
| **Documents** | SharePoint attachments on every record, version history, document events on the audit trail |
| **Alerts and email** | In-app bell plus append-only outbound-email log; per-type audiences and rules; queued delivery with retry |
| **Reporting** | Permission-scoped report builder, xlsx/pdf/html/csv exports, per-instrument documents, token sharing, scheduled delivery |
| **Meetings** | Month/week/day calendar, agenda, minutes, attendance register, CSV/XLSX import and export |
| **Identity** | Active Directory (LDAP) sign-in with a local break-glass fallback; encrypted ID numbers |
| **Partner API** | Django-Ninja API with app keys, 60-minute access tokens, rotating 24-hour refresh tokens, scopes, usage logs, per-key throttling and OpenAPI docs |
| **Administration** | Django admin for users, groups, roles, memberships, workflow definitions, SharePoint mirror and the read-only notification log |
| **Operations** | 32 management commands, systemd units for web and worker, log rotation, SELinux policy, configurable logging |

The detailed functional specification is in
[Functional Design](../Functional%20Design.md); the architecture is in
[System Design](../System%20Design.md); every model is in
[Data Model](../Data%20Model.md).

---

## 5. Evidence that the system is ready

The evidence pack is built around reproducible checks, not assertion. At the
baseline commit on 10 December 2026:

| Evidence | Result |
| --- | --- |
| Django system check | **Pass** — no issues |
| Production deployment check with `DEBUG=False` and `SECURE_SSL_REDIRECT=True` | **Pass** — no issues |
| Schema drift (`makemigrations --check`) | **Pass** — no changes |
| Lint (`ruff check`) | **Pass** — all checks |
| Format (`ruff format --check`) | **Pass** — 330 files |
| Automated tests | **1,227 passed** in the full local suite (Python 3.15.2) |
| GitHub Actions CI | **Success** — runs #197 on `00d39d2` and #202 on `c35294b`: lint, migrations and tests (10 Dec 2026) |
| CodeQL code scanning | **Success** — hosted run #32 on `c35294b`: Python, JavaScript/TypeScript and Actions analyses clean |
| CI configuration | Lint, migration and full-test gates defined as hard gates |
| Audit trail | CRUD, state transitions and domain events all recorded |
| Security controls | TLS redirect, HSTS, secure/HttpOnly cookies, CSP, frame denial, nosniff, login-required by default |
| Sensitive data | ID numbers stored encrypted with a keyed HMAC for lookup |
| Operational supervision | systemd units for Gunicorn and the background worker; log rotation configured |
| **Live production service** | **Live** — `https://workflows.parliament.gov.za/` returns the PWMS sign-in page over HTTPS |
| **TLS certificate** | **Valid** — DigiCert `*.parliament.gov.za`, 16 Oct 2026 to 2 May 2027 |
| **Transport and headers** | HTTP→HTTPS `301`; CSP, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, COOP present; **HSTS absent (O-01)** |
| **API documentation** | `/api/v1/docs` returns `200` with “PWMS API” |

**What this does not yet prove.** External verification confirms availability,
transport and headers; it does not confirm UAT, authenticated workflow behaviour,
worker execution, restore capability or risk acceptance. There is no load-test
result, no restore rehearsal evidenced here, and coverage is measured but not
enforced. These remain documentary conditions in §8 and risks in the
[Risk Register](./05%20Risk%20and%20Issue%20Register.md), not completed
evidence. The full local suite now runs on Python 3.15.2; the earlier
excluded-label limitation is closed (Evidence Report §3.3).

---

## 6. Benefits

| Benefit | How PWMS delivers it | How it will be measured |
| --- | --- | --- |
| **Single source of truth** | One register per instrument instead of spreadsheets and inboxes | Count of instruments managed in PWMS vs. shadow lists |
| **Transparency** | Permission-scoped visibility of status, ownership and deadlines | Time to answer “where is this?”; dashboard usage |
| **Accountability** | Complete audit trail of edits, transitions, documents and referrals | Audit completeness sample; zero unexplained changes |
| **Correct authorisation** | RBAC at group, role and state level, enforced in UI and API | Access-review results; negative-test evidence |
| **Reduced rework** | Reusable workflows, templates, exports and formal documents | Rework/duplicate rate; report turnaround |
| **Operational efficiency** | Alerts, reminders and scheduled reports replace manual chasing | Overdue items; manual follow-up effort |
| **Safer sharing** | Token-based, read-only report sharing and scoped APIs | Share audit; no access widening incidents |
| **Compliance readiness** | Encrypted identity data, auditable history and controlled access | Security review; audit findings |

**Financial benefits are not quantified in this pack.** The project does not
assert a monetary saving without a Finance-owned baseline. The
[Benefits Realisation and KPI Framework](./08%20Benefits%20Realisation%20and%20KPI%20Framework.md)
sets out the measures and the data needed to quantify them after go-live.

---

## 7. Top risks and mitigations

| Ref | Risk | Impact | Mitigation | Residual |
| --- | --- | --- | --- | --- |
| R-01 | UAT not complete or critical scenarios fail | Critical | Complete UAT before cutover; block go-live on any open S1/S2 | Medium until signed |
| R-02 | Production configuration error (debug on, wrong hosts, missing keys) | Critical | Deployment checklist, `check --deploy`, dual review of `/etc/pwms/pwms.env` | Low |
| R-03 | Background worker not running, so alerts and scheduled shares do not send | Medium | Worker unit enabled, queue monitored, test task observed | Low |
| R-17 | Data loss or failed migration | High | Pre-deployment backup, restore rehearsal, forward-fix or restore rollback | Medium |
| R-12 | SharePoint site membership drifts from PWMS groups | Medium | Manual curation runbook, periodic access review | Medium |
| R-21 | AD/LDAP outage | Medium | Local fallback backend and break-glass superuser | Low–Medium |
| R-22 | HSTS not sent at the edge | Medium | Proxy preserves `X-Forwarded-Proto` and sends HSTS; deploy and re-verify | Low after deployment |

The full register, with likelihood/impact scoring and owners, is
[Document 05](./05%20Risk%20and%20Issue%20Register.md).

---

## 8. Conditions — status after go-live

The service is live. The six conditions below remain the assurance checklist for
formal service acceptance; the status reflects what this pack evidences.

| # | Condition | Status |
| --- | --- | --- |
| C1 | **UAT signed off.** All 10 critical scenarios pass; no open Severity 1 or 2 defect; all other defects have an agreed workaround. | Signed UAT record to be annexed (Business Owner). |
| C2 | **Production configuration verified.** `SERVER=PROD`, `DEBUG=False`, a strong `SECRET_KEY`, correct `ALLOWED_HOSTS`, both `IDNO_*` keys, database, SMTP, Redis, LDAP, SharePoint and API/webhook settings. | Partially evidenced externally; internal `check --deploy` and dual-reviewed environment record to sign. |
| C3 | **Deployment checklist executed.** Backup, migration, static collection, service start, smoke tests and rollback rehearsal completed and signed. | Service is live; external cutover evidence recorded in Document 10; internal steps to sign. |
| C4 | **Worker and timer observed.** A real queued task is processed, and the hourly referral check is scheduled. | Operations record (`systemctl`, `journalctl`, queue) to annex. |
| C5 | **Restore verified.** Database and media restored into a non-production environment and checked. | DBA restore rehearsal record to annex. |
| C6 | **Residual risks accepted.** The Business Owner signs the risk acceptance in the Governance Record. | Signed acceptance to annex. |
| — | **Live verification findings.** HSTS absent (O-01); API docs publicly reachable (O-04); nginx version disclosed (O-02). | Remediate or formally accept during hypercare. |

The service should not be declared **formally accepted** until the signed records
for C1, C4, C5 and C6 are attached to the
[Governance Record](./06%20Governance%20and%20Sign-off%20Record.md).

---

## 9. Cost, effort and operational impact

This pack does **not** invent financial figures. The material operational
impacts of go-live are:

- **Hosting:** one Linux application host (or more behind a load balancer) running
  Gunicorn, a background task worker, PostgreSQL, Redis and a TLS-terminating
  reverse proxy.
- **Support:** an application owner, a service-desk first line, a DBA for
  backup/restore, and ICT for network, TLS, AD and SharePoint.
- **Routine operations:** daily backup verification, log review, queue and worker
  health, certificate and credential rotation, periodic access review.
- **Hypercare:** a four-week period with daily triage, then transition to normal
  support (see [Document 07](./07%20Operational%20Support%20and%20Handover%20Plan.md)).

The Business Case should record the approved budget and resource allocation; this
pack records the operational model, not a new budget request.

---

## 10. Recommendation and next actions

The service is live. The project recommends that the Business Owner and Sponsor:

1. **Note** that PWMS is live at <https://workflows.parliament.gov.za/> and that
the external verification evidence is recorded in Document 10.
2. **Annex** the signed UAT, restore rehearsal and risk-acceptance records to the
Governance Record so that service acceptance is fully evidenced.
3. **Accept or remediate** the live-verification findings — principally HSTS
(O-01), API documentation exposure (O-04) and nginx version disclosure (O-02) —
through the hypercare change process.
4. **Confirm** the hypercare owner, the benefits measurement owner and the
first KPI reading date.
5. **Schedule** the post-implementation review eight weeks after cutover.

The operating evidence and support model are in
[Document 07](./07%20Operational%20Support%20and%20Handover%20Plan.md); incident
and change handling follows [Document 06](./06%20Governance%20and%20Sign-off%20Record.md).

---

## 11. Approval

| Role | Name | Decision | Signature | Date |
| --- | --- | --- | --- | --- |
| Business Owner (IRPD) |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Project Sponsor |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Technical Lead |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| ICT Operations Manager |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Security / Information Officer |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |

**Conditions or comments:**

______________________________________________________________________________

______________________________________________________________________________

______________________________________________________________________________
