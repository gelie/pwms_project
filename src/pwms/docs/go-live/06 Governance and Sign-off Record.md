# PWMS — Governance and Sign-off Record

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 06 — Governance and Sign-off Record
**Version:** 1.2
**Date:** 10 December 2026
**Status:** Live — formal acceptance signatures outstanding
**Owner:** Project Sponsor
**Classification:** Internal — Official
**Purpose:** Define who decides, how changes are controlled, and where the
go-live decision is formally recorded.

---

## 1. Governance structure

| Body / role | Responsibility | Authority |
| --- | --- | --- |
| **Project Sponsor** | Owns the business case, budget and go-live decision | Final approval |
| **Business Owner (IRPD)** | Owns the business requirements, UAT acceptance and benefits | Accepts the system and residual risks |
| **Project Board** | Monitors scope, schedule, risk and benefits | Approves scope/change and go/no-go recommendation |
| **Technical Lead** | Owns the design, build, quality gates and technical readiness | Confirms technical readiness |
| **ICT Operations Manager** | Owns hosting, services, backup, monitoring and support | Confirms operational readiness |
| **Security / Information Officer** | Owns security policy, risk acceptance and incident response | Confirms security readiness |
| **Release Manager** | Owns the deployment checklist, change record and cutover | Executes the release |
| **DBA** | Owns database backup, migration and restore | Confirms data recoverability |
| **Change Advisory Board (CAB)** | Reviews and approves the production change | Approves the change window |

---

## 2. RACI matrix

**R** = responsible, **A** = accountable, **C** = consulted, **I** = informed.

| Activity | Sponsor | Business Owner | Project Board | Technical Lead | ICT Ops | Security | Release Mgr | DBA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Approve scope | A | C | R | C | I | I | I | I |
| Approve go-live | A | R | C | C | C | C | I | I |
| Complete UAT | I | A | I | C | I | I | I | I |
| Confirm technical readiness | I | I | I | A/R | C | C | C | C |
| Confirm operational readiness | I | I | I | C | A/R | C | C | C |
| Confirm security readiness | I | I | I | C | C | A/R | I | I |
| Execute deployment | I | I | I | C | R | C | A | R |
| Backup and restore | I | I | I | C | C | I | C | A/R |
| Accept residual risk | A | R | C | C | C | C | I | I |
| Approve change | I | I | A | C | C | C | R | C |
| Sign off service acceptance | I | A | I | R | R | C | R | C |
| Benefits tracking | I | A/R | C | I | I | I | I | I |

---

## 3. Approval gates and evidence

| Gate | Decision | Required evidence | Decision maker | Record |
| --- | --- | --- | --- | --- |
| **G0 — Scope and evidence baseline** | The release scope and evidence baseline are agreed | This pack at the baseline commit | Project Board | §6 decision log |
| **G1 — Technical readiness** | The build passes quality gates and the deployment is prepared | Evidence Report; CI run; deployment checklist §2–§4 | Technical Lead | §7 signature |
| **G2 — Business acceptance** | UAT is passed and the business accepts the system | Completed UAT form and workbook | Business Owner | §7 signature |
| **G3 — Security and risk acceptance** | Residual risks are accepted and security controls verified | Risk Register; security verification in checklist §9 | Security Officer + Business Owner | §7 signature |
| **G4 — Go/No-Go** | Proceed, defer or cancel the cutover | All of the above; deployment checklist §6 | Sponsor | §6 decision log |
| **G5 — Service acceptance** | The deployed service is accepted into support | Smoke tests; hypercare entry; handover checklist | Business Owner + ICT Ops | §7 signature |
| **G6 — Hypercare exit** | The service moves to normal support | Four weeks of stable operation; benefits baseline live | Business Owner + ICT Ops | §8 |

**No gate may be skipped.** A gate may be conditionally passed only if the
condition, owner and due date are recorded in the decision log.

---

## 4. Decision log

