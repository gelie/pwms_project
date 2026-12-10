# PWMS — Parliamentary Workflow Management System

[![CI](https://github.com/gelie/pwms_project/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gelie/pwms_project/actions/workflows/ci.yml)

PWMS is a Django-based parliamentary workflow management system that models how
legislative instruments (delegation reports, international resolutions,
international agreements and bills today; Motions, Questions planned) move
through Parliament — Drafting → Submission → Committee → Gazetting, etc. —
while enforcing **who** may act at each step.

Every workflow instance shares one schema, one reusable *state machine*, and a
ContentType-linked RBAC layer, and everything that happens to an instrument is
**fully audited** (CRUD history + state-transition events).

> **Status:** live in production (`0.1.0`) at
> <https://workflows.parliament.gov.za/>. The workflow/RBAC/audit core,
> Active Directory sign-in with a local fallback, in-app alerts and an
> append-only outbound-email log (queued alerts and explicit report/record
> shares), SharePoint document attachments (with version history), a
> permission-scoped report builder (preview, exports, per-instrument documents,
> sharing, scheduled delivery), the partner-facing Django-Ninja API
> (scoped app keys with short-lived access/refresh tokens, usage logging and
> per-key throttling) and OpenAPI docs are in place.
> Remaining work is tracked in
> [Roadmap & Planned Integrations](src/pwms/docs/Roadmap%20&%20Planned%20Integrations.md).

---

## At a glance

- **Custom User model** (`pwms.User`) with MP / staff profiles, encrypted ID numbers, group membership.
- **Hierarchical Groups** (`pwms.Group`, MPTT) representing Houses, Committees, Parties, Departments and administrative units.
- **Roles** (`pwms.Role`) with workflow capability flags; **GroupMembership** links users ↔ groups ↔ roles over time.
- **Reusable workflow engine** — `WorkflowType` owns `State`s and `Transition`s; concrete workflow models extend one abstract base and only store `workflow_type` + `current_state`.
- **ContentType-based RBAC** attached per workflow *instance*:
  - `WorkflowGroupAccess` — which House/Committee may access the instance (plus group-level defaults)
  - `WorkflowRolePermission` — instance-level overrides per role
  - `WorkflowStatePermission` — what may be done *in each state*
- **Audit everywhere**
  - `auditlog` records every create / update / delete of a workflow instance (with actor + field diffs).
  - `TransitionLog` records each semantic state transition (who, from → to, comment, IP).
  - `WorkflowEvent` records append-only domain events (documents, referrals, …).
- **Alerts & email** — a `Notification` table that is both the navbar bell and
  the append-only outbound-email log (alerts and explicit report/record shares);
  dispatch is queued through `django-background-tasks`. Who is told is declared
  per workflow type (`NotificationRule`, oversight channel) and scoped to the
  groups an event concerns; every row records *why* the person was told, and
  users can mute what they do not owe an action on.
- **Documents** — SharePoint attachments on every workflow record, with on-demand
  version history and `document-*` events on the audit trail.
- **Meetings (the Events workflow)** — a **colour-coded calendar dashboard**
  (month / week / day views, configurable week start) over a `Meeting` workflow
  instrument for House Plenary, committee, administration and other sitting
  types: agendas, minutes and papers as SharePoint documents, an auditable
  attendance register recorded during or after the sitting, **CSV/XLSX import and
  export**.
- **Reporting** — a permission-scoped report builder over all four registers with
  xlsx / pdf / html / csv exports, per-instrument formal documents, token sharing
  and scheduled delivery.
- **Authentication** — Active Directory (LDAP) sign-in that falls back to the
  local database, so the app boots and signs in without a directory.
- **PWMS API** (Django-Ninja) for registered partner applications, with
  client-id/secret authentication, 60-minute access tokens and rotating
  24-hour refresh tokens, per-resource scopes, usage logs and per-key throttling.
  It exposes read-only **users**, **groups**, **memberships** and **bills**, plus a
  **cross-resource search** endpoint and **OpenAPI / Swagger** docs. The previous
  DRF API under `/api/` has been retired.
- **Admin, background jobs, management commands** for sync (Oracle ERP onto the curated group tree), scraping, notifications and diagram generation.

---

## Project layout

```
pwms_project/                     # repo root — run manage.py from here
├── pyproject.toml / uv.lock      # uv-managed dependencies (distribution: pwms)
├── manage.py                     # Django entry point
├── .env                          # python-decouple config (secrets)
├── logs/                         # runtime logs
└── src/pwms/                     # single top-level package `pwms` (project + app)
    ├── settings.py               # Django settings (pwms.settings)
    ├── root_urls.py              # root URLconf (pwms.root_urls, includes /pwms/)
    ├── asgi.py  wsgi.py
    ├── tasks.py                  # background-task entry points (django-background-tasks)
    ├── templates/                # server-rendered UI (Bootstrap 5 + HTMX) — auto-discovered
    ├── static/                   # CSS / JS / images — auto-discovered
    ├── models/                   # User, Group, Role, workflows, RBAC, SharePoint, notifications, reports
    ├── api/             # Django-Ninja partner API (app keys, scopes, tokens, usage logs)
    ├── notifications/            # alerts, audience rules, email dispatch + outbound log
    ├── reporting/                # report builder, exports, instrument documents, sharing
    ├── membership/               # sync services (e.g. MembershipSyncService)
    ├── services/                 # permission resolver, attachment service
    ├── management/commands/      # sync, notifications, diagrams, ...
    ├── utils/                    # audit helpers, sharepoint client, etc.
    ├── tests*.py                 # unit/integration tests
    └── docs/                     # technical documentation
```

Full annotated tree and responsibilities live in
[System Design.md](src/pwms/docs/System%20Design.md).

---

## Documentation

The self-documentation lives in [`pwms/docs/`](src/pwms/docs/):

| Document | Contents |
| --- | --- |
| [Docs index](src/pwms/docs/README.md) | How the documentation is organised |
| [System Design](src/pwms/docs/System%20Design.md) | Architecture, layers, workflows & RBAC, module map, sequence diagram |
| [Data Model](src/pwms/docs/Data%20Model.md) | Every model, its fields, relations & ERD |
| [Functional Design](src/pwms/docs/Functional%20Design.md) | What the system does, feature-by-feature |
| [Technical Stack](src/pwms/docs/Technical%20Stack.md) | Frameworks, libraries, config, environment |
| [API Reference](src/pwms/docs/API%20Reference.md) | Endpoints, auth, schema/docs URLs |
| [Bills API User Guide](src/pwms/docs/Bills%20API%20User%20Guide.pdf) ([HTML](src/pwms/docs/Bills%20API%20User%20Guide.html), [Markdown](src/pwms/docs/Bills%20API%20User%20Guide.md)) | One-page end-user guide for consuming the Bills API |
| [Users API User Guide](src/pwms/docs/Users%20API%20User%20Guide.pdf) ([HTML](src/pwms/docs/Users%20API%20User%20Guide.html), [Markdown](src/pwms/docs/Users%20API%20User%20Guide.md)) | One-page end-user guide for consuming the Users API |
| [Search Lookups](src/pwms/docs/Search%20Lookups.md) | HTMX search pickers and the country → city cascade |
| [Meetings Import & Export](src/pwms/docs/Meetings%20Import%20%26%20Export.md) | The CSV/XLSX format the Meetings calendar imports and exports |
| [Management Commands](src/pwms/docs/Management%20Commands.md) | Every `manage.py` command and its purpose |
| [Group Overhaul Checklist](src/pwms/docs/Group%20Overhaul%20Checklist.md) | Runbook for moving an existing server onto the seeded group tree and resolver-backed user sync |
| [SharePoint Sync](src/pwms/docs/SharePoint%20Sync.md) | `populate_sites`, the local `Sharepoint*` tables, document attachments and the Events document browser |
| [Roadmap & Planned Integrations](src/pwms/docs/Roadmap%20&%20Planned%20Integrations.md) | Email/notification audit log, SharePoint, exports and what remains |
| [User Manual Introduction](src/pwms/docs/User%20Manual%20Introduction.md) | *Systems Overview* and *The Purpose* in plain language |
| [Introductory Lesson Plan](src/pwms/docs/Introductory%20Lesson%20Plan.md) | The 90-minute induction session for the IRPD section: outcomes, timed running order, tasks, exit ticket |
| [Training Manual](src/pwms/docs/Training%20Manual.md) | The IRPD training course: objectives and outcomes, modules, exercises, assessment |
| [Quick Reference Card](src/pwms/docs/Quick%20Reference%20Card.pdf) | Printable one-page A4 wall card for the section ([HTML source](src/pwms/docs/Quick%20Reference%20Card.html)) |
| [UAT Form](src/pwms/docs/UAT%20Form.pdf) | User acceptance testing form for the IRPD section, with the results workbook ([HTML source](src/pwms/docs/UAT%20Form.html), [workbook](src/pwms/docs/UAT%20Form.xlsx)) |
| [Go-Live Evidence and Management Pack](src/pwms/docs/go-live/README.md) | Executive summary, readiness evidence, deployment checklist, status, risk, governance, support, benefits and communication documents; live service verification with raw capture |
| [Reverse proxy configuration](deploy/nginx/README.md) | nginx reference config, HSTS/proxy-header fix and `server_tokens off` |

---

## Quickstart

Requirements: Python ≥ 3.14 (the release is tested on 3.15.2), [uv](https://docs.astral.sh/uv/), PostgreSQL and
Redis. Redis backs the shared cache used by the PWMS API's per-key
throttling; leave `REDIS_URL` blank to fall back to an in-process cache (fine for
single-process development, not for production).

```bash
# 1. Install dependencies (editable install adds src/ to the Python path)
uv sync

# 2. Configure environment — python-decouple reads .env from the repo root
cat > .env <<'EOF'
SECRET_KEY=change-me
DEBUG=True
PG_DB=PWMS
PG_USERNAME=gelie
PG_PASSWORD=
PG_HOST=localhost
PG_PORT=5432
# Shared cache for external-API throttling. Use redis://host:6379/<db> in
# deployment, or leave blank to fall back to LocMemCache (single process only).
REDIS_URL=redis://127.0.0.1:6379/1
IDNO_HMAC_KEY=change-me-too
# Identity numbers are stored as a keyed digest plus an encrypted value, so both
# keys are required. IDNO_ENC_KEY must be a Fernet key — generate one with:
#   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
IDNO_ENC_KEY=change-me-too
# HSTS. Production TLS terminates at the edge, so the reverse proxy must forward
# X-Forwarded-Proto: https (see deploy/nginx/pwms.conf.example). Do not enable
# includeSubDomains or preload on the shared parliament.gov.za wildcard until
# every host under it is HTTPS-only.
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=False
SECURE_HSTS_PRELOAD=False
# PWMS API: access tokens live 60 minutes, refresh tokens 24 hours; the
# token endpoint is rate-limited per client IP.
EXTERNAL_API_ACCESS_TOKEN_TTL_MINUTES=60
EXTERNAL_API_REFRESH_TOKEN_TTL_MINUTES=1440
EXTERNAL_API_TOKEN_THROTTLE_RATE=20/min
# Default requests/minute for a newly registered API client (per-client override
# is available in the admin).
EXTERNAL_API_DEFAULT_RATE_LIMIT_PER_MINUTE=60
EOF

# 3. Create the schema
python manage.py migrate

# 4. First admin user
python manage.py createsuperuser

# 5. Run (manage.py and everything else live at the repo root)
python manage.py runserver
```

Then open:

- Web app → <http://127.0.0.1:8000/pwms/>
- Admin → <http://127.0.0.1:8000/admin/>
- Swagger UI → <http://127.0.0.1:8000/api/v1/docs>

> **Email is queued.** Alert email and scheduled report shares are delivered by
> `django-background-tasks`, so `python manage.py process_tasks` has to be running
> for anything to go out. Explicit record/report shares send inline. In
> development (`DEBUG=True`), `EMAIL_BACKEND` is the console backend, so messages
> are printed rather than delivered; production defaults to SMTP and can be
> configured with `EMAIL_BACKEND` / `EMAIL_HOST`. For production, see
> [Management Commands § Running the worker under
> systemd](src/pwms/docs/Management%20Commands.md#running-the-worker-under-systemd).

> **Database reset:** the schema can be dropped and recreated safely in
> development, see [System Design](src/pwms/docs/System%20Design.md#database-reset).

---

## Running tests

```bash
make test          # the full CI suite (needs PostgreSQL)
make coverage      # same, under coverage with a report
make lint          # ruff check + format check
make audit         # uv audit --locked (OSV vulnerability scan)
make requirements-check  # fail if requirements.txt is stale
make check         # everything CI runs, in order
```

If you change a dependency, run `make requirements` to regenerate
`requirements.txt` from `uv.lock` before committing.

The equivalent raw command, run from the repo root (`pwms.*` modules are
importable via the editable install):

```bash
.venv/bin/python manage.py test \
  pwms.tests pwms.tests_api pwms.tests_attachments pwms.tests_authentication \
  pwms.tests_bill_folders pwms.tests_detail pwms.tests_detail_actions \
  pwms.tests_executive pwms.tests_meetings pwms.tests_messages \
  pwms.tests_notifications pwms.tests_referral_access pwms.tests_referrals \
  pwms.tests_reports pwms.tests_security_headers pwms.tests_reset_groups \
  pwms.tests_reset_site_members \
  pwms.tests_state_colors pwms.tests_transitions pwms.tests_workflow_share
```

See [Technical Stack](src/pwms/docs/Technical%20Stack.md#testing).

---

## Continuous integration

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and
pull request, in order of cost:

Latest run: **#198 on `0ba52ad` — success** (10 December 2026): lint, migrations
and the full test suite passed, with no annotations. The Node 24 action update
(`checkout@v7.0.1`, `upload-artifact@v7.0.2`, `setup-uv@v10.4.2`) is confirmed.

1. **Lint** — `ruff check` and `ruff format --check`.
2. **Requirements freshness** — regenerate `requirements.txt` from `uv.lock`
   and fail if the committed export differs.
3. **Dependency audit** — `uv audit --locked` against OSV; a known
   vulnerability is a hard failure.
4. **Migrations** — `makemigrations --check --dry-run` (models must not have
   drifted from the migrations) then `migrate` against the service database.
5. **Tests** — the full suite above against a PostgreSQL service, under
   `coverage` (configuration in `pyproject.toml`).

All five are hard gates: `ruff check`, `ruff format --check`,
`makemigrations --check`, the requirements freshness check and the dependency
audit are clean, so any regression fails the build.

`python-ldap` (via `django-auth-ldap`) ships no wheels, so every CI job installs
`libldap2-dev libsasl2-dev python3-dev build-essential` before `uv sync`. The
same packages are needed on any machine that builds the environment from
scratch.

### Pre-commit hooks

```bash
uv run pre-commit install   # then ruff runs on every commit
```

[`.pre-commit-config.yaml`](.pre-commit-config.yaml) mirrors the CI lint job plus
basic hygiene checks (large files, private keys, merge conflicts). Tests are left
to CI, where PostgreSQL is available.

---

## Roadmap

Email & notifications, SharePoint document attachments and reporting (report
builder, exports, per-instrument documents, sharing, scheduled delivery) have
shipped; see
[Roadmap & Planned Integrations](src/pwms/docs/Roadmap%20&%20Planned%20Integrations.md)
for what remains (restoring / pinning document versions).

---

## License & Authors

- Author: **Gavin Elie**
- Project: `pwms-project` (uv-managed, `src` layout)

_Internal parliamentary system — documentation is intentionally developer-facing._
