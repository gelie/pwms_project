# PWMS — Deployment Checklist

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 03 — Deployment Checklist
**Version:** 1.4
**Date:** 10 December 2026
**Owner:** PWMS Technical Lead
**Classification:** Internal — Official
**Release baseline:** commit `00d39d2`, application version `0.1.0`
**Execution status:** **Executed** — service live at <https://workflows.parliament.gov.za/>; external verification recorded 10 December 2026 (see [Document 10](./10%20Live%20Service%20Verification%20Record.md) and Appendix F)

---

## 1. How to use this checklist

- Every line is a **control**, not a suggestion. Tick it, initial it and record
  the evidence (command output reference, screenshot or log line).
- **Do not skip a gate.** If a gate cannot be met, stop and escalate to the
  Go/No-Go authority.
- Commands assume:
  - application root: `/opt/pwms`
  - virtual environment: `/opt/pwms/.venv`
  - environment file: `/etc/pwms/pwms.env`
  - logs: `/var/log/pwms`
  - services: `pwms.service` (web) and `pwms-tasks.service` (worker)
  - reverse proxy: nginx or equivalent, TLS-terminating, proxying to
    `127.0.0.1:8000`
- Replace `<host>`, `<db>`, `<user>` and date placeholders with the real values.
- **Never paste secret values into this document.** Record only that a secret was
  verified.

### 1.1 Roles

| Role | Responsibility |
| --- | --- |
| Release Manager | Owns the checklist, the change record and the cutover clock |
| Technical Lead | Confirms the build, configuration and smoke-test results |
| DBA | Backup, migration, restore and data verification |
| Operations / ICT | Host, services, reverse proxy, TLS, monitoring |
| Security Officer | Security verification and risk acceptance |
| Business Owner | Final go/no-go and acceptance |

### 1.2 Decision gates

| Gate | When | Authority | Pass criteria |
| --- | --- | --- | --- |
| G0 — Entry | T-10 days | Release Manager | All pre-conditions in §2 met |
| G1 — Configuration | T-2 days | Technical Lead + Security | §3 complete; `check --deploy` clean |
| G2 — Cutover | T-0 | Go/No-Go authority | §4–§6 complete; backup verified |
| G3 — Service acceptance | T+0 (after smoke tests) | Technical Lead + Business Owner | §7–§9 complete |
| G4 — Hypercare exit | T+4 weeks | Business Owner + Operations | §11 complete; benefits tracking live |

---

## 2. Pre-deployment (T-10 to T-2 days)

### 2.1 Entry conditions

- [ ] UAT signed off: all 10 critical scenarios pass; no open S1/S2 defect; other
      defects have agreed workarounds. **Evidence:** completed
      `UAT Form` and workbook. Initials/date: ______
- [ ] Change record / CAB approval raised for the deployment window.
      Initials/date: ______
- [ ] Deployment window agreed and communicated to stakeholders (see Document 09).
      Initials/date: ______
- [ ] Business Owner has accepted the residual risks in Document 05.
      Initials/date: ______
- [ ] Release baseline commit/tag identified and frozen.
      Baseline: `00d39d2` — verified by: ______
- [ ] A named rollback decision-maker and a named DBA are available for the whole
      window. Names: ______________________

### 2.2 Host and platform prerequisites

- [ ] Linux host with the approved OS baseline and patch level.
- [ ] Python 3.15.2 (the release interpreter) available and recorded:
      `python3 --version` → ____________
- [ ] `uv` installed and able to install from `uv.lock`.
- [ ] Build headers for `python-ldap`:
      `libldap2-dev libsasl2-dev python3-dev build-essential`.
- [ ] WeasyPrint system libraries installed (Cairo/Pango family) for PDF exports.
- [ ] Graphviz installed if workflow diagrams are generated.
- [ ] PostgreSQL reachable; database and role created; connection tested.
- [ ] Redis reachable (recommended; required for exact per-key API throttling).
- [ ] SMTP relay reachable and allowed to send as the configured sender.
- [ ] Active Directory reachable on the required port; bind account works.
- [ ] Microsoft Graph / SharePoint app registration and permissions confirmed.
- [ ] Oracle ERP connectivity confirmed if synchronisation is in scope.
- [ ] SELinux policy installed if the host is enforcing:
      `sudo semodule -i my-systemd.pp` (after review).
- [ ] Directories exist and are writable by the service account:
      `/opt/pwms/logs`, `/opt/pwms/media`, `/var/log/pwms/gunicorn`,
      `/var/log/pwms/process_tasks`.
- [ ] Disk space check: at least the approved headroom for database, media,
      static files and logs. Free space: ______ GB.

### 2.3 Release artefact

- [ ] The release commit is checked out on the target host:
      `git -C /opt/pwms rev-parse HEAD` → `00d39d2...`
- [ ] No uncommitted local changes that affect the release:
      `git -C /opt/pwms status --short` → reviewed by: ______
- [ ] The previous release commit/tag and its artefact are recorded for rollback:
      previous baseline: ______________________
- [ ] `local_pwms.sql`, `backup/*.csv` and any ad-hoc data dumps are removed from
      the release path or moved to an approved secure location.
- [ ] The release artefact does not contain `.env`, secrets, logs, media or
      database dumps.

