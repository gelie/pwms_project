# PWMS — Project Status Report

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 04 — Project Status Report
**Version:** 1.6
**Reporting period:** to 10 December 2026
**Status:** Live — hypercare
**Prepared by:** PWMS Technical Lead
**Classification:** Internal — Official
**Distribution:** Project Sponsor, Business Owner, Project Board, ICT Management

---

## 1. Executive dashboard

| Dimension | Status | Summary |
| --- | --- | --- |
| **Scope** | 🟢 Green | Agreed IRPD release scope delivered: four legislative instruments, Meetings/Events, RBAC, audit, referrals, documents, alerts, reporting, API |
| **Schedule** | 🟢 Green | Live in production on 10 December 2026; hypercare commenced |
| **Quality** | 🟢 Green | 1,227 tests passed locally (full suite, Python 3.15.2); GitHub Actions run #202 on `c35294b` green; CodeQL run #32 clean; lint, format, system check and migration drift clean |
| **Security** | 🟡 Amber | Strong controls in place; HSTS pending proxy deploy, API docs exposure to confirm, dependency and CodeQL scans clean but secret scanning and LDAP certificate validation outstanding |
| **Operations** | 🟡 Amber | Service live and reachable; backup/restore record, monitoring confirmation and a logrotate fix outstanding |
| **Benefits** | 🟡 Amber | Benefits framework defined; baseline data still to be collected |
| **Overall** | 🟢 **Green** | **Live** — external verification complete; documentary sign-offs and hypercare actions in progress |

**Status key:** 🟢 on track · 🟡 attention required · 🔴 off track / blocker · ⚪ not started.

---

## 2. Summary for management

PWMS is **live in production** at <https://workflows.parliament.gov.za/>. The
service manages the full lifecycle of delegation reports, international
resolutions, international agreements and bills, with role-based access, a
complete audit trail, referrals, SharePoint documents, alerts, reporting, a
meetings calendar and a scoped partner API. External verification on
10 December 2026 confirmed HTTPS availability, the sign-in page, HTTP→HTTPS
redirect, a valid Parliament TLS certificate, static delivery and the API
documentation endpoint.

The project is now in **hypercare**. The remaining work is assurance and
operational evidence, not feature delivery:

1. **Annex the signed UAT record.** The UAT pack exists (38 scenarios, 10
   critical); the signed results workbook is held by the Business Owner.
2. **Close or accept the live-verification findings** — HSTS absent (O-01),
   API docs publicly reachable (O-04) and nginx version disclosure (O-02).
3. **Annex the internal operational records** — worker/timer observation,
   backup and restore rehearsal, and residual-risk acceptance.

None of these is a functional defect. They are documentary closure and
low-risk hardening activities appropriate to the hypercare period.

---

## 3. Scope status

### 3.1 Delivered

| Workstream | Delivered | Evidence |
| --- | --- | --- |
| Workflow engine | Reusable state machine; guards; transitions | `tests_transitions`, design docs |
| Delegation reports | Lifecycle, ATC updates, participants | `tests_detail`, `tests_detail_actions` |
| International resolutions | Lifecycle and nesting | `tests_transitions`, `tests_detail` |
| International agreements | Lifecycle | `tests_transitions`, `tests_detail` |
| Bills | Lifecycle, versions, public status, tracker, webhook | `tests_bill_folders`, `tests_bill_webhooks` |
| Meetings / Events | Calendar, agenda, minutes, attendance, import/export | `tests_meetings` |
| Identity and groups | Users, MPTT groups, roles, memberships, delegations | `tests_groups`, `tests_authentication` |
| RBAC | Group/role/state permissions; referral access | `tests_transitions`, `tests_referral_access` |
| Referrals | Raise/respond/withdraw; deadlines; expiry | `tests_referrals` |
| Audit | CRUD, transitions, domain events, timeline | Audit tests, `tests_detail` |
| Documents | SharePoint attachments and version history | `tests_attachments` |
| Alerts and email | Bell, outbound log, rules, queue | `tests_notifications`, `tests_notification_audience` |
| Reporting | Builder, exports, instruments, shares, scheduling | `tests_reports` |
| Partner API | Scoped read API, tokens, throttling, docs | `tests_api` |
| Administration | Admin and 32 management commands | `tests_management_commands` |

