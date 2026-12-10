# PWMS — Communication and Training Plan

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 09 — Communication and Training Plan
**Version:** 1.1
**Date:** 10 December 2026
**Status:** Live — use the live announcement in §5.3
**Owner:** Business Owner, IRPD
**Supported by:** Change / Communications, PWMS Technical Lead
**Classification:** Internal — Official

---

## 1. Purpose

This plan sets out how the project communicates the go-live and trains the people
who will use PWMS. It covers:

- who needs to know what, and when;
- the messages for each audience;
- the cutover communication schedule;
- the training approach, materials and schedule;
- hypercare support and feedback; and
- how success will be evaluated.

The goal is **confident, prepared users** and **no surprises** for stakeholders.

---

## 2. Objectives

1. Ensure every in-scope user knows what PWMS is, why it matters, and what changes
   for them.
2. Ensure every user can perform their role in PWMS before go-live.
3. Give stakeholders a clear, dated cutover plan and a single point of contact.
4. Set expectations for hypercare, support and feedback.
5. Protect adoption by addressing concerns early and visibly.

---

## 3. Stakeholder matrix

| Stakeholder | Interest | Influence | Key concern | Communication |
| --- | --- | --- | --- | --- |
| Business Owner (IRPD) | High | High | Acceptance, benefits, risk | Decision meetings, go/no-go |
| IRPD section staff | High | Medium | “How does this change my work?” | Training, demos, quick reference |
| Committee secretaries | High | Medium | Meetings, agendas, attendance | Targeted training |
| MPs / members | Medium | Medium | Visibility, alerts, access | Briefing, quick reference |
| Committee chairpersons | Medium | Medium | Referrals, status, reports | Briefing |
| ICT Operations | High | High | Hosting, support, monitoring | Handover, runbooks |
| Security / Information Officer | High | High | Security, privacy, risk | Security review, risk acceptance |
| Project Sponsor / Board | High | High | Schedule, risk, benefits | Status reports, go/no-go |
| Partner applications | Medium | Low | API access, tokens | API guides, onboarding |
| Service desk | High | Medium | Support, known errors | Briefing, runbooks |
| Change / Communications | Medium | Medium | Messaging, channels | This plan |

---

## 4. Key messages

### 4.1 For all users

- **What:** PWMS is the single place to manage parliamentary instruments from
  draft to closure.
- **Why:** It makes progress visible, ensures the right people act at the right
  stage, and keeps a complete record.
- **What changes for you:** You will work in PWMS instead of spreadsheets, shared
  drives and email chains; your access follows your role and committee.
- **Support:** Training, a quick reference card and a hypercare help channel are
  available.
- **What we need from you:** Attend training, use PWMS from day one, and report
  issues through the agreed channel.

### 4.2 For managers

- **Visibility:** Dashboards and reports show status, ownership, deadlines and
  overdue work.
- **Accountability:** Every action is audited; access is role-based.
- **Benefits:** Less manual chasing, faster reporting, safer sharing.
- **Ask:** Reinforce use, retire shadow registers, and review access.

### 4.3 For ICT and security

- **Readiness:** The evidence pack, deployment checklist and risk register define
  the controls and the residual risks.
- **Ask:** Complete the deployment, monitoring, backup and handover actions.

### 4.4 For partners

- **Access:** The read-only API is scoped, token-based and rate-limited.
- **Ask:** Register the integration, use the minimum scopes, and rotate secrets.

---

## 5. Cutover communication schedule

