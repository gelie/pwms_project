# PWMS — Operational Support and Handover Plan

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 07 — Operational Support and Handover Plan
**Version:** 1.1
**Date:** 10 December 2026
**Status:** Live — hypercare
**Owner:** ICT Operations Manager
**Classification:** Internal — Official
**Applies from:** go-live (cutover) through hypercare and into normal support

---

## 1. Purpose

This plan defines how PWMS is supported after go-live: who does what, how
incidents are handled, how the service is monitored, how backups and restores are
performed, how changes are controlled, and what must be handed over from the
project team to operations.

It is the operational companion to the
[Deployment Checklist](./03%20Deployment%20Checklist.md) and the
[Evidence Report](./02%20Go-Live%20Readiness%20Evidence%20Report.md).

---

## 2. Service model

| Service attribute | Value |
| --- | --- |
| Production URL | <https://workflows.parliament.gov.za/> |
| Service status | **Live** since 10 December 2026 |
| Web tier | nginx reverse proxy (`nginx/1.20.1` observed) in front of Gunicorn |
| TLS | DigiCert wildcard `*.parliament.gov.za`, valid to 2 May 2027 |
| Support mode | Hypercare, then normal support |
| Live verification | [Document 10](./10%20Live%20Service%20Verification%20Record.md) |

| Layer | Responsibility | Examples |
| --- | --- | --- |
| **First line** | Service desk | Log and triage, known-error lookup, password/AD guidance, status updates |
| **Second line** | Application support (Technical Lead / trained officer) | Configuration, workflow definitions, access administration, data correction, report issues |
| **Third line** | Engineering | Code defects, migrations, integrations, security fixes |
| **Platform** | ICT Operations | Host, network, TLS, reverse proxy, PostgreSQL, Redis, backup, monitoring |
| **Business** | IRPD Business Owner / Section Leader | Priorities, UAT, user communication, benefits |

### 2.1 Support hours

| Period | Hours | Coverage |
| --- | --- | --- |
| Hypercare (first 4 weeks) | 07:30–17:00, Monday–Friday | Application support + operations on call |
| Normal support | 08:00–16:30, Monday–Friday | Service desk + second line |
| Outside hours | Best effort | Critical incidents only, per the escalation list |

These are proposed service hours and should be confirmed with the Business Owner
and ICT.

---

## 3. Severity and response

| Severity | Definition | Examples | Response target | Resolution target |
| --- | --- | --- | --- | --- |
| **S1 — Critical** | Service unavailable or a security/data-loss event | Login down for all; data exposed; database corruption | 15 minutes | 4 hours or rollback |
| **S2 — High** | A core function is unavailable with no workaround | Cannot transition records; reports fail; documents fail | 1 hour | 1 business day |
| **S3 — Medium** | A function is degraded or a workaround exists | One export format fails; a filter misbehaves | 4 business hours | 5 business days |
| **S4 — Low** | Cosmetic or minor | Label or layout issue | 1 business day | Next release |

Resolution targets are **proposed** and are not a contractual SLA until approved.
They should be reviewed after the hypercare period.

### 3.1 Escalation path

1. Service desk logs the incident and assigns a severity.
2. S1/S2: notify the Application Support lead and ICT Operations immediately.
3. If the cause is infrastructure, ICT Operations leads; if application, the
   Technical Lead leads.
4. If a rollback is considered, the Release Manager and DBA join.
5. The Business Owner is informed of S1/S2 and any user-visible outage.
6. A security incident follows the Parliament security incident process and
   notifies the Security Officer.

---

## 4. Incident and problem management

### 4.1 Incident record

Every incident records: ID, date/time, reporter, affected users, severity,
symptom, actions, resolution, root cause (if known), and links to logs.

### 4.2 Common incidents and first actions

