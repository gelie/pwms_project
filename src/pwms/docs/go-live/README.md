# PWMS Go-Live Evidence and Management Pack

**Document pack:** PWMS Go-Live Evidence and Management Pack
**Version:** 2.0
**Status:** Live — post-deployment evidence pack
**Date:** 10 December 2026
**Owner:** PWMS Technical Lead
**Classification:** Internal — Official
**Baseline commit:** `00d39d2990a83b9c7a9d0d481d77ce8617e3df6f` (`main`)
**Latest CI-verified commit:** `c35294bb84e959b8a1d1d5ab8e120094acf3ab05` (`main`) — CI run #202 and CodeQL run #32, both success
**Production observation:** `c6ea620` (service verified live before the `00d39d2` configuration was deployed)
**Application version:** `0.1.0`

---

## 1. Purpose of this pack

This pack is the **body of proof** that the Parliamentary Workflow Management
System (PWMS) is ready to go live, and the **management record** of the decision,
risks, deployment, support and benefits.

It is written so that four different readers can each find what they need:

| Reader | Read first | Why |
| --- | --- | --- |
| Executive / Sponsor | [Executive Summary](./01%20Executive%20Summary.md) | The decision, the evidence in brief, the conditions |
| Auditor / Reviewer | [Go-Live Readiness Evidence Report](./02%20Go-Live%20Readiness%20Evidence%20Report.md) | Requirement → control → evidence → result traceability |
| Deployment team | [Deployment Checklist](./03%20Deployment%20Checklist.md) | Exact, tickable cutover procedure and rollback |
| Project / Operations management | Documents 04–09 | Status, risk, governance, support, benefits, communication |

---

## 2. Readiness verdict

> **Live in production — verified 10 December 2026 at 09:33:32 UTC.**
>
> PWMS is deployed and externally reachable at
> <https://workflows.parliament.gov.za/>. The service returns the PWMS sign-in
> page over HTTPS, redirects HTTP to HTTPS, presents a valid Parliament wildcard
> certificate, serves static assets and exposes its API documentation. The
> observed transport and security-header evidence is recorded in
> [Document 10](./10%20Live%20Service%20Verification%20Record.md).

