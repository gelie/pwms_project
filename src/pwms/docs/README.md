# PWMS Technical Documentation

This folder is the project's self-documentation. It is written to be read in
order, or used as reference while developing.

## Reading order

1. [Technical Stack](./Technical%20Stack.md) — what the project is built on and how to run it.
2. [System Design](./System%20Design.md) — the architecture: layers, the workflow engine, RBAC and auditing.
3. [Data Model](./Data%20Model.md) — every model, its fields and relationships.
4. [Functional Design](./Functional%20Design.md) — what the system does for its users.
5. [API Reference](./API%20Reference.md) — the endpoints and OpenAPI docs.
6. [Search Lookups](./Search%20Lookups.md) — the HTMX search pickers (users, groups, countries, cities) and the country → city cascade.
7. [Management Commands](./Management%20Commands.md) — the `manage.py` commands (sync, jobs, diagrams).
8. [Meetings Import & Export](./Meetings%20Import%20%26%20Export.md) — the CSV/XLSX format the Meetings calendar imports and exports.
9. [SharePoint Sync](./SharePoint%20Sync.md) — the `populate_sites` command, the local `Sharepoint*` tables, document attachments/versioning and the Events document browser.
10. [Roadmap & Planned Integrations](./Roadmap%20&%20Planned%20Integrations.md) — email/notification audit log, SharePoint and other plans.

## Runbooks

- [Group Overhaul Checklist](./Group%20Overhaul%20Checklist.md) — moving an
  existing server onto the seeded group tree and the resolver-backed Oracle user
  sync: backups, exports, reset vs. re-seed, alias mapping, reconnection of
  workflow types and records, validation and rollback.

## Go-live and management pack

These documents record the go-live decision, the live service verification and
post-launch management. Start at the [pack index](./go-live/README.md).

| Document | Contents |
| --- | --- |
| [Go-live pack index](./go-live/README.md) | Document control, evidence map, readiness verdict, conditions and approvals |
| [Executive Summary](./go-live/01%20Executive%20Summary.md) | The decision, scope, evidence highlights, benefits, risks and recommendation |
| [Go-Live Readiness Evidence Report](./go-live/02%20Go-Live%20Readiness%20Evidence%20Report.md) | Body of proof: requirement traceability, functional/security/technical evidence, limitations |
| [Deployment Checklist](./go-live/03%20Deployment%20Checklist.md) | Pre-flight, cutover, smoke tests, rollback and sign-off |
| [Project Status Report](./go-live/04%20Project%20Status%20Report.md) | Scope, schedule, quality, risks, decisions and next period |
| [Risk and Issue Register](./go-live/05%20Risk%20and%20Issue%20Register.md) | Scored risks, issues, assumptions and dependencies |
| [Governance and Sign-off Record](./go-live/06%20Governance%20and%20Sign-off%20Record.md) | RACI, gates, decision log, change control and signatures |
| [Operational Support and Handover Plan](./go-live/07%20Operational%20Support%20and%20Handover%20Plan.md) | Support model, severities, monitoring, backup/restore and handover |
| [Benefits Realisation and KPI Framework](./go-live/08%20Benefits%20Realisation%20and%20KPI%20Framework.md) | Benefits, KPIs, baselines, targets and measurement |
| [Communication and Training Plan](./go-live/09%20Communication%20and%20Training%20Plan.md) | Stakeholders, cutover communications, training and hypercare |
| [Live Service Verification Record](./go-live/10%20Live%20Service%20Verification%20Record.md) | Observed proof of live, raw capture, findings and remaining documentary conditions |

## User-facing documents

These are written for end users rather than developers, and are the only ones
meant to be read by people who will not be reading the code.