| Symptom | First checks | Likely cause |
| --- | --- | --- |
| Login page unavailable | `systemctl status pwms.service`; Gunicorn error log; reverse proxy | Service down, proxy/TLS, database |
| Users cannot sign in, but page loads | AD reachability; local fallback; LDAP bind test | Directory outage, bind account, certificate |
| Alerts not arriving | `systemctl status pwms-tasks.service`; worker log; `Notification` rows | Worker stopped, SMTP relay, queue |
| Reports or PDF exports fail | Application log; WeasyPrint system libs; disk space | Missing library, timeout, disk |
| Documents fail to load | Graph token acquisition; SharePoint site membership | Expired secret, permission drift |
| Slow pages | Database connections; slow queries; CPU/memory; Redis | Load, missing index, resource |
| `429` from the API | `ApiUsageLog`; client rate limit | Client over limit |
| Data looks wrong | Audit timeline; transition log; recent changes | User action, configuration, defect |
| Security alert | Access logs; `ApiUsageLog`; admin log; reverse proxy logs | Compromise, misconfiguration |

### 4.3 Problem management

Repeated incidents are promoted to a problem. The Technical Lead owns the root
cause analysis and records it in the project issue log. Fixes follow change
control.

---

## 5. Monitoring and alerting

### 5.1 Minimum monitoring set

| Signal | Method | Alert threshold (proposed) |
| --- | --- | --- |
| Web service active | systemd / probe | Not `active` for 2 minutes |
| Login page HTTP status | HTTPS probe | Non-200 for 3 consecutive checks |
| Error rate | Gunicorn/app log | Repeated `5xx` above the agreed baseline |
| Worker active | systemd / heartbeat | Not `active` for 5 minutes |
| Queue health | `background_task` rows | Pending/locked above the agreed baseline; failed tasks |
| Failed email | `Notification.status = failed` | Any increase; daily digest |
| Database | Connection check, disk, slow queries | Connection failure; disk > 80% |
| Redis | Ping | Unreachable (throttle fails open, but investigate) |
| Disk | Host monitoring | > 80% warning, > 90% critical |
| TLS certificate | Expiry check | < 30 days |
| Backup | Job status | Missed or failed |
| Overdue referrals | `check_referral_deadlines` output | Daily review |

### 5.2 Log locations

| Log | Location |
| --- | --- |
| Application | `/opt/pwms/logs/pwms.log` |
| Gunicorn access | `/var/log/pwms/gunicorn/access.log` |
| Gunicorn error | `/var/log/pwms/gunicorn/error.log` |
| Worker | `/var/log/pwms/process_tasks/process_tasks.log` |
| systemd | `journalctl -u pwms.service`, `-u pwms-tasks.service` |
| Database | PostgreSQL logs (DBA) |
| Reverse proxy | Proxy logs (ICT) |

### 5.3 Log rotation

The repository provides `logrotate/pwms` (daily, 14 copies, compressed). Install
it as `/etc/logrotate.d/pwms` and test with `sudo logrotate -d`.

**Known issue R-08:** the `postrotate` command references
`pwms-web.service` / `pwms-worker.service`, but the units are `pwms.service` /
`pwms-tasks.service`. Because it ends in `|| true`, the mismatch is silent.
Align the names or the command before relying on log reopening.

---

## 6. Backup and restore

### 6.1 Backup scope

| Item | Method | Frequency | Retention |
| --- | --- | --- | --- |
| PostgreSQL database | `pg_dump -Fc` | Daily (proposed) + before every release | Per records policy; at least 30 days |
| Media (`media/`) | Filesystem archive / snapshot | Daily | Per policy |
| Configuration | Secret store | On change | Per policy |
| Static files | Rebuilt from the release | On release | Release artefact |
| Logs | Log rotation + archive | Daily | 14 days local; archive per policy |

### 6.2 Backup checks

- [ ] Backup job completes and reports success.
- [ ] Backup file is non-empty and `pg_restore --list` succeeds.
- [ ] Backup is copied off-host.
- [ ] A restore is rehearsed before go-live and periodically thereafter.
- [ ] Restore time is recorded and compared with the RTO.