| ID | Date | Decision | Rationale | Decision maker | Status |
| --- | --- | --- | --- | --- | --- |
| D-01 | 10 Dec 2026 | Approve the go-live approach | Evidence supports a controlled launch subject to conditions | Sponsor | Taken — service live |
| D-02 | 10 Dec 2026 | Confirm the cutover window | Operational readiness and user availability | Sponsor / ICT | Taken — cutover executed |
| D-03 |  | Accept residual risks R-04, R-06, R-09, R-10, R-12, R-14, R-17 | Mitigations are proportionate for a first release | Business Owner | Proposed — signature to annex |
| D-04 |  | Confirm the hypercare owner and rota | Need a named owner for the four-week period | Business Owner | Proposed |
| D-05 |  | Confirm the benefits baseline owner | Benefits must be measured against a baseline | Business Owner / Finance | Proposed |
| D-06 |  | Approve the change record for production | CAB needs the release scope and rollback | CAB | Proposed |
| D-07 | 10 Dec 2026 | Record that PWMS is live in production | External verification at 09:33 UTC confirmed HTTPS availability, sign-in page, TLS certificate, headers and API docs | Technical Lead (verification) | Recorded — see Document 10 |
| D-08 | 10 Dec 2026 | Record the automated quality gate | GitHub Actions run #197 on `00d39d2` passed lint, migrations and tests | Technical Lead | Recorded — see Document 02 |
| D-09 | 10 Dec 2026 | Record the final release gate | GitHub Actions run #202 and CodeQL run #32 on `c35294b` both succeeded (Python, JavaScript/TypeScript and Actions clean) | Technical Lead | Recorded — see Document 02 |

---

## 5. Change control

### 5.1 What requires a change request

Any of the following after the baseline is frozen:

- a code change that affects behaviour, security or data;
- a schema migration;
- a configuration change to `/etc/pwms/pwms.env` that affects security, email,
  integrations or access;
- a change to the deployment topology, reverse proxy or TLS;
- a change to the UAT-accepted scope.

### 5.2 Change process

1. **Raise** the change with the Release Manager, including the reason, impact,
   rollback and test evidence.
2. **Assess** the impact on scope, schedule, risk and benefits.
3. **Approve** through the Project Board (or the CAB for production changes).
4. **Record** the decision in §4.
5. **Implement** under the deployment checklist.
6. **Verify** and update the evidence pack.

### 5.3 Emergency change

An emergency change (security incident, service outage) may be approved by the
Sponsor, Technical Lead and Security Officer jointly, with the CAB informed
afterwards. The change must still be recorded, tested where possible, and
reviewed at the next Project Board.

### 5.4 Baseline control

| Item | Baseline | Change authority |
| --- | --- | --- |
| Release commit | `00d39d2990a83b9c7a9d0d481d77ce8617e3df6f` | Release Manager + Technical Lead |
| Scope | IRPD release scope in Document 04 §3 | Project Board |
| Evidence pack | Version 1.1, 10 Dec 2026 | Technical Lead |
| Live verification record | Document 10 + raw capture, 10 Dec 2026 | Technical Lead |
| Production configuration | `/etc/pwms/pwms.env` (secret) | Technical Lead + ICT + Security |
| UAT acceptance | Completed form and workbook | Business Owner |

---

## 6. Go/No-Go record

> **Post-decision note (10 December 2026).** The go/no-go decision was taken and
> the service is live at <https://workflows.parliament.gov.za/>. The formal
> signatures below remain to be completed where they are not already held on
> file. External proof of live is in
> [Document 10](./10%20Live%20Service%20Verification%20Record.md); internal
> operational records (UAT, restore, worker, risk acceptance) should be annexed
> to this record before formal service acceptance.

**Meeting date/time:** ______________________
**Chair:** ______________________
**Attendees:** ____________________________________________________________

| Condition | Met? | Evidence reference |
| --- | --- | --- |
| C1 — UAT signed off; 10/10 critical pass; no open S1/S2 | ☐ |  |
| C2 — Production configuration verified | ☐ |  |
| C3 — Deployment checklist executed | ☐ |  |
| C4 — Worker and timer observed | ☐ |  |
| C5 — Restore rehearsal complete | ☐ |  |
| C6 — Residual risks accepted | ☐ |  |