| Document | Contents |
| --- | --- |
| [User Manual Introduction](./User%20Manual%20Introduction.md) | *Systems Overview* and *The Purpose* — PWMS in plain language, for the front of a user manual |
| [Introductory Lesson Plan](./Introductory%20Lesson%20Plan.md) | The 90-minute induction for the IRPD section: objectives and outcomes, a timed running order with demo scripts, hands-on tasks, an exit ticket and the trainer's preparation checklist |
| [Training Manual](./Training%20Manual.md) | The complete IRPD training course: learning objectives and outcomes, fifteen modules (including the Events calendar), practical exercises, an assessment and the administrator prerequisites |
| [Quick Reference Card](./Quick%20Reference%20Card.html) ([PDF](./Quick%20Reference%20Card.pdf)) | A printable one-page A4 wall card for the section: the three lifecycles, creating records, transitions, referrals, documents, reports, alerts, meetings, and who to escalate to |
| [UAT Form](./UAT%20Form.html) ([PDF](./UAT%20Form.pdf), [workbook](./UAT%20Form.xlsx)) | The user acceptance testing form: 38 IRPD scenarios with acceptance criteria (10 of them critical), a defect log, the expected-behaviour list, the acceptance decision and sign-off — plus the results workbook the section fills in, which rolls the results up |
| [Bills API User Guide](./Bills%20API%20User%20Guide.html) ([PDF](./Bills%20API%20User%20Guide.pdf), [Markdown](./Bills%20API%20User%20Guide.md)) | A one-page guide for partner applications: obtaining access tokens, listing and filtering bills, paging, common errors and practical tips |
| [Users API User Guide](./Users%20API%20User%20Guide.html) ([PDF](./Users%20API%20User%20Guide.pdf), [Markdown](./Users%20API%20User%20Guide.md)) | A one-page guide for partner applications: obtaining access tokens, listing and filtering users, nested department/supervisor references, paging and common errors |

### Regenerating the generated files

The quick-reference card, the UAT form, the Bills API guide and the Users API
guide are generated from their HTML source, and the UAT workbook is generated
from the form; the PDFs and the workbook are **generated, not hand-edited**.
After changing any HTML file, rebuild what depends on it with WeasyPrint and
`build_uat_workbook` (both are project dependencies) and check the result before
committing — the card and both API guides must each stay a single A4 page, the
form's tables must still repeat their header rows across page breaks, and the
workbook must build from the form without error:

```bash
.venv/bin/python -c "from weasyprint import HTML; d = HTML(filename='src/pwms/docs/Quick Reference Card.html').render(); print('pages:', len(d.pages)); d.write_pdf('src/pwms/docs/Quick Reference Card.pdf')"
.venv/bin/python -c "from weasyprint import HTML; d = HTML(filename='src/pwms/docs/UAT Form.html').render(); print('pages:', len(d.pages)); d.write_pdf('src/pwms/docs/UAT Form.pdf')"
.venv/bin/python -c "from weasyprint import HTML; d = HTML(filename='src/pwms/docs/Bills API User Guide.html').render(); print('pages:', len(d.pages)); d.write_pdf('src/pwms/docs/Bills API User Guide.pdf')"
.venv/bin/python -c "from weasyprint import HTML; d = HTML(filename='src/pwms/docs/Users API User Guide.html').render(); print('pages:', len(d.pages)); d.write_pdf('src/pwms/docs/Users API User Guide.pdf')"
.venv/bin/python manage.py build_uat_workbook
```

## Conventions used in these documents

- Diagrams use Mermaid and render on GitHub, VS Code and most Markdown viewers.
- `pwms.` prefixes a Django model (e.g. `pwms.User`); un-prefixed names are
  Django or third-party (e.g. `auditlog.LogEntry`).
- "Workflow instance" = a row of a concrete workflow model (today
  `DelegationReport`, `InternationalResolution`, `InternationalAgreement`,
  `Bill` or `Meeting`).
- "Workflow type" / "machine" = a `WorkflowType` (the reusable state/transition definition).

## Keeping docs in sync

When you change models, URLs, commands or architecture, update the matching doc
in the same change. The **Data Model**, **API Reference** and
**Management Commands** pages are the most likely to drift.