| When | Audience | Channel | Message | Owner |
| --- | --- | --- | --- | --- |
| T-10 days | Project Board, Business Owner | Meeting | Go-live plan, conditions, decision timeline | Release Manager |
| T-7 days | All users | Email + intranet | What is changing, training dates, support | Change / Business |
| T-5 days | Service desk, ICT | Briefing | Runbooks, severities, escalation | Technical Lead |
| T-3 days | All users | Email | Final training reminder, cutover window | Change / Business |
| T-2 days | Stakeholders | Email | Configuration and readiness confirmed | Release Manager |
| T-1 day | All users | Email | Maintenance window, what to expect, contact | Change / Business |
| Cutover start | Service desk, ICT | Bridge / chat | Deployment started; updates every 30 minutes | Release Manager |
| Cutover complete | All users | Email + intranet | PWMS is live; how to sign in; support channel | Business Owner |
| Day 1 | Users | Floor-walking / chat | Hands-on help; capture issues | Application support |
| Day 2–5 | Users | Daily email | Known issues, tips, reminders | Change / Business |
| Week 2 | All users | Survey | Early feedback | Business Owner |
| Week 4 | Stakeholders | Report | Hypercare exit, KPI baseline, next steps | Business Owner |

### 5.1 Cutover message template

> **PWMS goes live on [date].**
>
> From [date], parliamentary workflow will be managed in PWMS. You will sign in
> with your normal Parliament account. Your access follows your role and
> committee. Training materials and a quick reference card are available at
> [location]. During the first weeks, the PWMS team will be available at
> [channel] to help. If you cannot sign in or something looks wrong, contact
> [service desk] and quote “PWMS”.

### 5.2 Delay or rollback message template

> **PWMS go-live update.**
>
> The planned go-live on [date] has been [delayed / rolled back] because [reason].
> [What happens next, and when users will hear more]. Your existing arrangements
> remain available in the meantime. We apologise for the disruption and will
> update you on [date/time].

### 5.3 Live announcement (ready to issue)

The service is live. Use the following message for the “cutover complete”
communication once the Business Owner has cleared it for distribution.

> **PWMS is now live.**
>
> The Parliamentary Workflow Management System is now available at
> <https://workflows.parliament.gov.za/>. Please sign in with your normal
> Parliament account; your access follows your role and committee.
>
> Delegation reports, international resolutions, international agreements, bills
> and meeting records are now managed in PWMS. Training materials and the quick
> reference card are available from [location].
>
> During the first four weeks, application support is available at [channel]
> between 07:30 and 17:00, Monday to Friday. If you cannot sign in or something
> looks wrong, contact [service desk] and quote “PWMS”.
>
> Thank you for your patience during the transition.

---

## 6. Training plan

### 6.1 Training approach

- **Role-based**, not feature-based: train people on what they must do.
- **Practice-first**: short demonstration, then hands-on tasks in a training
  environment.
- **Reinforced**: quick reference card, job aids and hypercare floor-walking.
- **Measured**: attendance and a short assessment/exit ticket.

### 6.2 Audiences and modules

| Audience | Modules | Duration | Format |
| --- | --- | --- | --- |
| IRPD section staff | Sign-in; dashboard; create and edit; transitions; referrals; documents; notes; reports; alerts | 90-minute induction + practical | Classroom / hybrid |
| Committee secretaries | Group administration; memberships; meetings/agenda/minutes/attendance | 60–90 minutes | Classroom |
| MPs / members | Sign-in; finding records; alerts; documents; reports | 30–45 minutes | Briefing + quick reference |
| Report users / management | Report builder; filters; exports; sharing | 45 minutes | Demonstration |
| Administrators | Users/groups/roles; workflow definitions; notifications; audit; admin | Half day | Workshop |
| Service desk | Sign-in support; common issues; escalation; runbooks | 60 minutes | Briefing |
| Partner developers | API authentication; scopes; endpoints; errors; rate limits | Self-service | API guides |

The detailed course content is in the [Training Manual](../Training%20Manual.md)
and the [Introductory Lesson Plan](../Introductory%20Lesson%20Plan.md).

### 6.3 Materials