### 3.2 Deferred / out of scope

| Item | Reason | Target |
| --- | --- | --- |
| Motions and Questions | Not started; outside current release | Post-go-live roadmap |
| SharePoint version restore and pinning | Requires additional Graph write permission | Post-go-live roadmap |
| Public citizen portal | Not in scope | Not planned |
| Formal accessibility assessment | Not performed | Post-go-live |
| Load/performance testing | Not performed | Hypercare / next release |

### 3.3 Scope changes

No scope change is requested in this report. Any change after approval must go
through the change-control process in [Document 06](./06%20Governance%20and%20Sign-off%20Record.md).

---

## 4. Schedule and milestones

| Milestone | Planned | Actual / forecast | Status |
| --- | --- | --- | --- |
| Functional build complete | Nov 2026 | Dec 2026 | 🟢 Complete |
| Automated quality gates clean | Dec 2026 | 10 Dec 2026 | 🟢 Complete |
| Evidence pack issued | Dec 2026 | 10 Dec 2026 | 🟢 Complete |
| UAT complete and signed | Dec 2026 | Signed record to annex | 🟡 Documentary |
| Go/No-Go decision | Dec 2026 | 10 Dec 2026 | 🟢 Complete |
| Production cutover | Dec 2026 / Jan 2027 | 10 Dec 2026 | 🟢 Complete — live |
| Live service verification | Dec 2026 | 10 Dec 2026 09:33 UTC | 🟢 Complete |
| CI green on `c35294b` | Dec 2026 | 10 Dec 2026 — run #202 and CodeQL #32 | 🟢 Complete |
| Hypercare exit | +4 weeks | Jan 2027 (forecast) | 🟡 In progress |
| Post-implementation review | +8 weeks | Feb 2027 (forecast) | ⚪ Not started |

The critical path has moved from readiness to **hypercare closure**: signed
acceptance records, live-finding remediation and the benefits baseline. No
further feature work is required for the current release.

---

## 5. Quality metrics

| Metric | Result | Target | Status |
| --- | --- | --- | --- |
| Tests passed (full local suite) | 1,227 | All pass | 🟢 |
| Test methods in repository | 1,227 | — | 🟢 |
| Test classes | 174 | — | 🟢 |
| Lint findings | 0 | 0 | 🟢 |
| Format drift | 0 (330 files) | 0 | 🟢 |
| Schema drift | 0 | 0 | 🟢 |
| Django system checks | 0 issues | 0 | 🟢 |
| Production deploy checks | 0 issues with production flags | 0 | 🟢 |
| Migration files | 73 | — | 🟢 |
| Coverage enforced | No | Yes (post-go-live) | 🟡 |
| Full suite in CI | Configured | Green on release commit | 🟢 Green — run #202 on `c35294b` |

**Caveat (resolved).** The earlier Python 3.15.0b1/`oracledb` collection segfault
is closed: the host now runs **Python 3.15.2**, `oracledb` imports cleanly, and
the full **1,227-test** suite passes locally in 550.6 s. R-07 is closed. GitHub
Actions run **#197** on `00d39d2` and run **#202** on `c35294b` also passed lint, migrations and tests, so the
CI gate is green.

---

## 6. Resources and effort

| Area | Position |
| --- | --- |
| Technical delivery | Complete for the release; Technical Lead available for hypercare |
| DBA | Required for backup, migration and restore rehearsal |
| ICT Operations | Required for host, TLS, proxy, services and monitoring |
| Security | Required for configuration review and residual-risk acceptance |
| Business / IRPD | Required for UAT, training and acceptance |
| Change / Communications | Required for cutover communications and user readiness |

**Key-person risk.** The system is documented extensively, but the Technical Lead
remains the primary knowledge holder for the workflow engine and integrations.
Handover and cross-training are part of the hypercare plan (R-16).

---

## 7. Risks and issues summary

