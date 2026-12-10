# PWMS — Risk and Issue Register

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 05 — Risk and Issue Register
**Version:** 1.9
**Date:** 10 December 2026
**Status:** Live — hypercare
**Owner:** PWMS Technical Lead
**Risk owner (business):** Business Owner, IRPD
**Classification:** Internal — Official
**Review cadence:** Weekly during hypercare; monthly thereafter

---

## 1. Purpose

This register records the risks and issues that could affect the go-live, the
realisation of benefits, or the safe operation of PWMS. It is a live document:
each review updates the score, the mitigation status and the owner.

A **risk** is something that may happen. An **issue** is something that has
happened and needs resolution.

---

## 2. Scoring method

Likelihood and impact are each scored 1–5. The score is their product.

| Likelihood | Meaning | Impact | Meaning |
| --- | --- | --- | --- |
| 1 | Rare | 1 | Negligible |
| 2 | Unlikely | 2 | Minor |
| 3 | Possible | 3 | Moderate |
| 4 | Likely | 4 | Major |
| 5 | Almost certain | 5 | Critical |

| Score | Rating | Response |
| --- | --- | --- |
| 1–4 | **Low** | Accept; monitor |
| 5–9 | **Medium** | Mitigate; assign owner and date |
| 10–14 | **High** | Active mitigation; escalate to project board |
| 15–25 | **Critical** | Stop/go decision; sponsor involvement |

Scores below show **current residual** exposure after the stated mitigation.

---

## 3. Go-live risks