**Decision:** ☐ GO ☐ GO WITH CONDITIONS ☐ NO-GO / DEFER

**Conditions (if any):**

1. __________________________________________________________________________
2. __________________________________________________________________________
3. __________________________________________________________________________

**Decision maker:** ______________________  **Signature:** ______________________
**Date/time:** ______________________

---

## 7. Sign-off blocks

### 7.1 Technical readiness

I confirm that the release at commit `00d39d2` passes the automated quality gates
described in the Evidence Report, that the deployment checklist has been prepared,
and that the technical conditions for go-live are met.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | Technical Lead |  |  |
|  | Release Manager |  |  |

### 7.2 Business acceptance

I confirm that UAT has been completed in accordance with the UAT form, that all
critical scenarios have passed, that no Severity 1 or 2 defect remains open, and
that the IRPD section accepts the system for go-live.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | Business Owner (IRPD) |  |  |
|  | IRPD Section Leader |  |  |

### 7.3 Security and risk acceptance

I confirm that the security controls have been reviewed, the production
configuration meets the required standard, and the residual risks in Document 05
are accepted subject to the recorded conditions.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | Security / Information Officer |  |  |
|  | Business Owner (risk acceptance) |  |  |

### 7.4 Operational readiness

I confirm that hosting, services, backup/restore, monitoring and support are ready,
and that the service can be handed over to normal support after hypercare.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | ICT Operations Manager |  |  |
|  | DBA |  |  |

### 7.5 Final approval

I approved the go-live of PWMS subject to the conditions recorded in this
document. The service is live.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | Project Sponsor |  |  |

### 7.6 Post-deployment service acceptance

I confirm that the production service has been verified live at
`https://workflows.parliament.gov.za/`, that the external verification evidence
in Document 10 is accepted, and that the findings recorded there (O-01, O-02 and
O-04) are either closed or accepted with an owner and due date.

| Name | Role | Signature | Date |
| --- | --- | --- | --- |
|  | Business Owner (IRPD) |  |  |
|  | ICT Operations Manager |  |  |
|  | Security / Information Officer |  |  |
|  | Technical Lead |  |  |

---

## 8. Hypercare exit

The service exits hypercare when all of the following are true:

- [ ] Four weeks have elapsed since cutover.
- [ ] No open Severity 1 incident.
- [ ] Severity 2 incidents are closed or have an agreed plan.
- [ ] Service levels have been met for three consecutive weeks.
- [ ] Backup and restore have been verified at least once in production.
- [ ] The benefits baseline is recorded and the first KPI reading is taken.
- [ ] The support team has accepted the runbooks and handover.
- [ ] The post-implementation review date is set.

**Hypercare exit decision:** ☐ Approved ☐ Deferred (reason below)

**Reason / actions:**

______________________________________________________________________________

**Signed:** ______________________ (Business Owner)  **Date:** __________
**Signed:** ______________________ (ICT Operations)  **Date:** __________

---

## 9. Post-implementation review

The post-implementation review (PIR) is held eight weeks after cutover. It covers:

1. Whether the intended benefits are on track.
2. Incidents, service levels and user feedback.
3. Whether the residual risks have changed.
4. Lessons learned and actions for the next release.
5. The roadmap for deferred items (Motions, Questions, SharePoint restore/pinning,
   performance testing, accessibility).

**PIR date:** ______________________  **Owner:** ______________________

---

## 10. Document retention

This pack, the signed UAT form, the deployment checklist, the risk acceptance and
the go/no-go record are retained in the project repository and the official
records system in accordance with Parliament's records management policy.

| Record | Retention owner | Location |
| --- | --- | --- |
| Signed governance record | Project Sponsor | Official records |
| UAT form and workbook | Business Owner | IRPD records |
| Deployment checklist and logs | ICT Operations | Operations records |
| Evidence pack | Technical Lead | Repository + records |
| Risk acceptance | Business Owner | Official records |