### 6.3 Restore procedure

```bash
# Stop services
sudo systemctl stop pwms.service pwms-tasks.service

# Restore the database
pg_restore --clean --if-exists -h <db-host> -U <db-user> -d <db> /path/to/backup.dump

# Restore media if needed
tar -xzf /path/to/media.tar.gz -C /opt/pwms

# Rebuild static files and start
cd /opt/pwms
./.venv/bin/python manage.py collectstatic --noinput
sudo systemctl start pwms.service pwms-tasks.service
```

After a restore, run the smoke tests in the deployment checklist §8 and verify the
audit trail and the most recent records.

### 6.4 Proposed recovery objectives

| Objective | Proposed | Basis |
| --- | --- | --- |
| **RPO** | 24 hours | Daily database backup |
| **RTO** | 4 hours | Restore to a prepared host |

These are proposals. The restore rehearsal measures the actual time; the Business
Owner should confirm the objectives.

---

## 7. Routine maintenance calendar

| Frequency | Task | Owner |
| --- | --- | --- |
| Daily | Check service/worker active; review error log; check failed email; check disk | Operations |
| Daily (hypercare) | Review incidents, queue, overdue referrals, user feedback | Application support |
| Weekly | Review backup success; review API usage and `429`s; review access changes | Operations / Technical Lead |
| Weekly (hypercare) | Triage meeting with the Business Owner | Business + Technical |
| Monthly | Access review (PWMS roles and SharePoint site membership); certificate expiry; patch review | Security / ICT |
| Monthly | Review risk register and KPIs | Business Owner |
| Quarterly | Restore rehearsal; dependency and vulnerability review; key rotation review | DBA / Security |
| Per release | Change control, backup, deployment checklist, smoke tests | Release Manager |
| Annually | Disaster recovery exercise; policy and retention review | ICT / Business |

### 7.1 Credential and key rotation

| Credential | Owner | Rotation trigger |
| --- | --- | --- |
| `SECRET_KEY` | Technical Lead | Suspected exposure; planned change |
| `IDNO_HMAC_KEY` / `IDNO_ENC_KEY` | Technical Lead / Security | Suspected exposure; planned change (requires a data re-key plan) |
| Database password | DBA | Scheduled; staff change |
| LDAP bind password | ICT / Security | Scheduled; staff change |
| Graph client secret | ICT | Before expiry (max 24 months) |
| SMTP credentials | Operations | Scheduled |
| Oracle password | Technical Lead | Scheduled |
| API client secrets | Technical Lead | Scheduled; on partner offboarding |
| TLS certificate | ICT | Before expiry (automate renewal) |

**Do not rotate the identity-number keys casually.** Existing encrypted values
depend on them; a rotation requires a controlled re-encryption plan. Record the
plan and test it in staging first.

---

## 8. Access management

- **PWMS access** is granted through `Role`/`GroupMembership`, not AD groups.
  Joiners, movers and leavers are processed through the membership workflow.
- **Admin access** is restricted to named staff; review quarterly.
- **API clients** are registered per partner with the minimum scopes; rotate
  secrets and revoke unused clients.
- **SharePoint site membership** is curated manually; review it with the PWMS
  group mapping monthly (R-12).
- **Break-glass account** is documented, its use is logged, and the password is
  held in the approved safe; test it periodically.
- **Service account** should be a dedicated non-login account with access only to
  the checkout, `.env`, `logs/` and `media/`.

---

## 9. Runbook index