| ID | Risk | Category | L | I | Score | Rating | Mitigation / control | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | UAT is not completed, or critical scenarios fail, so business acceptance is not proven | Acceptance | 3 | 5 | 15 | **Critical** | Complete the UAT form and workbook; block go-live on any open S1/S2; agree workarounds for other defects; Business Owner signs | Business Owner / IRPD Section Leader | Open |
| R-02 | Production configuration error (DEBUG on, wrong hosts, missing keys, weak secret) | Configuration | 3 | 5 | 15 | **Critical** | Dual review of `/etc/pwms/pwms.env`; `check --deploy` clean; checklist §3; no secret in git | Technical Lead / ICT | Open |
| R-03 | Background worker is not running, so alerts, scheduled shares and webhooks do not send | Operations | 2 | 4 | 8 | Medium | Enable `pwms-tasks.service`; observe a real task; monitor pending/failed rows; hypercare check | Operations | Open |
| R-04 | SharePoint version restore and “version tabled” pinning are not available | Functional | 4 | 3 | 12 | **High** | Keep the filed version separately; record as a known limitation; schedule the Graph permission work post-go-live | Business Owner / Technical Lead | Open |
| R-05 | Oracle organisation mapping leaves some users or groups unresolved | Data | 3 | 3 | 9 | Medium | Run `audit_group_mapping` and `validate_memberships`; maintain `group_aliases.csv`; reconcile in hypercare | Technical Lead | Open |
| R-06 | Single application host: a host failure takes the service down | Availability | 2 | 5 | 10 | **High** | Maintenance windows; tested restore; consider a standby host or load balancer post-go-live | ICT | Open |
| R-07 | Local Python 3.15.0b1 + `oracledb` segfault prevents collecting two test labels | Quality | 2 | 2 | 4 | Low | Rely on the CI full-suite run; pin the release interpreter; consider lazy Oracle import | Technical Lead | **Closed** — Python 3.15.2 runs the full suite; CI run #197 green |
| R-08 | Logrotate references `pwms-web.service` / `pwms-worker.service` while units are `pwms.service` / `pwms-tasks.service` | Operations | 3 | 2 | 6 | Medium | Align the names or the postrotate command; test `logrotate -d` | Operations | Open |
| R-09 | No dependency vulnerability or secret scanning in CI | Security | 3 | 4 | 12 | **High** | Dependency scanning added: `uv audit --locked` plus a requirements-freshness gate in CI (clean on 10 Dec 2026). CodeQL code scanning is also clean after remediation. A secret scanner is still outstanding | Security | **Partially mitigated** — secret scanning remains |
| R-10 | LDAP connection does not validate the server certificate (`OPT_X_TLS_ALLOW`) | Security | 2 | 4 | 8 | Medium | Restrict to the controlled internal network; prefer LDAPS/STARTTLS with validation; record acceptance | Security | Open |
| R-11 | Queue failures are visible only in rows and logs; no dead-letter dashboard | Operations | 3 | 3 | 9 | Medium | Monitor failed `Notification` and `BackgroundTask`; add a dashboard post-go-live | Operations | Open |
| R-12 | SharePoint site membership is curated manually and can drift from PWMS groups | Access control | 3 | 3 | 9 | Medium | Periodic access review; document the mapping; consider Graph `Sites.Manage.All` later | Business / ICT | Open |
| R-13 | No load/performance test; capacity assumptions are unvalidated | Performance | 3 | 3 | 9 | Medium | Measure key transactions in hypercare; tune Gunicorn/DB; set a review trigger | Technical Lead | Open |
| R-14 | No penetration test or independent vulnerability assessment | Security | 3 | 4 | 12 | **High** | Commission a test pre-go-live or accept the residual risk with compensating controls | Security / Sponsor | Open |
| R-15 | Data retention and access-review policy is not defined | Compliance | 3 | 3 | 9 | Medium | Business Owner to define retention and review cadence; implement in the next release | Business Owner | Open |
| R-16 | Key-person dependency on the Technical Lead | Resourcing | 3 | 3 | 9 | Medium | Documentation pack, runbooks, cross-training, hypercare shadowing | Project Sponsor | Open |
| R-17 | Migration rollback is untested; reverse migration may be unsafe | Data | 2 | 5 | 10 | **High** | Pre-deployment backup; restore rehearsal; default rollback is restore, not reverse migration | DBA | Open |
| R-18 | Low user adoption or incomplete training | Change | 3 | 3 | 9 | Medium | Induction, training manual, quick reference, floor-walking in hypercare; track usage | Business Owner | Open |
| R-19 | SMTP relay rejects or delays mail | Integration | 2 | 3 | 6 | Medium | Test the relay; monitor `Notification.error`; agree a sending domain and rate | Operations | Open |
| R-20 | Partner API credentials are not rotated or are over-scoped | Integration | 2 | 4 | 8 | Medium | Register only needed scopes; rotate secrets; review `ApiUsageLog`; set a rotation reminder | Technical Lead | Open |
| R-21 | AD/LDAP outage prevents directory sign-in | Integration | 2 | 3 | 6 | Medium | Local fallback backend and break-glass superuser; test the fallback; monitor the directory | ICT / Security | Open |
| R-22 | HSTS header is absent, so browsers are not instructed to enforce HTTPS on later visits | Security | 3 | 3 | 9 | Medium | Add `Strict-Transport-Security` at the proxy and preserve `X-Forwarded-Proto`; interim HTTPS redirect and valid TLS reduce exposure | ICT / Security | Mitigation implemented — pending deployment |
| R-23 | API documentation is publicly reachable without authentication | Security | 2 | 3 | 6 | Medium | Restrict `/api/v1/docs` at the proxy or obtain formal Security Officer acceptance of the exposure | Security Officer / ICT | Open — live finding O-04 |
| R-24 | Server header discloses the nginx version | Security | 2 | 2 | 4 | Low | Set `server_tokens off;` or strip the header at the edge | ICT Operations | Mitigation implemented — pending deployment |

---

## 4. Issues log