| Ref | Risk / issue | Rating | Direction | Owner |
| --- | --- | --- | --- | --- |
| R-01 | UAT incomplete or critical scenarios fail | Critical | Stable | Business Owner |
| R-02 | Production configuration error | Critical | Improving | Technical Lead |
| R-03 | Background worker not running | Medium | Improving | Operations |
| R-05 | Oracle organisation mapping gaps | Medium | Stable | Technical Lead |
| R-06 | Single-host topology | High | Stable | ICT |
| R-07 | Local test toolchain segfault | Closed | → | Technical Lead |
| R-09 | No dependency/secret scanning | High | Stable | Security |
| R-10 | LDAP certificate validation relaxed | Medium | Stable | Security |
| R-12 | SharePoint site membership drift | Medium | Stable | Business / ICT |
| R-14 | No penetration test | High | Stable | Security |

The full register, with likelihood, impact, score, mitigation and review date, is
[Document 05](./05%20Risk%20and%20Issue%20Register.md).

---

## 8. Decisions and actions

### 8.1 Decisions — position after go-live

| # | Decision | Status | Owner |
| --- | --- | --- | --- |
| D-01 | Approve the go-live approach | Taken — service live | Sponsor |
| D-02 | Confirm the production cutover window | Taken — cutover 10 Dec 2026 | Sponsor / ICT |
| D-03 | Accept the residual risks in Document 05 | Signed acceptance to annex | Business Owner |
| D-04 | Confirm the hypercare owner and rota | Confirm at hypercare kick-off | Business Owner |
| D-05 | Confirm the benefits measurement owner and baseline | Confirm by cutover + 2 weeks | Business Owner / Finance |

### 8.2 Actions in flight

| # | Action | Owner | Due | Status |
| --- | --- | --- | --- | --- |
| A-01 | Annex the completed and signed UAT record | IRPD Section Leader | Hypercare week 2 | Record to annex |
| A-02 | Prepare `/etc/pwms/pwms.env` for production and dual-review | Technical Lead / ICT | T-2 days | Done — service live |
| A-03 | Annex the pre-deployment backup and restore rehearsal record | DBA | Hypercare week 1 | Record to annex |
| A-04 | Align logrotate unit names | Operations | Hypercare week 1 | Open |
| A-05 | Run the full test suite in CI on the release commit | Technical Lead | Hypercare week 1 | Done — run #202 green on `c35294b`; CodeQL #32 clean |
| A-06 | Confirm worker and timer are enabled and monitored | Operations | Hypercare week 1 | Confirm |
| A-07 | Remove or secure local database dumps and CSVs | DBA / Technical Lead | Hypercare week 1 | Open |
| A-08 | Schedule dependency and secret scanning | Security | Hypercare | Dependency scanning added (`uv audit`); secret scanning still open |
| A-09 | Collect baseline KPI data | Business Owner | Cutover + 2 weeks | Open |
| A-10 | Close or accept live findings O-01, O-02 and O-04 | ICT / Security | Hypercare week 2 | O-01/O-02 mitigation implemented — pending deployment; O-04 open |
| A-11 | Annex Document 10 (live verification) and raw capture | Technical Lead | Done | Complete |

---

## 9. Financial status

This report does **not** assert a budget position or a monetary benefit. The
project’s financial records are held by the accountable finance owner. The pack
records the operational model and the benefits measurement framework; it does not
replace the approved business case or the financial report.

If a budget variance exists, it should be recorded in the project board minutes
and linked to the change-control process.

---

## 10. Next reporting period

The next report will be issued **during hypercare** and will cover:

1. Signed UAT and service-acceptance records annexed to the Governance Record.
2. Live-verification findings closed or formally accepted.
3. Worker, queue, backup and restore evidence.
4. Hypercare incidents and service levels.
5. Benefits baseline and the first KPI reading.
6. Any change requests or scope decisions.

---

## 11. Conclusion

PWMS is live in production and externally verified. The project delivered the
agreed system, executed the controlled cutover and recorded the evidence that the
service is reachable and securely transported. The remaining work is documentary
closure — signed acceptance, restore and worker evidence, and low-risk security
hardening — managed through hypercare. The release can be declared formally
accepted once those records are annexed to the Governance Record.

**Prepared by:** ______________________  **Date:** __________

**Accepted by (Sponsor):** ______________________  **Date:** __________
