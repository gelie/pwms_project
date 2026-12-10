# PWMS — Benefits Realisation and KPI Framework

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 08 — Benefits Realisation and KPI Framework
**Version:** 1.1
**Date:** 10 December 2026
**Status:** Live — baseline period begins 10 December 2026
**Owner:** Business Owner, IRPD
**Supported by:** PWMS Technical Lead
**Classification:** Internal — Official

---

## 1. Purpose

This framework defines how the benefits of PWMS will be measured after go-live.
It is deliberately conservative: it does **not** assert a monetary saving or a
benefit that has not been baselined. Instead, it defines the measures, the data
source, the owner and the cadence so that benefits can be evidenced and, where
appropriate, quantified with Finance.

The framework supports the post-implementation review (PIR) at eight weeks and the
ongoing service review.

---

## 2. Benefit profile

| ID | Benefit | Type | Who benefits | Mechanism |
| --- | --- | --- | --- | --- |
| B-01 | One trustworthy register per instrument | Efficiency / control | IRPD, committees, management | Replaces scattered spreadsheets and inboxes |
| B-02 | Visible status and ownership | Transparency | All users, management | Dashboard, record status, progress, deadlines |
| B-03 | Complete accountability | Compliance | Parliament, audit, management | Audit trail, transition log, event log |
| B-04 | Correct authorisation | Risk reduction | Parliament, information security | RBAC at group/role/state; scoped API |
| B-05 | Reduced manual chasing | Efficiency | IRPD staff | Alerts, reminders, scheduled reports |
| B-06 | Faster, consistent reporting | Efficiency / quality | Management, committees | Report builder, exports, formal documents |
| B-07 | Safer sharing | Risk reduction | IRPD, partners | Token shares, read-only API scopes |
| B-08 | Better meeting administration | Efficiency | Committee secretaries | Calendar, agendas, minutes, attendance |
| B-09 | Protected personal data | Compliance | Data subjects, Parliament | Encrypted ID numbers, access control |
| B-10 | Institutional memory | Continuity | Parliament | Durable records, audit history, documents |

---

## 3. KPI framework

### 3.1 KPI table

Baselines are marked **TBB** (“to be baselined”) where no reliable pre-PWMS figure
exists. Targets are **proposed** and must be confirmed by the Business Owner.

| ID | KPI | Definition | Baseline | Target (proposed) | Frequency | Owner | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| K-01 | Instruments managed in PWMS | Count of active records per instrument | TBB | 100% of in-scope instruments | Monthly | Business Owner | PWMS registers |
| K-02 | Shadow registers retired | Number of spreadsheets/local lists still in use | TBB | 0 by month 3 | Monthly | Business Owner | Section audit |
| K-03 | Records with complete ownership | % of records with owner and assignee set | TBB | ≥ 95% | Monthly | Business Owner | PWMS data |
| K-04 | Overdue records | Count and % of records past deadline | TBB | Downward trend; ≤ 5% by month 3 | Weekly | Business Owner | Dashboard |
| K-05 | Transition timeliness | Median days per stage vs. agreed target | TBB | Meet the agreed stage target | Monthly | Business Owner | Transition log |
| K-06 | Referral response time | Median days from referral to response | TBB | Within the referral deadline | Monthly | Business Owner | Referral data |
| K-07 | Audit completeness | % of sampled changes with actor, time and field diff | TBB | 100% | Quarterly | Internal audit | Audit log |
| K-08 | Unauthorised-access incidents | Confirmed incidents of wrong access | TBB | 0 | Monthly | Security | Incident log |
| K-09 | Access-review completion | % of groups/roles reviewed on schedule | TBB | 100% quarterly | Quarterly | Security / Business | Review record |
| K-10 | Alerts delivered | % of queued alerts sent successfully | TBB | ≥ 99% | Weekly | Operations | `Notification` |
| K-11 | Report turnaround | Median time to produce a standard report | TBB | Reduced vs. baseline | Monthly | Business Owner | User survey / logs |
| K-12 | Export success | % of report exports that succeed | TBB | ≥ 99% | Monthly | Technical Lead | Application log |
| K-13 | Meeting admin time | Time to prepare agenda/minutes/attendance | TBB | Reduced vs. baseline | Monthly | Committee secretaries | Survey |
| K-14 | API availability | % of successful API responses (non-5xx) | TBB | ≥ 99.5% | Monthly | Technical Lead | `ApiUsageLog` |
| K-15 | API throttling | % of requests returning `429` | TBB | Within agreed partner limits | Monthly | Technical Lead | `ApiUsageLog` |
| K-16 | Service availability | % of business hours the login page is available | TBB | ≥ 99.5% | Monthly | Operations | Monitoring |
| K-17 | Incident resolution | % of S1/S2 resolved within target | TBB | ≥ 90% | Monthly | Operations | Incident log |
| K-18 | Backup success | % of scheduled backups successful | TBB | 100% | Monthly | DBA | Backup log |
| K-19 | Restore verification | Date of last successful restore rehearsal | TBB | At least quarterly | Quarterly | DBA | Restore record |
| K-20 | User adoption | Active users / licensed or trained users | TBB | ≥ 80% by month 3 | Monthly | Business Owner | Login/usage data |
| K-21 | Training completion | % of in-scope users trained | TBB | 100% before go-live | Once + monthly | Business Owner | Attendance register |
| K-22 | User satisfaction | Post-hypercare survey score | TBB | ≥ 4/5 | At PIR + annually | Business Owner | Survey |
| K-23 | Data quality | % of records with required fields complete | TBB | ≥ 95% | Monthly | Business Owner | PWMS data |
| K-24 | Document linkage | % of records with the expected documents attached | TBB | ≥ 95% | Monthly | Business Owner | Attachment data |