| Runbook | Location |
| --- | --- |
| Deployment and rollback | [Deployment Checklist](./03%20Deployment%20Checklist.md) |
| Management commands | [Management Commands](../Management%20Commands.md) |
| Background worker and timers | [Management Commands § Background tasks](../Management%20Commands.md#background-tasks-the-queue-worker) |
| Group overhaul / data migration | [Group Overhaul Checklist](../Group%20Overhaul%20Checklist.md) |
| SharePoint sync and attachments | [SharePoint Sync](../SharePoint%20Sync.md) |
| Meetings import/export | [Meetings Import & Export](../Meetings%20Import%20&%20Export.md) |
| API reference | [API Reference](../API%20Reference.md) |
| System design | [System Design](../System%20Design.md) |
| Data model | [Data Model](../Data%20Model.md) |
| Known gaps and roadmap | [Roadmap & Planned Integrations](../Roadmap%20&%20Planned%20Integrations.md) |

---

## 10. Handover checklist

The project team confirms the following before the service moves to normal
support:

### 10.1 Documentation

- [ ] This pack and all runbooks are available to the support team.
- [ ] The architecture, data model and functional design are current.
- [ ] The deployment checklist and rollback procedure have been walked through.
- [ ] The UAT results and known workarounds are recorded.
- [ ] The risk register and residual-risk acceptance are signed.

### 10.2 Access and credentials

- [ ] The service account and permissions are documented.
- [ ] Secret ownership and rotation responsibilities are agreed.
- [ ] Admin and break-glass access are recorded in the approved safe.
- [ ] API client ownership and scopes are recorded.
- [ ] SharePoint site membership ownership is agreed.

### 10.3 Operations

- [ ] Monitoring and alerting are live and tested.
- [ ] Backup and restore have been verified.
- [ ] Log rotation is installed and tested (R-08 fixed).
- [ ] The worker and referral timer are enabled and observed.
- [ ] The incident and escalation process is understood.
- [ ] The hypercare rota is published.

### 10.4 Knowledge transfer

- [ ] At least one second-line officer has been trained on workflow definitions,
  roles, referrals and reporting.
- [ ] The support team has observed a release and a restore rehearsal.
- [ ] Known issues and workarounds have been briefed.
- [ ] The vendor/engineering escalation path is recorded.

### 10.5 Business

- [ ] The Business Owner has signed service acceptance.
- [ ] The benefits baseline is recorded.
- [ ] User training and communications are complete.
- [ ] The hypercare feedback channel is open.

**Handover accepted by:**

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Technical Lead |  |  |  |
| ICT Operations Manager |  |  |  |
| Business Owner |  |  |  |

---

## 11. Service review

| Review | Frequency | Attendees | Output |
| --- | --- | --- | --- |
| Hypercare stand-up | Daily (first 2 weeks) | Application support, Technical Lead, Business | Actions and incidents |
| Hypercare review | Weekly | Business, ICT, Technical, Security | Trend, risks, exit readiness |
| Service review | Monthly | Service owner, ICT, Business | SLAs, incidents, changes, KPIs |
| Post-implementation review | 8 weeks after cutover | Sponsor, Business, ICT, Technical | Benefits, lessons, roadmap |

---

## 12. Known operational limitations

| Limitation | Operational impact | Mitigation |
| --- | --- | --- |
| Single application host | No automatic failover | Maintenance window; tested restore; consider standby |
| No queue dashboard | Failures found by querying rows/logs | Monitor failed tasks; add a dashboard |
| Manual SharePoint site membership | Access drift | Monthly review |
| No automated dependency/secret scanning | Unknown vulnerabilities | Add to CI; periodic manual audit |
| No load test | Capacity unknown | Measure in hypercare |
| LDAP certificate validation relaxed | MITM risk on an untrusted network | Controlled network; prefer LDAPS |
| Migration rollback untested | Restore is the safe path | Pre-release backup; restore rehearsal |
| Coverage not enforced | Regression risk | Add `fail_under` after a trusted baseline |

---

## 13. Service acceptance

I accept the PWMS service into support on the terms of this plan.

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Business Owner |  |  |  |
| ICT Operations Manager |  |  |  |
| Technical Lead |  |  |  |