| ID | Issue | Date raised | Severity | Impact | Action | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| I-01 | Local test collection segfaults in `oracledb` on Python 3.15.0b1 | 10 Dec 2026 | Medium | Two test labels not runnable locally | Confirm a green full-suite CI run; pin the interpreter; consider lazy import | Technical Lead | **Closed** — Python 3.15.2; CI run #197 green |
| I-02 | Logrotate service names do not match the installed units | 10 Dec 2026 | Medium | Log reopen is a silent no-op | Update the logrotate config and test | Operations | Open |
| I-03 | A full local database dump (`local_pwms.sql`, ~11 MB) and a referral CSV are on the host | 10 Dec 2026 | High | Potential exposure of operational data | Remove or secure; confirm not in the release artefact; restrict access | DBA / Technical Lead | Open |
| I-04 | The checked-in `.coverage` file references a developer path and cannot be reported | 10 Dec 2026 | Low | No local coverage number | Regenerate in CI; add `fail_under` when trusted | Technical Lead | Open |
| I-05 | `EPETITION_BASE_URL` / `X_APP_KEY` exist in `.env` but are unused by the code | 10 Dec 2026 | Low | Configuration confusion | Confirm and remove if obsolete | Technical Lead | Open |
| I-06 | HSTS header absent at live verification | 10 Dec 2026 | Medium | Browsers not instructed to enforce HTTPS | Proxy config prepared; deploy and verify | ICT / Security | Mitigation implemented — pending deployment |
| I-07 | `/api/v1/docs` returns `200` without authentication | 10 Dec 2026 | Medium | API surface is discoverable | Restrict at the proxy or accept formally | Security Officer | Open |
| I-08 | `Server: nginx/1.20.1` discloses the proxy version | 10 Dec 2026 | Low | Minor reconnaissance aid | `server_tokens off;` prepared; deploy and verify | ICT Operations | Mitigation implemented — pending deployment |
| I-09 | CI warns that `actions/checkout@v4`, `actions/upload-artifact@v4` and `astral-sh/setup-uv@v5` target deprecated Node.js 20 | 10 Dec 2026 | Low | Actions forced onto Node.js 24; may break on a future runner change | Updated to `checkout@v7.0.1`, `upload-artifact@v7.0.2`, `setup-uv@v10.4.2` (all `node24`) | Technical Lead | **Closed** — CI run #198 on `0ba52ad` green; no annotations |
| I-10 | Dependabot raised 59 alerts (8 critical, 33 high, 18 moderate) because `requirements.txt` had drifted from `uv.lock` | 10 Dec 2026 | High | Stale pins included Pillow 12.3.0, certifi 2026.7.22 and Brotli 1.2.0; several Pillow advisories allow memory corruption or RCE | Regenerated `requirements.txt` from `uv.lock`; added CI dependency-audit and requirements-freshness gates; both scanners now clean | Technical Lead | **Closed** — `uv audit` and OSV report 0 vulnerabilities |
| I-11 | CodeQL flagged two stack-trace exposures, a DOM-XSS sink, clear-text logging of user fields, a log-injection warning, and missing workflow permissions | 10 Dec 2026 | High | Exception details and personal data could reach clients/logs; rich-text editor parsed stored HTML | Generic error responses, log only user id/count, remove the user bill number from the warning, seed the editor from server-sanitised DOM, and declare `permissions: contents: read` | Technical Lead | **Closed** — default and extended CodeQL reruns clean; hosted CodeQL run #32 on `c35294b` clean |
| I-12 | Production CSP blocked `simpleline.js` because `calc()` used `eval()` | 10 Dec 2026 | High | Workflow status arrows failed to draw; console logged `EvalError` | Replaced `eval()` with a tokenizer and arithmetic parser; CSP remains strict | Technical Lead | **Closed** — parser unit-tested; CI #202 and CodeQL #32 green on `c35294b` |

---

## 5. Assumptions