### 3.2 Measurement principles

- **One source per KPI.** Prefer a system query or log over a manual estimate.
- **Define before measuring.** Confirm the baseline and target with the Business
  Owner before the first reading; record any change.
- **Do not game the metric.** A KPI that improves by excluding records is not an
  improvement; the definition must state the population.
- **Protect personal data.** KPI extracts must not include ID numbers or other
  sensitive personal data; use aggregate counts.

---

## 4. Baseline plan

Before or immediately after cutover, the Business Owner records the baseline for
each KPI. Where no historical data exists, the first month becomes the baseline
and the target is expressed as a trend rather than an absolute.

The service went live on **10 December 2026**. The baseline period therefore
starts on that date; relative dates below are measured from the live date.

| Baseline activity | Owner | Due |
| --- | --- | --- |
| Confirm the in-scope instrument population | Business Owner | Cutover + 1 week |
| Count shadow registers and manual lists | Business Owner | Cutover + 1 week |
| Measure current report turnaround and meeting admin time | Business Owner | Cutover + 2 weeks |
| Record the first PWMS data-quality reading | Technical Lead | Cutover + 2 weeks |
| Record service and incident baselines | Operations | Cutover + 4 weeks |
| Confirm KPI targets and definitions | Business Owner | Cutover + 2 weeks |

The baseline is stored with this framework and referenced in the PIR.

---

## 5. Benefits realisation timeline

| Period | Focus | Expected evidence |
| --- | --- | --- |
| **Go-live to week 2** | Stabilise; capture baseline; train stragglers | Incidents, adoption, data quality |
| **Week 3–4** | Hypercare exit; first KPI reading | K-01, K-03, K-04, K-10, K-16, K-21 |
| **Month 2–3** | Embed; retire shadow registers; review access | K-02, K-05, K-06, K-09, K-20 |
| **Month 4–6** | Optimise; measure efficiency | K-11, K-12, K-13 |
| **Month 6–12** | Realise and report; plan next release | K-22, benefits statement, PIR actions |

---

## 6. Dis-benefits and costs

| Dis-benefit / cost | Mitigation |
| --- | --- |
| User learning curve and temporary productivity dip | Induction, training manual, quick reference, floor-walking |
| Dual running during transition | Agree a cut-over date to retire shadow registers; track K-02 |
| Ongoing hosting, support and licensing effort | Include in the service review and budget |
| Data-quality effort to clean legacy records | Assign an owner; measure K-23 |
| Change fatigue | Communicate benefits; involve users in UAT and feedback |
| Dependency on the Technical Lead | Cross-training and documentation (R-16) |

No monetary valuation is asserted. Finance may attach a value to the efficiency
and risk-reduction benefits once the baseline is available.

---

## 7. Reporting

| Report | Audience | Frequency | Content |
| --- | --- | --- | --- |
| Hypercare dashboard | Business + ICT | Daily (first 2 weeks) | Incidents, availability, queue, adoption |
| KPI report | Business Owner + Sponsor | Monthly | KPI table with trend and commentary |
| Service review | ICT + Business | Monthly | SLAs, incidents, changes, capacity |
| Benefits statement | Sponsor + Finance | At PIR and annually | Benefits realised, evidence, valuation (if any) |
| Post-implementation review | Sponsor + Board | 8 weeks after cutover | Benefits, lessons, actions |

---

## 8. Data quality and governance

- Each KPI has a **named owner** and a **defined source**.
- Changes to a definition or target are recorded with a date and reason.
- Extracts are aggregated and de-identified where possible.
- KPI data is retained with the project records.
- If a KPI cannot be measured, it is marked **not measurable** with a reason, not
  estimated.

---

## 9. Post-implementation review

The PIR answers:

1. Which benefits are on track, ahead or behind?
2. What evidence supports each conclusion?
3. What has the service cost to operate?
4. What risks or dis-benefits have materialised?
5. What actions are needed to realise the remaining benefits?
6. What should the next release include?

**PIR owner:** Business Owner
**PIR date:** eight weeks after cutover
**PIR attendees:** Sponsor, Business Owner, ICT Operations, Technical Lead,
Security, Finance (as required)

---

## 10. Sign-off

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Business Owner (benefits) |  |  |  |
| Project Sponsor |  |  |  |
| Finance representative (if valuing benefits) |  |  |  |