### 2.4 Quality gates on the release commit

Run from `/opt/pwms`:

- [ ] `./.venv/bin/python manage.py check`
      → expected: `System check identified no issues`
- [ ] `DEBUG=False SECURE_SSL_REDIRECT=True ./.venv/bin/python manage.py check --deploy`
      → expected: `System check identified no issues`
- [ ] `./.venv/bin/python manage.py makemigrations --check --dry-run`
      → expected: `No changes detected`
- [ ] `./.venv/bin/ruff check src/pwms` → expected: `All checks passed!`
- [ ] `./.venv/bin/ruff format --check src/pwms` → expected: files formatted
- [x] Full test suite passes in CI on the release commit (not on the production
      host). CI run: **#202**, <https://github.com/gelie/pwms_project/actions/runs/48563230669>
      — success on `c35294b`, 10 Dec 2026 (earlier confirmation: run #197 on `00d39d2`).
- [x] CodeQL code scanning is green on the release commit. Run: **#32**,
      <https://github.com/gelie/pwms_project/actions/runs/48563230144> — Python,
      JavaScript/TypeScript and Actions analyses success on `c35294b`.
- [ ] Evidence host runs Python 3.15.2 (or a later patch) and `.venv/bin/python -c "import oracledb"` succeeds.
- [ ] No test exclusion: the full 1,227-test suite passes locally; R-07 is closed
      (see Evidence Report §3.3).

Initials/date: ______

---

## 3. Configuration and secrets

The environment file is read by `python-decouple` and by systemd
(`EnvironmentFile=/etc/pwms/pwms.env`). It must be owned by the service account
and readable only by it.

### 3.1 File handling

- [ ] `/etc/pwms/pwms.env` exists and is **not** world-readable:
      `sudo chown <service-user>:<service-group> /etc/pwms/pwms.env`
      `sudo chmod 600 /etc/pwms/pwms.env`
- [ ] The file is stored in the approved secret store / password manager.
- [ ] No secret value is committed to git or copied into this checklist.
- [ ] A configuration backup is stored securely for rollback.

### 3.2 Required settings

Verify each setting is present and correct. Record **verified**, not the value.

| Setting | Required production value / guidance | Verified |
| --- | --- | --- |
| `SERVER` | `PROD` (selects the production CSRF origin and SMTP branch) | ☐ |
| `DEBUG` | `False` | ☐ |
| `SECRET_KEY` | Long random value, unique to production, stored as a secret | ☐ |
| `ALLOWED_HOSTS` | Comma-separated production host(s), e.g. `workflows.parliament.gov.za`; no wildcard | ☐ |
| `SECURE_SSL_REDIRECT` | `True` (or an equivalent proxy redirect, but `True` is preferred) | ☐ |
| `SECURE_HSTS_SECONDS` | `31536000` (default) | ☐ |
| `SESSION_COOKIE_SECURE` | `True` | ☐ |
| `CSRF_COOKIE_SECURE` | `True` | ☐ |
| `PG_DB`, `PG_USERNAME`, `PG_PASSWORD`, `PG_HOST`, `PG_PORT` | Production database; password is a secret | ☐ |
| `REDIS_URL` | `redis://…` (or `rediss://…`) for shared throttling | ☐ |
| `IDNO_HMAC_KEY` | Secret; **not** the development value | ☐ |
| `IDNO_ENC_KEY` | A valid Fernet key; secret; **not** the development value | ☐ |
| `AUTH_LDAP_SERVER_URI`, `AUTH_LDAP_BASE_DN` | Production directory | ☐ |
| `AUTH_LDAP_BIND_DN`, `AUTH_LDAP_BIND_PASSWORD` | Bind account; password is a secret | ☐ |
| `AUTH_LDAP_START_TLS` | Per directory policy (prefer TLS) | ☐ |
| `EMAIL_BACKEND`, `EMAIL_HOST` | Production SMTP backend and relay | ☐ |
| `DEFAULT_FROM_EMAIL` | Approved sender address | ☐ |
| `PWMS_BASE_URL` | Public HTTPS base URL used in email links | ☐ |
| `CLIENT_ID`, `CLIENT_SECRET`, `TENANT_ID` | SharePoint/Graph app registration; secret is sensitive | ☐ |
| `BILL_UPDATE_WEBHOOK_ENABLED` | `True` only if the partner endpoint is ready | ☐ |
| `BILL_UPDATE_ENDPOINT_URL`, `BILL_UPDATE_REJECTION_ENDPOINT_URL` | Partner endpoints | ☐ |
| `BILL_UPDATE_WEBHOOK_TOKEN` | Shared secret | ☐ |
| `EXTERNAL_API_*` | Token TTLs, throttle rate, page size, signing key | ☐ |
| `ORA_USER`, `ORA_PWD`, `ORA_HOST`, `ORA_PORT`, `ORA_SERVICE` | ERP connection if sync is in scope; password is a secret | ☐ |
| `WORKFLOW_*_DRIVE`, `WORKFLOW_*_FOLDER`, `BILL_DRIVE`, `BILL_FOLDER` | SharePoint folders per workflow type | ☐ |
| `MEETING_CALENDAR_WEEK_START` | `monday` (or approved) | ☐ |
| `DIRECTORY_PAGE_SIZE` | Approved page size | ☐ |

Full variable reference: [Appendix A](#appendix-a--environment-variable-matrix).

### 3.3 Configuration verification

- [ ] Print the non-secret effective settings and check them:
      `./.venv/bin/python manage.py shell -c "from django.conf import settings; print(settings.DEBUG, settings.SERVER, settings.ALLOWED_HOSTS, settings.SECURE_SSL_REDIRECT, settings.SESSION_COOKIE_SECURE, settings.CSRF_COOKIE_SECURE)"`
      → expected: `False PROD ['<host>'] True True True`
- [ ] Confirm the Fernet key is valid:
      `./.venv/bin/python -c "from cryptography.fernet import Fernet; Fernet('REPLACE_WITH_KEY')"` (do not paste the real key into shell history; use a secure method).
- [ ] Confirm the database connection:
      `./.venv/bin/python manage.py showmigrations --plan | tail -5`
- [ ] Confirm Redis connectivity from the application host (e.g. `redis-cli -u "$REDIS_URL" ping` via the approved tool; do not expose the URL in logs).
- [ ] Confirm SMTP connectivity (approved relay test).
- [ ] Confirm AD bind/search with a test account.
- [ ] Confirm Graph token acquisition with the approved app registration.

Initials/date: ______

---

## 4. Backup and rollback readiness

### 4.1 Backup before cutover

- [ ] Announce the backup window to users (writes may be paused).
- [ ] Stop the web and worker services to quiesce writes:
      `sudo systemctl stop pwms.service pwms-tasks.service`
- [ ] Database backup (custom format):
      `pg_dump -Fc -h <db-host> -U <db-user> -d <db> -f /var/backups/pwms/pre-go-live-YYYYMMDD.dump`
- [ ] Verify the dump is non-empty and readable:
      `pg_restore --list /var/backups/pwms/pre-go-live-YYYYMMDD.dump | head`
- [ ] Media backup:
      `tar -czf /var/backups/pwms/media-YYYYMMDD.tar.gz -C /opt/pwms media`
- [ ] Static files are rebuilt after deployment, not restored from the old release.
- [ ] Environment/configuration backup stored in the approved secret store.
- [ ] Backup copies are stored off-host in the approved location.
- [ ] Backup checksum recorded: ______________________

### 4.2 Restore rehearsal (condition C5)

- [ ] Restore the dump into a **non-production** database:
      `createdb -h <staging-host> -U <user> pwms_restore_test`
      `pg_restore -h <staging-host> -U <user> -d pwms_restore_test /var/backups/pwms/pre-go-live-YYYYMMDD.dump`
- [ ] Run a smoke query (e.g. count users, workflow instances, notifications) and
      compare with production.
- [ ] Restore the media archive into a staging directory and confirm a sample
      file opens.
- [ ] Record the restore duration: ______ minutes. This informs the RTO.
- [ ] Delete the staging database and media copy after verification.

### 4.3 Rollback readiness

- [ ] Previous release code is available at a recorded commit/tag.
- [ ] The rollback procedure in §11 has been read by the Release Manager, DBA and
      Operations.
- [ ] The rollback decision-maker is named and available.
- [ ] The communication channel for a rollback decision is open.

Initials/date: ______

---

## 5. Change freeze and communications

- [ ] Change freeze applied to the production host for the deployment window.
- [ ] No other deployments, schema changes or infrastructure changes during the
      window.
- [ ] Users notified of the maintenance window and expected downtime.
- [ ] Service desk briefed with the cutover timeline and rollback contact.
- [ ] Status page / internal announcement prepared.
- [ ] Post-deployment communication drafted (see Document 09).

Initials/date: ______

---

## 6. Cutover day — pre-flight

- [ ] Go/No-Go meeting held; decision recorded: ☐ GO ☐ NO-GO
- [ ] All §2 and §3 items complete.
- [ ] All §4 backup and rollback items complete.
- [ ] Release Manager, Technical Lead, DBA, Operations and Security are present
      (or on call).
- [ ] Change record is open and the CAB reference is recorded: ____________
- [ ] Monitoring dashboards / commands are open.
- [ ] The deployment log (timestamped notes) has started.

**Start time:** ______  **Release Manager:** ______________________

---

## 7. Cutover — deployment steps

Execute in order. Record the time and result for each step.

| # | Step | Command / action | Time | Result |
| --- | --- | --- | --- | --- |
| 7.1 | Confirm services stopped | `sudo systemctl status pwms.service pwms-tasks.service` |  |  |
| 7.2 | Update code to the release commit | `git -C /opt/pwms fetch --all && git -C /opt/pwms checkout 00d39d2` |  |  |
| 7.3 | Install dependencies from the lockfile | `cd /opt/pwms && uv sync --frozen` |  |  |
| 7.4 | Run system checks | `./.venv/bin/python manage.py check` |  |  |
| 7.5 | Run deployment checks | `DEBUG=False SECURE_SSL_REDIRECT=True ./.venv/bin/python manage.py check --deploy` |  |  |
| 7.6 | Apply migrations | `./.venv/bin/python manage.py migrate --noinput` |  |  |
| 7.7 | Collect static files | `./.venv/bin/python manage.py collectstatic --noinput` |  |  |
| 7.8 | Fix ownership/permissions | `sudo chown -R <service-user>:<service-group> /opt/pwms/logs /opt/pwms/media /opt/pwms/staticfiles` |  |  |
| 7.9 | Reload systemd | `sudo systemctl daemon-reload` |  |  |
| 7.10 | Start web service | `sudo systemctl start pwms.service` |  |  |
| 7.11 | Start worker service | `sudo systemctl start pwms-tasks.service` |  |  |
| 7.12 | Enable at boot | `sudo systemctl enable pwms.service pwms-tasks.service` |  |  |
| 7.13 | Confirm active state | `sudo systemctl is-active pwms.service pwms-tasks.service` → `active active` |  |  |
| 7.14 | Install or refresh the reverse proxy config | Copy `deploy/nginx/pwms.conf.example` to `/etc/nginx/conf.d/pwms.conf` and replace placeholders |  |  |
| 7.15 | Verify reverse proxy config | `sudo nginx -t` (or the proxy’s equivalent) |  |  |
| 7.16 | Reload reverse proxy | `sudo systemctl reload nginx` |  |  |
| 7.17 | Confirm log files are being written | `tail -20 /var/log/pwms/gunicorn/error.log` |  |  |

**Migration output review:** any error, warning or unexpected no-op? Record:
______________________________________________________________________________

**Rollback trigger reached?** ☐ No — continue ☐ Yes — go to §11

---

## 8. Post-deployment verification — smoke tests

Record the result of each test. A failure is a potential rollback trigger.

### 8.1 Availability and transport

| # | Test | Command / action | Expected | Result |
| --- | --- | --- | --- | --- |
| 8.1.1 | HTTPS reachability | `curl -sS -o /dev/null -w "%{http_code}" https://<host>/pwms/login/` | `200` | **Pass** — `200`, 11,689 bytes (10 Dec 2026 09:33 UTC) |
| 8.1.2 | HTTP redirects to HTTPS | `curl -sSI http://<host>/pwms/login/` | `301` or `302` to `https://` | **Pass** — `301` to `https://workflows.parliament.gov.za:443/` |
| 8.1.3 | HSTS header | `curl -sSI https://<host>/pwms/login/` | `Strict-Transport-Security` present | **Pre-remediation fail (O-01)** — proxy config now sends HSTS; re-verify after §7.14–§7.17 |
| 8.1.4 | CSP header | same | `Content-Security-Policy` present | **Pass** — `default-src 'self'`, `frame-ancestors 'none'` |
| 8.1.5 | Frame denial | same | `X-Frame-Options: DENY` | **Pass** |
| 8.1.6 | MIME sniffing | same | `X-Content-Type-Options: nosniff` | **Pass** |
| 8.1.7 | Static asset | `curl -sS -o /dev/null -w "%{http_code}" https://<host>/static/<asset>` | `200` | **Pass** — `/static/admin/css/base.css` returned `200`, `text/css` |
| 8.1.8 | Admin reachable | `curl -sS -o /dev/null -w "%{http_code}" https://<host>/admin/` | `302` to login (or `200`) | **Pass** — `302` to `/admin/login/?next=/admin/` |

> Rows 8.1.1–8.1.8 were observed externally on 10 December 2026 and are the
> only smoke tests covered by the automated live capture. Tests 8.2–8.7 require a
> signed-in user and must be recorded by named testers below. See
> [Document 10 §8](./10%20Live%20Service%20Verification%20Record.md#8-authenticated-smoke-tests-still-to-be-recorded).

### 8.2 Authentication and access

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.2.1 | Sign in with an AD account | Login succeeds; correct user and groups |  |
| 8.2.2 | Sign in with the local break-glass account | Login succeeds |  |
| 8.2.3 | Wrong password | Rejected; no session |  |
| 8.2.4 | Anonymous access to a protected page | Redirected to login |  |
| 8.2.5 | A user without permission opens a restricted record | Denied (403/redirect), no data leak |  |

### 8.3 Core workflow

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.3.1 | Dashboard loads for a normal user | Figures scoped to the user |  |
| 8.3.2 | Create a test delegation report | Record created in the initial state; audit entry present |  |
| 8.3.3 | Open the record detail | All tabs load; Timeline shows creation |  |
| 8.3.4 | Perform an allowed transition | State advances; `TransitionLog` and audit entry present |  |
| 8.3.5 | Attempt a forbidden transition | Denied; no state change |  |
| 8.3.6 | Raise a referral to a committee | Referral opens; committee access appears |  |
| 8.3.7 | Respond to / withdraw the referral | Status changes; events recorded |  |
| 8.3.8 | Add a note | Note saved; author recorded |  |
| 8.3.9 | Record a manual domain event | Event appears on the Timeline |  |

### 8.4 Documents, reports and meetings

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.4.1 | Browse SharePoint sites from an attachment picker | Sites/documents load |  |
| 8.4.2 | Attach a document to the test record | Attachment row and document event |  |
| 8.4.3 | Open version history | Versions listed; a version downloads |  |
| 8.4.4 | Build a report and preview | Figures match the visible records |  |
| 8.4.5 | Export the report to xlsx, pdf, html and csv | Each file downloads and opens |  |
| 8.4.6 | Create a token share and open the link | Read-only view; no access widening |  |
| 8.4.7 | Open the meetings calendar | Month/week/day views render |  |
| 8.4.8 | Import and export meetings | Round trip succeeds |  |
| 8.4.9 | Record meeting attendance | Register updates and is auditable |  |

### 8.5 Notifications and background work

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.5.1 | Trigger an alert to a test staff user | `Notification` row exists; bell/email as configured |  |
| 8.5.2 | Confirm email delivery | `Notification.status = sent`; relay accepted it |  |
| 8.5.3 | Worker log shows the task | `journalctl -u pwms-tasks.service` shows the task ran |  |
| 8.5.4 | Queue is not stalled | No unexpected pending/locked tasks |  |
| 8.5.5 | Referral timer is scheduled | `systemctl list-timers pwms-referral-check.timer` |  |
| 8.5.6 | Run the referral check manually if needed | `manage.py check_referral_deadlines` completes |  |

### 8.6 API and integrations

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.6.1 | Obtain an API token with a test client | `200` with access and refresh tokens |  |
| 8.6.2 | Call a scoped endpoint | `200` with data; usage log row written |  |
| 8.6.3 | Call without a scope | `403` |  |
| 8.6.4 | Exceed the rate limit | `429` with `Retry-After` |  |
| 8.6.5 | OpenAPI/Swagger docs | `/api/v1/docs` loads |  |
| 8.6.6 | Bill update webhook (if enabled) | A task is queued and posts to the configured endpoint |  |
| 8.6.7 | Oracle sync (if in scope) | A dry-run/small sync completes without unresolved errors |  |

### 8.7 Data and audit verification

| # | Test | Expected | Result |
| --- | --- | --- | --- |
| 8.7.1 | Test record appears in the register and reports | Yes |  |
| 8.7.2 | Timeline shows create, transition, referral, document and note events | Yes |  |
| 8.7.3 | Audit log records the acting user and field changes | Yes |  |
| 8.7.4 | The outbound-email log shows the test message with envelope and status | Yes |  |
| 8.7.5 | Delete/clean up the test data through the approved process | Test data removed or clearly marked |  |

**Overall smoke-test result:** ☐ Pass ☐ Pass with defects (record below) ☐ Fail — rollback

**Defects found:**

| ID | Test | Severity | Description | Action |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |
|  |  |  |  |  |

---

## 9. Security verification

- [ ] `check --deploy` is clean on the production configuration.
- [ ] `DEBUG` is `False` in the running process.
- [ ] `ALLOWED_HOSTS` contains only the approved host(s).
- [ ] TLS certificate is valid, trusted and not expiring within 30 days.
- [ ] HTTP redirects to HTTPS.
- [ ] HSTS, CSP, `X-Frame-Options: DENY` and `nosniff` are present.
      **At live verification (10 Dec 2026), CSP/DENY/nosniff were present but HSTS
      was absent because the proxy overwrote `X-Forwarded-Proto`. The reference
      config in `deploy/nginx/pwms.conf.example` now preserves the edge scheme,
      sets HSTS and disables `server_tokens`; verify after the reload (§8.1.3).**
- [ ] Reverse proxy sends `Strict-Transport-Security` and `Server: nginx`
      without a version string (`curl -sSI https://<host>/pwms/login/`).
- [ ] `SECURE_HSTS_INCLUDE_SUBDOMAINS` and `SECURE_HSTS_PRELOAD` are `False`
      unless the Security Officer has confirmed every `*.parliament.gov.za` host
      is HTTPS-only.
- [ ] `/etc/pwms/pwms.env` sets `SERVER=PROD`. **The live host was observed with
      `SERVER=DEV` on 10 Dec 2026; confirm this is intentional (for example, an
      edge `Host` rewrite) or correct it before formal acceptance, because it
      selects the `CSRF_TRUSTED_ORIGINS` list.**
- [ ] Session and CSRF cookies are `Secure` and `HttpOnly` (CSRF is not
      `HttpOnly` by design, but is `Secure`).
- [ ] `/etc/pwms/pwms.env` is `600` and owned by the service account.
- [ ] No secret is present in the release tree or shell history.
- [ ] `local_pwms.sql`, `backup/*.csv` and ad-hoc dumps are removed or secured.
- [ ] The service account is not a login account; it has only the access it needs.
- [ ] The admin site is not exposed without TLS and is restricted to staff.
- [ ] API docs (`/api/v1/docs`) exposure is accepted by the Security Officer or
      restricted at the proxy.
- [ ] Security Officer has recorded the residual risk acceptance (R-09, R-10,
      R-14).

Initials/date: ______

---

## 10. Monitoring and hypercare entry

- [ ] Service active state monitored (`pwms.service`, `pwms-tasks.service`).
- [ ] HTTP login-page probe configured with an alert threshold.
- [ ] Error-log rate monitored.
- [ ] Disk space monitored (database, media, logs, static).
- [ ] Database connections and slow queries monitored.
- [ ] Redis connectivity monitored.
- [ ] Failed `Notification` count monitored.
- [ ] Pending/locked `background_task` rows monitored.
- [ ] Overdue referral count reviewed daily.
- [ ] Backup job scheduled and verified.
- [ ] Log rotation tested: `sudo logrotate -d /etc/logrotate.d/pwms`.
- [ ] **Resolve the logrotate unit-name mismatch** (R-08): the config references
      `pwms-web.service` / `pwms-worker.service`; align with the installed
      `pwms.service` / `pwms-tasks.service`, or update the postrotate command.
- [ ] Hypercare rota and escalation contacts confirmed.
- [ ] Hypercare log started (date, issue, severity, owner, resolution).

Initials/date: ______

---

## 11. Rollback procedure

### 11.1 Rollback triggers

Roll back if any of the following occurs and cannot be fixed within the agreed
window (default 30 minutes):

- repeated `5xx` errors or the login page is unavailable;
- authentication failure for all users;
- data corruption or a failed/incomplete migration;
- a security incident (exposed secret, unauthorized access, TLS failure);
- a critical business function is unavailable with no workaround;
- the worker cannot process tasks and alerts are materially delayed.

### 11.2 Rollback steps

| # | Step | Command / action | Time | Result |
| --- | --- | --- | --- | --- |
| 11.1 | Announce rollback | Notify stakeholders and the service desk |  |  |
| 11.2 | Stop services | `sudo systemctl stop pwms.service pwms-tasks.service` |  |  |
| 11.3 | Restore the previous code | `git -C /opt/pwms checkout <previous-commit>` |  |  |
| 11.4 | Restore dependencies | `cd /opt/pwms && uv sync --frozen` |  |  |
| 11.5 | Restore the database | `pg_restore --clean --if-exists -h <db-host> -U <db-user> -d <db> /var/backups/pwms/pre-go-live-YYYYMMDD.dump` |  |  |
| 11.6 | Restore media (if changed) | `tar -xzf /var/backups/pwms/media-YYYYMMDD.tar.gz -C /opt/pwms` |  |  |
| 11.7 | Rebuild static files | `./.venv/bin/python manage.py collectstatic --noinput` |  |  |
| 11.8 | Start services | `sudo systemctl start pwms.service pwms-tasks.service` |  |  |
| 11.9 | Verify | Run §8.1 and §8.2 |  |  |
| 11.10 | Preserve evidence | Copy logs and the incident record to the incident folder |  |  |
| 11.11 | Communicate | Advise users and schedule the root-cause review |  |  |

**Migration caveat.** Do not reverse a migration unless the DBA and Technical
Lead confirm it is safe and reversible. The project has no migration
reversibility tests; **restore from the pre-deployment backup is the default
rollback**.

### 11.3 Rollback decision record

| Item | Value |
| --- | --- |
| Trigger |  |
| Decision time |  |
| Decision maker |  |
| Rollback completed at |  |
| Data loss (if any) |  |
| Root-cause owner |  |
| Follow-up date |  |

---

## 12. Post-deployment sign-off

| Role | Name | Signature | Date/time |
| --- | --- | --- | --- |
| Release Manager |  |  |  |
| Technical Lead |  |  |  |
| DBA |  |  |  |
| ICT Operations |  |  |  |
| Security Officer |  |  |  |
| Business Owner |  |  |  |

**Final status:**

☐ Deployed successfully — service accepted
☐ Deployed with defects — accepted with workarounds (attach list)
☐ Rolled back — incident raised

**Release Manager’s summary:**

______________________________________________________________________________

______________________________________________________________________________

---

## Appendix A — Environment variable matrix

This matrix reflects the settings read by `src/pwms/settings.py` and the
management commands. `Secret` means the value must come from the approved secret
store and must not appear in logs or documents.

| Variable | Required | Secret | Production guidance |
| --- | --- | --- | --- |
| `SERVER` | Yes | No | `PROD` |
| `DEBUG` | Yes | No | `False` |
| `SECRET_KEY` | Yes | **Yes** | Long random, unique |
| `ALLOWED_HOSTS` | Yes | No | Approved host(s), comma-separated |
| `SECURE_SSL_REDIRECT` | Recommended | No | `True` |
| `SECURE_HSTS_SECONDS` | Recommended | No | `31536000` (production) |
| `SECURE_HSTS_INCLUDE_SUBDOMAINS` | No | No | `False` on the shared wildcard |
| `SECURE_HSTS_PRELOAD` | No | No | `False` until the domain is eligible |
| `SESSION_COOKIE_SECURE` | Recommended | No | `True` |
| `CSRF_COOKIE_SECURE` | Recommended | No | `True` |
| `PG_DB`, `PG_USERNAME`, `PG_HOST`, `PG_PORT` | Yes | No | Production database |
| `PG_PASSWORD` | Yes | **Yes** | Database password |
| `REDIS_URL` | Recommended | Possibly | `redis://` or `rediss://` |
| `IDNO_HMAC_KEY` | Yes | **Yes** | Unique production key |
| `IDNO_ENC_KEY` | Yes | **Yes** | Valid Fernet key |
| `AUTH_LDAP_SERVER_URI` | If AD | No | Directory URI |
| `AUTH_LDAP_BASE_DN` | If AD | No | Directory base DN |
| `AUTH_LDAP_BIND_DN` | If AD | No | Bind account DN |
| `AUTH_LDAP_BIND_PASSWORD` | If AD | **Yes** | Bind password |
| `AUTH_LDAP_START_TLS` | No | No | Per directory policy |
| `EMAIL_BACKEND` | Yes | No | SMTP backend |
| `EMAIL_HOST` | Yes | No | SMTP relay |
| `DEFAULT_FROM_EMAIL` | Yes | No | Approved sender |
| `PWMS_BASE_URL` | Yes | No | Public HTTPS base URL |
| `CLIENT_ID` | If SharePoint | No | Graph app ID |
| `CLIENT_SECRET` | If SharePoint | **Yes** | Graph secret |
| `TENANT_ID` | If SharePoint | No | Directory tenant |
| `BILL_DRIVE`, `BILL_FOLDER` | If bills | No | SharePoint locations |
| `WORKFLOW_DELEGATION_REPORT_DRIVE` / `_FOLDER` | Optional | No | SharePoint locations |
| `WORKFLOW_INTERNATIONAL_RESOLUTION_DRIVE` / `_FOLDER` | Optional | No | SharePoint locations |
| `WORKFLOW_INTERNATIONAL_AGREEMENT_DRIVE` / `_FOLDER` | Optional | No | SharePoint locations |
| `WORKFLOW_MEETING_DRIVE` / `_FOLDER` | Optional | No | SharePoint locations |
| `EXTERNAL_API_ACCESS_TOKEN_TTL_MINUTES` | No | No | `60` |
| `EXTERNAL_API_REFRESH_TOKEN_TTL_MINUTES` | No | No | `1440` |
| `EXTERNAL_API_TOKEN_THROTTLE_RATE` | No | No | `20/min` |
| `EXTERNAL_API_DEFAULT_RATE_LIMIT_PER_MINUTE` | No | No | `60` |
| `EXTERNAL_API_MAX_PAGE_SIZE` | No | No | `100` |
| `EXTERNAL_API_SIGNING_KEY` | No | **Yes** | Defaults to `SECRET_KEY` |
| `BILL_UPDATE_WEBHOOK_ENABLED` | No | No | `True` only when ready |
| `BILL_UPDATE_ENDPOINT_URL` | If webhook | No | Partner endpoint |
| `BILL_UPDATE_REJECTION_ENDPOINT_URL` | If webhook | No | Partner endpoint |
| `BILL_UPDATE_WEBHOOK_TOKEN` | If webhook | **Yes** | Shared secret |
| `BILL_UPDATE_WEBHOOK_TIMEOUT` | No | No | `10` |
| `ORA_USER`, `ORA_HOST`, `ORA_PORT`, `ORA_SERVICE` | If sync | No | ERP connection |
| `ORA_PWD` | If sync | **Yes** | ERP password |
| `MEETING_CALENDAR_WEEK_START` | No | No | `monday` |
| `DIRECTORY_PAGE_SIZE` | No | No | Approved page size |
| `CACHE_KEY_PREFIX`, `CACHE_TIMEOUT` | No | No | Defaults are suitable |
| `REDIS_SOCKET_TIMEOUT`, `REDIS_CONNECT_TIMEOUT` | No | No | Defaults are suitable |

**Not read by the current application code but present in the local `.env`:**
`SITE_URL`, `EPETITION_BASE_URL`, `X_APP_KEY`, `SMTP_*` (development mail
catcher). Confirm whether they belong to this release; remove obsolete entries to
reduce confusion.

---

## Appendix B — Command reference

```bash
# Work from the application root
cd /opt/pwms

# Quality gates
./.venv/bin/python manage.py check
DEBUG=False SECURE_SSL_REDIRECT=True ./.venv/bin/python manage.py check --deploy
./.venv/bin/python manage.py makemigrations --check --dry-run
./.venv/bin/ruff check src/pwms
./.venv/bin/ruff format --check src/pwms

# Release
uv sync --frozen
./.venv/bin/python manage.py migrate --noinput
./.venv/bin/python manage.py collectstatic --noinput

# Services
sudo systemctl daemon-reload
sudo systemctl enable --now pwms.service pwms-tasks.service
sudo systemctl status pwms.service pwms-tasks.service
journalctl -u pwms.service -n 100 --no-pager
journalctl -u pwms-tasks.service -n 100 --no-pager

# Backup / restore
pg_dump -Fc -h <db-host> -U <db-user> -d <db> -f /var/backups/pwms/pre-go-live-YYYYMMDD.dump
pg_restore --list /var/backups/pwms/pre-go-live-YYYYMMDD.dump | head
pg_restore --clean --if-exists -h <db-host> -U <db-user> -d <db> /var/backups/pwms/pre-go-live-YYYYMMDD.dump
tar -czf /var/backups/pwms/media-YYYYMMDD.tar.gz -C /opt/pwms media

# Operational checks
./.venv/bin/python manage.py check_referral_deadlines
./.venv/bin/python manage.py send_scheduled_report_shares --queue
systemctl list-timers pwms-referral-check.timer
sudo logrotate -d /etc/logrotate.d/pwms
```

---

## Appendix C — Smoke-test evidence sheet

| Test group | Passed | Failed | Blocked | N/A | Tester | Date/time |
| --- | --- | --- | --- | --- | --- | --- |
| 8.1 Availability and transport |  |  |  |  |  |  |
| 8.2 Authentication and access |  |  |  |  |  |  |
| 8.3 Core workflow |  |  |  |  |  |  |
| 8.4 Documents, reports, meetings |  |  |  |  |  |  |
| 8.5 Notifications and background work |  |  |  |  |  |  |
| 8.6 API and integrations |  |  |  |  |  |  |
| 8.7 Data and audit |  |  |  |  |  |  |

Attach: command output, screenshots and log excerpts under the relevant test ID.

---

## Appendix D — Rollback decision matrix

| Situation | Default decision | Notes |
| --- | --- | --- |
| Login page returns `5xx` for > 5 minutes | Roll back | Unless a one-line config fix is proven |
| AD unavailable, local fallback also fails | Fix or roll back | AD outage may be external; fallback should work |
| Migration failed midway | Stop; restore backup | Do not attempt reverse migration without DBA approval |
| Data visible to the wrong group | Roll back immediately | Security incident; preserve logs |
| Worker down but web healthy | Fix worker; no full rollback unless alerts are materially delayed | Worker restart is low-risk |
| Report export fails for one format | Fix forward | Not a full rollback trigger unless business-critical |
| SharePoint unavailable | Fix forward / degrade | Documents are external; record the outage |
| Performance degraded but usable | Monitor; fix forward | Roll back if the cause is the release |

---

## Appendix E — Contacts and escalation

| Role | Name | Phone | Email | Available |
| --- | --- | --- | --- | --- |
| Release Manager |  |  |  |  |
| Technical Lead |  |  |  |  |
| DBA |  |  |  |  |
| ICT Operations |  |  |  |  |
| Security Officer |  |  |  |  |
| Business Owner |  |  |  |  |
| Service Desk |  |  |  |  |
| Reverse proxy / network |  |  |  |  |
| SharePoint / Graph |  |  |  |  |
| Oracle ERP |  |  |  |  |

---

## Appendix F — Live cutover evidence (10 December 2026)

The service was deployed and observed live at
<https://workflows.parliament.gov.za/> on 10 December 2026 at 09:33:32 UTC.
This appendix records the external cutover evidence; the raw capture and full
analysis are in [Document 10](./10%20Live%20Service%20Verification%20Record.md).

### F.1 Observed results

| Check | Observed | Result |
| --- | --- | --- |
| HTTPS sign-in page | `200`, `text/html`, 11,689 bytes | Pass |
| HTTP → HTTPS | `301 Moved Permanently` | Pass |
| Root routing | `302` to `/pwms/login/?next=/` | Pass |
| TLS certificate | DigiCert `*.parliament.gov.za`, valid 16 Oct 2026 – 2 May 2027 | Pass |
| CSP | Present; `default-src 'self'`, `frame-ancestors 'none'` | Pass |
| `X-Frame-Options` | `DENY` | Pass |
| `X-Content-Type-Options` | `nosniff` | Pass |
| `Referrer-Policy` | `same-origin` | Pass |
| `Cross-Origin-Opener-Policy` | `same-origin` | Pass |
| `Strict-Transport-Security` | Absent | **Gap O-01** |
| Static asset | `200`, `text/css`, 24,538 bytes | Pass |
| Admin boundary | `302` to `/admin/login/?next=/admin/` | Pass |
| API docs | `200`, `<title>PWMS API</title>` | Pass |
| Response time | TTFB 0.016 s (single probe) | Pass |

### F.2 Smoke-test evidence sheet (external subset)

| Test group | Passed | Failed | Blocked | N/A | Tester | Date/time |
| --- | --- | --- | --- | --- | --- | --- |
| 8.1 Availability and transport (external rows) | 7 | 1 (HSTS) | 0 | 0 | Automated capture | 2026-12-10 09:33 UTC |
| 8.2 Authentication and access | — | — | — | — | To be recorded |  |
| 8.3 Core workflow | — | — | — | — | To be recorded |  |
| 8.4 Documents, reports, meetings | — | — | — | — | To be recorded |  |
| 8.5 Notifications and background work | — | — | — | — | To be recorded |  |
| 8.6 API and integrations | 1 (docs endpoint) | — | — | — | Automated capture | 2026-12-10 09:33 UTC |
| 8.7 Data and audit | — | — | — | — | To be recorded |  |

### F.3 Findings to close during hypercare

| ID | Finding | Action | Owner |
| --- | --- | --- | --- |
| O-01 | HSTS header absent | Fixed in `deploy/nginx/pwms.conf.example` (preserve `X-Forwarded-Proto`; send HSTS); deploy and re-verify | ICT Operations / Security |
| O-02 | nginx version disclosed | Fixed in `deploy/nginx/pwms.conf.example` (`server_tokens off;`); deploy and re-verify | ICT Operations |
| O-04 | API docs publicly reachable | Restrict at the proxy or accept the exposure | Security Officer / ICT |

### F.4 Sign-off

| Role | Name | Signature | Date/time |
| --- | --- | --- | --- |
| Release Manager |  |  |  |
| Technical Lead (verification) |  |  |  |
| ICT Operations |  |  |  |
| Security Officer |  |  |  |
| Business Owner |  |  |  |

**External cutover result:** ☐ Accepted ☐ Accepted with findings (O-01, O-02, O-04)
☐ Not accepted