The pack retains the pre-cutover readiness evidence in Documents 01–09 and adds
the **post-deployment proof of live** in Document 10. It remains honest about
what external probing cannot prove: UAT sign-off, worker execution, restore
rehearsal and risk acceptance are **documentary conditions owned by named
signatories**, not claims made by this pack. Their status is tracked in
[Document 10 §7](./10%20Live%20Service%20Verification%20Record.md#7-condition-status-after-live-verification).

**Automated gate:** GitHub Actions run **#197** on commit `00d39d2` completed
**successfully** on 10 December 2026 — lint, migration drift/apply and the full
test suite all passed. Evidence: [CI run record](./evidence/ci-run-197-48537528013.txt).
Run **#198** on `0ba52ad` then confirmed the Node 24 action update with no
annotations. Dependency scanning (`uv audit --locked`) now reports **0
vulnerabilities in 90 packages** after the stale `requirements.txt` export was
regenerated; evidence: [dependency audit](./evidence/dependency-audit-2026-12-10.txt).
A local CodeQL 2.27.6 rerun after the security fixes reports **0** Python, **0**
Actions and **0** tracked-JavaScript findings under both the default and
extended query suites.

That local result was then confirmed on the hosted service. The final release
commit **`c35294b`** (the CSP `eval` removal) passed **CI run #202** — the
requirements-freshness gate, OSV dependency audit, lint, migrations and the full
Python 3.15 test suite — and **CodeQL run #32** completed its Python,
JavaScript/TypeScript and Actions analyses successfully, all with no
annotations. Evidence:
[CI #202 / CodeQL #32 record](./evidence/ci-run-202-codeql-32-2026-12-10.txt).

---

## 3. Pack contents

| # | Document | Audience | What it proves / provides |
| --- | --- | --- | --- |
| 00 | [README](./README.md) | All | Index, document control, evidence map, approval status |
| 01 | [Executive Summary](./01%20Executive%20Summary.md) | Sponsor, Board, Steering Committee | The decision, scope delivered, evidence highlights, benefits, conditions, recommendation |
| 02 | [Go-Live Readiness Evidence Report](./02%20Go-Live%20Readiness%20Evidence%20Report.md) | Auditor, Reviewer, ICT governance | Requirement traceability, functional/security/technical evidence, limitations, attestation |
| 03 | [Deployment Checklist](./03%20Deployment%20Checklist.md) | Deployment team, Operations | Pre-flight, cutover, verification, rollback and sign-off, with commands |
| 04 | [Project Status Report](./04%20Project%20Status%20Report.md) | Project board, Management | Scope, schedule, quality, risks, decisions, next period |
| 05 | [Risk and Issue Register](./05%20Risk%20and%20Issue%20Register.md) | Management, Risk owner | Live register of go-live and operational risks, issues, owners and mitigation |
| 06 | [Governance and Sign-off Record](./06%20Governance%20and%20Sign-off%20Record.md) | Sponsor, Governance | RACI, approval gates, decision log, change control, signature blocks |
| 07 | [Operational Support and Handover Plan](./07%20Operational%20Support%20and%20Handover%20Plan.md) | ICT Operations, Service Desk | Support model, severities, monitoring, backup/restore, routine maintenance, handover |
| 08 | [Benefits Realisation and KPI Framework](./08%20Benefits%20Realisation%20and%20KPI%20Framework.md) | Management, Finance, Business owner | Benefits, KPIs, baselines, targets, measurement cadence |
| 09 | [Communication and Training Plan](./09%20Communication%20and%20Training%20Plan.md) | Management, Change/Comms, IRPD | Stakeholders, messages, cutover communications, training and hypercare |
| 10 | [Live Service Verification Record](./10%20Live%20Service%20Verification%20Record.md) | Sponsor, ICT governance, Auditor, Operations | Observed proof that the production service is live, with raw evidence, findings and remaining documentary conditions |

Generated PDF copies of documents 01–10 sit beside the Markdown sources. The
Markdown remains the authoritative version; the PDFs are for circulation and
signing. See [§8](#8-regenerating-the-pdfs).

---

## 4. Evidence map

Each claim in the pack is backed by an artefact that a reviewer can open. The
main artefacts are:

| Evidence | Location | What it supports |
| --- | --- | --- |
| Requirements, architecture and data model | [System Design](../System%20Design.md), [Data Model](../Data%20Model.md), [Functional Design](../Functional%20Design.md) | Scope, design, RBAC, audit |
| Automated test suite | `src/pwms/tests/`, `src/pwms/tests_*.py`; CI workflow [`.github/workflows/ci.yml`](../../../../.github/workflows/ci.yml) | Functional correctness |
| Lint / format / migration gates | [`.github/workflows/ci.yml`](../../../../.github/workflows/ci.yml), [`Makefile`](../../../../Makefile) | Code quality and schema integrity |
| UAT pack | [UAT Form](../UAT%20Form.pdf) ([HTML](../UAT%20Form.html), [workbook](../UAT%20Form.xlsx)) | Business acceptance (to be completed) |
| Training and user material | [Training Manual](../Training%20Manual.md), [Introductory Lesson Plan](../Introductory%20Lesson%20Plan.md), [Quick Reference Card](../Quick%20Reference%20Card.pdf) | User readiness |
| API documentation | [API Reference](../API%20Reference.md), [Bills API User Guide](../Bills%20API%20User%20Guide.pdf), [Users API User Guide](../Users%20API%20User%20Guide.pdf) | Partner integration |
| Operational runbooks | [Management Commands](../Management%20Commands.md), [Group Overhaul Checklist](../Group%20Overhaul%20Checklist.md), [SharePoint Sync](../SharePoint%20Sync.md) | Operability |
| Service units and scripts | `pwms.service`, `pwms-tasks.service`, `start_pwms.sh`, `start_process_tasks.sh`, `run_worker.sh`, `gunicorn_config.py` | Deployment and supervision |
| Log rotation | `logrotate/pwms` | Log retention |
| SELinux policy | `my-systemd.pp`, `my-systemd.te` | Host hardening |
| Roadmap and known gaps | [Roadmap & Planned Integrations](../Roadmap%20&%20Planned%20Integrations.md), [`TODO.md`](../../../../TODO.md) | Limitations and residual risk |
| Live production verification | [Document 10](./10%20Live%20Service%20Verification%20Record.md), [raw capture](./evidence/live-verification-2026-12-10.txt) | Proof that the service is live (availability, TLS, headers, routing, API docs) |
| Reverse proxy remediation | [`deploy/nginx/pwms.conf.example`](../../../../deploy/nginx/pwms.conf.example), [`deploy/nginx/README.md`](../../../../deploy/nginx/README.md) | HSTS, `X-Forwarded-Proto` preservation and `server_tokens off` |
| Full test-suite evidence | [evidence/test-suite-2026-12-10.txt](./evidence/test-suite-2026-12-10.txt) | 1,227 tests passed on Python 3.15.2; R-07 closed |
| CI run evidence | [evidence/ci-run-197-48537528013.txt](./evidence/ci-run-197-48537528013.txt) | GitHub Actions run #197 success on `00d39d2` |
| Final CI and CodeQL runs | [evidence/ci-run-202-codeql-32-2026-12-10.txt](./evidence/ci-run-202-codeql-32-2026-12-10.txt) | CI run #202 and CodeQL run #32 success on `c35294b` |
| Dependency audit | [evidence/dependency-audit-2026-12-10.txt](./evidence/dependency-audit-2026-12-10.txt) | 59 Dependabot alerts traced to stale export; post-fix scans clean |
| CodeQL remediation | [evidence/code-scanning-2026-12-10.txt](./evidence/code-scanning-2026-12-10.txt) | Stack-trace, DOM-XSS, logging and workflow-permission findings fixed |
| CSP eval removal | [evidence/csp-eval-fix-2026-12-10.txt](./evidence/csp-eval-fix-2026-12-10.txt) | `simpleline.js` no longer uses `eval()`; strict CSP retained |

---

## 5. Measured evidence at a glance

These results were reproduced on the evidence host on **10 December 2026** at the
baseline commit above. The commands and full results are in
[Evidence Report §3](./02%20Go-Live%20Readiness%20Evidence%20Report.md#3-evidence-methodology-and-baseline).

| Check | Command | Result |
| --- | --- | --- |
| Django system check | `manage.py check` | **Pass** — no issues |
| Production deployment check | `DEBUG=False SECURE_SSL_REDIRECT=True manage.py check --deploy` | **Pass** — no issues |
| Schema drift | `manage.py makemigrations --check --dry-run` | **Pass** — no changes detected |
| Lint | `ruff check src/pwms` | **Pass** — all checks passed |
| Format | `ruff format --check src/pwms` | **Pass** — 330 files already formatted |
| Automated tests | 24 test labels | **1,227 tests passed** in 550.6 s (Python 3.15.2) |
| GitHub Actions CI | Runs #197 on `00d39d2` and #202 on `c35294b`, 10 Dec 2026 | **Success** — lint, migrations and tests |
| Migration files | `src/pwms/migrations/0*.py` | **73** migrations |
| Test inventory | `def test_` across the suite | **1,227** test methods in **174** test classes |
| Management commands | `src/pwms/management/commands/` | **32** commands |
| Templates | `src/pwms/templates/**/*.html` | **126** templates |

### 5.1 Live production verification — 10 December 2026, 09:33:32 UTC

These checks were run against <https://workflows.parliament.gov.za/> after
cutover. Full detail, commands and raw capture are in
[Document 10](./10%20Live%20Service%20Verification%20Record.md).

| Check | Observed | Result |
| --- | --- | --- |
| HTTPS login page | `200`, 11,689 bytes | **Pass** |
| HTTP → HTTPS | `301 Moved Permanently` | **Pass** |
| Root route | `302` to `/pwms/login/?next=/` | **Pass** |
| TLS certificate | DigiCert `*.parliament.gov.za`, valid to 2 May 2027 | **Pass** |
| CSP / frame denial / nosniff / referrer / COOP | All present | **Pass** |
| `Strict-Transport-Security` | Not present | **Gap — O-01** |
| Static asset | `200`, 24,538 bytes | **Pass** |
| Admin boundary | `302` to admin login | **Pass** |
| API docs `/api/v1/docs` | `200`, “PWMS API” | **Pass** |

> **Remediation note.** The HSTS and `server_tokens` findings (O-01, O-02) are
> fixed in [`deploy/nginx/pwms.conf.example`](../../../../deploy/nginx/pwms.conf.example):
> the proxy now preserves the edge's `X-Forwarded-Proto`, sends HSTS, and sets
> `server_tokens off;`. Django's HSTS subdomain/preload flags now default to
> `False` for the shared wildcard. The table above remains the **pre-remediation**
> observation; re-verify after deployment. O-04 (API docs exposure) is unchanged.

**Test-environment status (resolved).** The evidence host now runs Python
**3.15.2**. The `oracledb` native extension imports cleanly (version 26.2.0), so
the two labels that previously segfaulted — `pwms.tests` and
`pwms.tests_executive` — now run locally. The full suite executed **1,227 tests,
all passing, in 550.6 s** on 10 December 2026; no test label is excluded. CI
remains the authoritative full-suite gate on its own Python 3.15 toolchain. The
former limitation is retained in the [Risk and Issue Register](./05%20Risk%20and%20Issue%20Register.md)
as **R-07, now closed**.

---

## 6. Conditions that must be met before cutover

The service is live; the following conditions record the assurance position at
10 December 2026. External verification is recorded in
[Document 10](./10%20Live%20Service%20Verification%20Record.md); signed records
remain the responsibility of the named owners.

| # | Condition | Status after live verification | Owner | Evidence |
| --- | --- | --- | --- | --- |
| C1 | UAT complete: all 10 critical scenarios pass; no open Severity 1 or 2 defect; workarounds recorded | **Not evidenced in this pack** — signed record to annex | IRPD Section Leader / Business Owner | Completed [UAT Form](../UAT%20Form.pdf) and workbook |
| C2 | Production environment configured: `SERVER=PROD`, `DEBUG=False`, real `SECRET_KEY`, `ALLOWED_HOSTS`, `IDNO_*` keys, database, SMTP, Redis, LDAP, SharePoint and API settings | **Partially evidenced** — production-mode routing and headers observed | Technical Lead / ICT | Signed [Deployment Checklist §2](./03%20Deployment%20Checklist.md#2-configuration-and-secrets); `check --deploy` output |
| C3 | Deployment checklist executed end to end, including backup, migration, static collection, smoke tests and rollback rehearsal | **Service live** — external cutover evidence recorded; internal steps to sign | Deployment team | Signed checklist; [Document 10](./10%20Live%20Service%20Verification%20Record.md) |
| C4 | Worker and hourly referral timer enabled and observed processing a real task | **Not externally observable** — operations record required | Operations | `systemctl status`, `journalctl`, queue evidence |
| C5 | Backup taken and a restore of the database and media verified in a non-production environment | **Not externally observable** — DBA record required | DBA / Operations | Restore rehearsal record |
| C6 | Residual risks in the Risk Register formally accepted by the Business Owner | **Not externally observable** — signed acceptance required | Business Owner | Signed [Governance Record](./06%20Governance%20and%20Sign-off%20Record.md) |

---

## 7. Document control and approvals

### 7.1 Version history

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 0.1 | 10 Dec 2026 | PWMS Technical Lead | Initial evidence pack |
| 1.0 | 10 Dec 2026 | PWMS Technical Lead | Issued for approval |
| 1.1 | 10 Dec 2026 | PWMS Technical Lead | Added live production verification (Document 10), live-status verdict and condition status |
| 1.2 | 10 Dec 2026 | PWMS Technical Lead | Added HSTS/proxy-header and `server_tokens` remediation; updated risk and checklist status |
| 1.3 | 10 Dec 2026 | PWMS Technical Lead | Python 3.15.2 upgrade: full 1,227-test suite passes locally; R-07 closed |
| 1.4 | 10 Dec 2026 | PWMS Technical Lead | Recorded successful GitHub Actions run #197 and advanced the evidence baseline to `00d39d2` |
| 1.5 | 10 Dec 2026 | PWMS Technical Lead | Confirmed Node 24 action update with CI run #198 (no annotations); I-09 closed |
| 1.6 | 10 Dec 2026 | PWMS Technical Lead | Recorded dependency audit: 59 Dependabot alerts traced to a stale export; regenerated requirements.txt and added audit/freshness gates |
| 1.7 | 10 Dec 2026 | PWMS Technical Lead | Recorded CodeQL remediation: stack-trace, DOM-XSS, logging and workflow-permission findings fixed |
| 1.8 | 10 Dec 2026 | PWMS Technical Lead | Added log-injection fix and extended-suite confirmation |
| 1.9 | 10 Dec 2026 | PWMS Technical Lead | Recorded CSP remediation: removed `eval()` from `simpleline.js` |
| 2.0 | 10 Dec 2026 | PWMS Technical Lead | Recorded CI run #202 and CodeQL run #32 success on `c35294b`; advanced the CI-verified commit |

### 7.2 Approval status

| Role | Name | Decision | Signature | Date |
| --- | --- | --- | --- | --- |
| Business Owner (IRPD) |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Project Sponsor |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Technical Lead |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| ICT Operations Manager |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |
| Security / Information Officer |  | ☐ Approve ☐ Approve with conditions ☐ Reject |  |  |

The detailed sign-off block, decision log and change-control rules are in
[Document 06](./06%20Governance%20and%20Sign-off%20Record.md).

### 7.3 Review cycle

This pack is reviewed at each of these points:

1. **Pre-UAT** — confirm scope and evidence baseline.
2. **Go/no-go** — confirm all six conditions in §6.
3. **Post-deployment (Day 1)** — confirm smoke tests and hypercare entry.
4. **Hypercare exit (Week 4)** — confirm benefits tracking and handover.

---

## 8. Regenerating the PDFs

The PDFs are generated from the Markdown sources with the project's own
`markdown` and `weasyprint` dependencies. From the repository root:

```bash
.venv/bin/python src/pwms/docs/go-live/build_pdfs.py
```

The script writes one PDF per numbered document into this folder and prints the
page count. Do not hand-edit a PDF; change the Markdown and rebuild.

---

## 9. Conventions

- **“Must”** = a go-live condition; **“Should”** = expected practice; **“May”** =
  optional.
- **Evidence status** uses: **Met**, **Met — verified**, **Partial**, **Not yet
  evidenced**, **Out of scope**.
- **Risk score** = likelihood × impact, each on a 1–5 scale (see
  [Risk Register §2](./05%20Risk%20and%20Issue%20Register.md#2-scoring-method)).
- Commands assume the production layout used by the service units:
  application at `/opt/pwms`, virtual environment at `/opt/pwms/.venv`,
  environment file at `/etc/pwms/pwms.env`, logs under `/var/log/pwms`.
  Adjust paths if the target host differs.
- No secret values appear in this pack. Secret names are listed so they can be
  verified, never their values.