| ID | Assumption | Impact if false | Owner |
| --- | --- | --- | --- |
| A-01 | The production host meets the OS, Python and system-library prerequisites | Deployment fails | ICT |
| A-02 | The production database is PostgreSQL and can be backed up/restored by the DBA | Data risk | DBA |
| A-03 | The reverse proxy terminates TLS and serves static/media | UI broken or insecure | ICT |
| A-04 | The AD bind account and directory are available | Sign-in falls back to local only | ICT / Security |
| A-05 | The Graph app registration has the permissions used by the document features | Documents unavailable | ICT |
| A-06 | The Oracle sync account can read the required organisation data | Identity data stale | Technical Lead |
| A-07 | The SMTP relay accepts the configured sender | Alerts not delivered | Operations |
| A-08 | The Business Owner can complete UAT within the agreed window | Go-live delayed | Business Owner |
| A-09 | Redis is available for exact throttling | Throttle is per process | Operations |
| A-10 | The release commit is the commit tested and deployed | Evidence invalid | Release Manager |

---

## 6. Dependencies

| Dependency | Needed for | Owner | Status |
| --- | --- | --- | --- |
| UAT testers and section leader | Acceptance | Business Owner | Pending |
| DBA for backup/restore | Recoverability | ICT | Pending |
| TLS certificate and DNS | Public service | ICT | Confirm |
| AD service account | Sign-in | ICT / Security | Confirm |
| Graph app registration and permissions | Documents | ICT | Confirm |
| Oracle connectivity | Identity sync | Technical Lead | Confirm |
| SMTP relay | Alerts | Operations | Confirm |
| Change/CAB approval | Cutover | Release Manager | Pending |

---

## 7. Review and escalation

- **Weekly** until go-live: review all Critical/High risks and all open issues.
- **Fortnightly** during hypercare: review incidents, KPI baseline and risk
  changes.
- **Monthly** thereafter: review the register with the service owner.
- **Escalation:** any Critical risk, or a High risk that cannot be mitigated
  before cutover, goes to the Project Sponsor and Business Owner for a go/no-go
  decision.

### 7.1 Risk acceptance

The Business Owner accepts the residual risks listed below. Acceptance means the
risk is understood, the mitigation is proportionate, and the residual exposure is
tolerated for the go-live.

| Risk IDs accepted | Accepted by | Signature | Date | Conditions |
| --- | --- | --- | --- | --- |
| R-04, R-06, R-09, R-10, R-12, R-14, R-17, R-22, R-23 |  |  |  |  |

---

## 8. Register change history

| Version | Date | Change | Author |
| --- | --- | --- | --- |
| 0.1 | 10 Dec 2026 | Initial register | Technical Lead |
| 1.0 | 10 Dec 2026 | Issued for go-live decision | Technical Lead |
| 1.1 | 10 Dec 2026 | Added live-verification findings R-22 to R-24 and issues I-06 to I-08; updated status for hypercare | Technical Lead |
| 1.2 | 10 Dec 2026 | Recorded HSTS/proxy-header and `server_tokens` remediation as implemented in the repository, pending deployment | Technical Lead |
| 1.3 | 10 Dec 2026 | Closed R-07/I-01: Python 3.15.2 runs the full 1,227-test suite locally | Technical Lead |
| 1.4 | 10 Dec 2026 | Recorded CI run #197 success; added Node.js 20 action-deprecation issue I-09 | Technical Lead |
| 1.5 | 10 Dec 2026 | Updated CI actions to Node 24 releases (checkout v7.0.1, upload-artifact v7.0.2, setup-uv v10.4.2) | Technical Lead |
| 1.6 | 10 Dec 2026 | Closed I-09: CI run #198 green on `0ba52ad` with no annotations | Technical Lead |
| 1.7 | 10 Dec 2026 | Closed I-10: regenerated requirements.txt from uv.lock; added dependency audit and freshness gates; R-09 partially mitigated | Technical Lead |
| 1.8 | 10 Dec 2026 | Closed I-11: fixed CodeQL stack-trace, DOM-XSS, logging and workflow-permission findings | Technical Lead |
| 1.9 | 10 Dec 2026 | Closed I-12: removed eval from simpleline.js and replaced it with a safe arithmetic parser | Technical Lead |
| 2.0 | 10 Dec 2026 | Confirmed CI run #202 and CodeQL run #32 success on `c35294b`; I-11 and I-12 corroborated by hosted scans | Technical Lead |