| Material | Use | Location |
| --- | --- | --- |
| Training Manual | Full IRPD course, exercises and assessment | [Training Manual](../Training%20Manual.md) |
| Introductory Lesson Plan | 90-minute induction running order | [Introductory Lesson Plan](../Introductory%20Lesson%20Plan.md) |
| Quick Reference Card | Printable wall card | [Quick Reference Card](../Quick%20Reference%20Card.pdf) |
| User Manual Introduction | Plain-language overview | [User Manual Introduction](../User%20Manual%20Introduction.md) |
| UAT Form | Acceptance scenarios and defect log | [UAT Form](../UAT%20Form.pdf) |
| Bills API User Guide | Partner integration | [Bills API User Guide](../Bills%20API%20User%20Guide.pdf) |
| Users API User Guide | Partner integration | [Users API User Guide](../Users%20API%20User%20Guide.pdf) |

### 6.4 Training schedule

| Session | Date | Audience | Trainer | Venue | Attendance target |
| --- | --- | --- | --- | --- | --- |
| Induction 1 |  | IRPD staff |  |  |  |
| Induction 2 |  | IRPD staff |  |  |  |
| Committee secretaries |  | Secretaries |  |  |  |
| Members’ briefing |  | MPs |  |  |  |
| Report users |  | Management |  |  |  |
| Administrators |  | Admins |  |  |  |
| Service desk |  | Service desk |  |  |  |

**Completion criterion:** 100% of in-scope users have attended or completed the
relevant material before go-live. The attendance register is the evidence
(K-21).

### 6.5 Training environment

- Use a non-production environment with realistic sample data.
- Do **not** use production personal data for training.
- Reset the training data after each cohort if needed.
- Provide a test account with the right role for each exercise.

---

## 7. Hypercare and support communications

| Activity | Frequency | Owner |
| --- | --- | --- |
| Hypercare stand-up | Daily (first 2 weeks) | Application support |
| Known-issues update | Daily (first week), then weekly | Change / Business |
| User drop-in / floor-walking | Daily (first 2 weeks) | Application support |
| Feedback survey | Week 2 and Week 4 | Business Owner |
| Hypercare exit report | Week 4 | Business Owner |

**Support channel:** [service desk / email / chat] — to be confirmed.
**Escalation:** see [Operational Support and Handover Plan §3](./07%20Operational%20Support%20and%20Handover%20Plan.md#3-severity-and-response).

---

## 8. Adoption and feedback

### 8.1 Adoption actions

- Identify **champions** in the IRPD section and committees.
- Retire shadow registers visibly and agree the cut-over date (K-02).
- Share early wins in team meetings.
- Recognise teams that adopt quickly.
- Address concerns through the hypercare channel and close the loop.

### 8.2 Feedback

- Week 2: short pulse survey (ease of use, confidence, blockers).
- Week 4: hypercare survey (satisfaction, support, training).
- PIR: benefits and lessons learned.
- Ongoing: service review feedback.

Feedback is summarised by the Business Owner and acted on; material issues go to
the risk register or the backlog.

---

## 9. Roles and responsibilities

| Role | Responsibility |
| --- | --- |
| Business Owner | Owns the plan and the messages; approves communications |
| Change / Communications | Drafts and sends communications; manages the intranet |
| Technical Lead | Provides accurate technical content; trains administrators |
| IRPD Section Leader | Coordinates attendance and champions |
| ICT Operations | Communicates outages and maintenance |
| Service desk | First-line support and status updates |
| Trainers | Deliver sessions and record attendance |

---

## 10. Evaluation

| Measure | Target | Source |
| --- | --- | --- |
| Training completion | 100% of in-scope users | Attendance register (K-21) |
| Training confidence | ≥ 80% rate themselves confident | Exit ticket / survey |
| Adoption | ≥ 80% active users by month 3 | Usage data (K-20) |
| User satisfaction | ≥ 4/5 at hypercare exit | Survey (K-22) |
| Shadow registers retired | 0 by month 3 | Section audit (K-02) |
| Support volume | Declining trend after week 2 | Service desk |

---

## 11. Sign-off

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Business Owner |  |  |  |
| Change / Communications lead |  |  |  |
| ICT Operations Manager |  |  |  |
| Technical Lead |  |  |  |
