# PWMS — Live Service Verification Record

**Project:** Parliamentary Workflow Management System (PWMS)
**Document:** 10 — Live Service Verification Record
**Version:** 1.3
**Date:** 10 December 2026
**Owner:** PWMS Technical Lead
**Classification:** Internal — Official
**Purpose:** Record the observed evidence that PWMS is live in production at
`https://workflows.parliament.gov.za/`, and distinguish what has been verified
externally from what still requires signed internal evidence.

---

## 1. Purpose and status

This document is the **post-deployment proof of live** for PWMS. It records what
was observed on the production service, on the date and at the time stated,
using reproducible commands whose raw output is retained as an evidence
artefact.

It is deliberately limited in what it claims:

- It **proves** that the production URL is reachable, serves the PWMS sign-in
  page, redirects HTTP to HTTPS, presents a valid Parliament TLS certificate, and
  returns the expected security headers.
- It **does not** prove business acceptance, authenticated workflow behaviour,
  background-task execution, restore capability or risk acceptance. Those remain
  documentary conditions owned by named signatories and are listed in
  [§7](#7-condition-status-after-live-verification).

> **Result: the service is live and externally reachable.** Verification was
> performed on **10 December 2026 at 09:33:32 UTC**.

---

## 2. Service identity

| Field | Value |
| --- | --- |
| Service | Parliamentary Workflow Management System (PWMS) |
| Production URL | <https://workflows.parliament.gov.za/> |
| Environment | Production |
| Verified at (UTC) | 2026-12-10T09:33:32Z |
| Verified from | `/opt/pwms` evidence host (unauthenticated probes) |
| Release baseline | commit `c6ea6201c65125fc86470c489da74877b30d92db` (`main`) |
| Application version | `0.1.0` |
| Web tier observed | `nginx/1.20.1` reverse proxy in front of the Django app |
| TLS certificate | DigiCert Global G2; `CN=*.parliament.gov.za` (BCX) |
| Certificate validity | 16 October 2026 to 2 May 2027 |
| CI evidence | GitHub Actions run #202 on `c35294b` — success (earlier: run #197 on `00d39d2`) |
| Verification scope | Availability, transport, TLS, headers, routing, static assets, API docs |
| Out of scope | Credentialed business transactions, worker execution, database restore |

The production hostname resolves to `192.168.2.120`, an RFC 1918 address. This
is consistent with an internal/private DNS path and is recorded as an
observation in [§6](#6-findings-and-observations), not treated as a defect.

---

## 3. Headline results

| Check | Expected | Observed | Result |
| --- | --- | --- | --- |
| HTTPS reachability (login page) | `200` | `200`, 11,689 bytes, `text/html` | **Pass** |
| HTTP to HTTPS redirect | `301`/`302` to `https://` | `301 Moved Permanently` to `https://workflows.parliament.gov.za:443/` | **Pass** |
| Root routing | Redirect to sign-in | `302` to `/pwms/login/?next=/` | **Pass** |
| Sign-in page branding | PWMS login | “PARLIAMENT WORKFLOW MANAGEMENT SYSTEM”, “Sign in” | **Pass** |
| TLS certificate | Valid, trusted, > 30 days | Valid DigiCert wildcard, expires 2 May 2027 | **Pass** |
| `X-Frame-Options` | `DENY` | `DENY` | **Pass** |
| `Content-Security-Policy` | Present | Present, `default-src 'self'`, `frame-ancestors 'none'` | **Pass** |
| `X-Content-Type-Options` | `nosniff` | `nosniff` | **Pass** |
| `Referrer-Policy` | Restrictive | `same-origin` | **Pass** |
| `Cross-Origin-Opener-Policy` | `same-origin` | `same-origin` | **Pass** |
| `Strict-Transport-Security` | Present | **Absent** | **Gap — O-01** |
| Static asset delivery | `200` | `200`, `text/css`, 24,538 bytes | **Pass** |
| Admin sign-in boundary | Redirect to admin login | `302` to `/admin/login/?next=/admin/` | **Pass** |
| API documentation | Loads | `200`, title “PWMS API” | **Pass** |
| HTTP protocol | HTTP/2 preferred | HTTP/1.1 only | Observation — O-03 |
| Response time (login page) | Acceptable | TTFB 0.016 s, total 0.016 s | **Pass** |

**Score:** 14 of 15 transport/security header checks pass; one security header
(HSTS) is absent and is recorded as a remediation item rather than a launch
blocker, because HTTPS redirect and a valid certificate are in place.

---

## 4. Verification method

All probes were unauthenticated and non-destructive. No credentials, tokens or
production data were used. Commands were run from the evidence host on
10 December 2026; the raw capture is retained in
[`evidence/live-verification-2026-12-10.txt`](./evidence/live-verification-2026-12-10.txt).

| Ref | Probe | Command (abbreviated) | Observed |
| --- | --- | --- | --- |
| V-01 | DNS resolution | `getent hosts workflows.parliament.gov.za` | `192.168.2.120` |
| V-02 | HTTP redirect | `curl -D - http://workflows.../` | `301` to `https://...:443/` |
| V-03 | Root route | `curl -D - https://workflows.../` | `302` to `/pwms/login/?next=/` |
| V-04 | Login page | `curl -w '%{http_code}' .../pwms/login/` | `200` |
| V-05 | Response headers | `curl -D - .../pwms/login/` | CSP, DENY, nosniff, COOP, Referrer-Policy |
| V-06 | HSTS | `curl -I .../pwms/login/ \| grep -i strict-transport` | No output — absent |
| V-07 | TLS certificate | `openssl s_client -connect ...:443` | DigiCert wildcard, valid to 2027-05-02 |
| V-08 | Static asset | `curl .../static/admin/css/base.css` | `200`, 24,538 bytes |
| V-09 | Admin boundary | `curl .../admin/` | `302` to admin login |
| V-10 | API docs | `curl .../api/v1/docs` | `200`, `<title>PWMS API</title>` |
| V-11 | HTTP protocol | `curl --http2 -w '%{http_version}'` | `1.1` |
| V-12 | Optional endpoints | `curl .../robots.txt`, `/.well-known/security.txt` | both `404` |
| V-13 | Timing | `curl -w '%{time_*}'` | DNS 0.7 ms, TLS 13 ms, TTFB 16 ms |

---

## 5. Evidence detail

### 5.1 Transport and routing

The service is published at `https://workflows.parliament.gov.za/`. A request to
plain HTTP is redirected with `301 Moved Permanently` to HTTPS. A request to the
root is redirected with `302` to the PWMS sign-in page at
`/pwms/login/?next=/`, so no application content is exposed anonymously.

### 5.2 TLS certificate

| Attribute | Observed |
| --- | --- |
| Issuer | `C=US, O=DigiCert Inc, CN=DigiCert Global G2 TLS RSA SHA256 2020 CA1` |
| Subject | `C=ZA, ST=Gauteng, L=Centurion, O=BCX, CN=*.parliament.gov.za` |
| Valid from | 16 October 2026 |
| Valid to | 2 May 2027 |
| Subject alternative name | `DNS:*.parliament.gov.za` |
| Serial | `0E9DA4492185C44D4F533BE1BD1DAF42` |

The certificate is valid, covers the production hostname and has approximately
20 weeks of remaining validity at verification. Certificate expiry is tracked
under R-19 in the [Risk Register](./05%20Risk%20and%20Issue%20Register.md).

### 5.3 Security headers

| Header | Value | Assessment |
| --- | --- | --- |
| `Content-Security-Policy` | `default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'` (plus scoped typekit/font sources) | Strong; matches the application policy |
| `X-Frame-Options` | `DENY` | Pass |
| `X-Content-Type-Options` | `nosniff` | Pass |
| `Referrer-Policy` | `same-origin` | Pass |
| `Cross-Origin-Opener-Policy` | `same-origin` | Pass |
| `Strict-Transport-Security` | Not present | **Gap O-01 — remediation configured, awaiting proxy reload** |
| `Server` | `nginx/1.20.1` | Version disclosure — O-02, remediation configured |

A `Set-Cookie` for `cookiesession1` was observed with `HttpOnly` and a one-year
expiry. It is issued by the edge/ADC layer, not the Django session cookie; the
Django `sessionid`/`csrftoken` flags cannot be observed until a session is
created, so cookie-flag verification remains part of the authenticated smoke
tests (checklist §9).

### 5.4 Static assets and API documentation

Static assets are served successfully through the proxy (`/static/admin/css/base.css`
returned `200`, `text/css`, 24,538 bytes). The partner API documentation at
`/api/v1/docs` loads and is titled “PWMS API”. Because it is reachable without
authentication, its exposure must be explicitly accepted by the Security Officer
or restricted at the reverse proxy (checklist §9; observation O-04).

---

## 6. Findings and observations

| ID | Severity | Finding | Recommendation | Owner |
| --- | --- | --- | --- | --- |
| O-01 | Medium | `Strict-Transport-Security` is not sent. HTTPS redirect and TLS are in place, but browsers are not instructed to enforce HTTPS on future visits. | Add `Strict-Transport-Security: max-age=31536000` at the reverse proxy and preserve the edge's `X-Forwarded-Proto: https` so Django also emits it. Do not add `includeSubDomains` or `preload` on the shared wildcard yet. **Configured in `deploy/nginx/pwms.conf.example`; deploy and re-verify.** | ICT Operations / Security |
| O-02 | Low | The `Server` header discloses `nginx/1.20.1`. | Set `server_tokens off;` in nginx, or strip the header at the edge. **Configured in `deploy/nginx/pwms.conf.example`; deploy and re-verify.** | ICT Operations |
| O-03 | Low | The service negotiates HTTP/1.1 only. | Enable HTTP/2 at the TLS-terminating proxy if the appliance supports it; not a functional blocker. | ICT Operations |
| O-04 | Medium | `/api/v1/docs` is publicly reachable (`200`) without authentication. | Confirm the exposure is accepted by the Security Officer, or restrict the docs route to the internal network. | Security Officer / ICT |
| O-05 | Info | The hostname resolves to RFC 1918 address `192.168.2.120`. | Confirm the DNS path is the approved internal one and that off-network users reach the service through the intended gateway. | ICT / Network |
| O-06 | Info | The HTTP redirect target includes an explicit `:443` (`https://host:443/`). | Use the canonical `https://host/` form in the redirect; cosmetic only. | ICT Operations |
| O-07 | Low | `robots.txt` and `/.well-known/security.txt` return `404`. | Optional: publish a restrictive `robots.txt` and a `security.txt` contact for vulnerability reports. | Technical Lead |
| O-08 | Info | The Django admin sign-in page is reachable (`302` to `/admin/login/`). | Keep admin restricted to staff and, preferably, to the internal network; confirm at the proxy. | ICT / Security |

No finding above prevents operation of the service. O-01 and O-04 should be
closed or formally accepted during hypercare and recorded in the
[Risk Register](./05%20Risk%20and%20Issue%20Register.md).

> **Remediation status (10 December 2026).** O-01 and O-02 are fixed in the
> repository: [`deploy/nginx/pwms.conf.example`](../../../../deploy/nginx/pwms.conf.example)
> preserves the edge's `X-Forwarded-Proto`, sends HSTS, and sets
> `server_tokens off;`. Django's `SECURE_HSTS_INCLUDE_SUBDOMAINS` and
> `SECURE_HSTS_PRELOAD` now default to `False` because
> `parliament.gov.za` is a shared wildcard. The observations above remain the
> **pre-remediation** result; re-run the probes after the proxy reload and update
> this record. O-04 is unchanged.

---

## 7. Condition status after live verification

This record contributes evidence to the six go-live conditions in the
[Executive Summary §8](./01%20Executive%20Summary.md).
It does not replace the signed records owned by the business and operations.

| Condition | Status after this record | What is still required |
| --- | --- | --- |
| C1 — UAT signed off | **Not evidenced here** | Completed UAT form and results workbook, signed by the Business Owner |
| C2 — Production configuration verified | **Partially evidenced** — production-mode routing, security headers and static delivery observed | Internal `manage.py check --deploy` output and dual-reviewed `/etc/pwms/pwms.env` record |
| C3 — Deployment checklist executed | **Externally evidenced** — service is live and reachable | Signed checklist with internal steps (backup, migration, static collection, service start) |
| C4 — Worker and timer observed | **Not externally observable** | `systemctl status`, `journalctl` and queue evidence from Operations |
| C5 — Restore verified | **Not externally observable** | Database and media restore rehearsal record from the DBA |
| C6 — Residual risks accepted | **Not externally observable** | Signed risk acceptance in the Governance Record |
| — | O-01 HSTS, O-04 API docs | Close or accept during hypercare |

**Interpretation.** The live service is confirmed. The remaining items are
documentary assurance owned by named signatories; they should be annexed to
[Document 06](./06%20Governance%20and%20Sign-off%20Record.md) before the service
is declared formally accepted.

---

## 8. Authenticated smoke tests still to be recorded

The following checklist groups require a signed-in user and therefore cannot be
covered by this external record. Each must be completed by a named tester in
[Document 03 §8](./03%20Deployment%20Checklist.md#8-post-deployment-verification--smoke-tests)
and summarised in Appendix C of that document.

| Checklist group | Covered by this record | Still required |
| --- | --- | --- |
| 8.1 Availability and transport | Yes, except cookie flags and HSTS | Cookie `Secure`/`HttpOnly` check; HSTS remediation (O-01) |
| 8.2 Authentication and access | No | AD sign-in, break-glass sign-in, denial tests |
| 8.3 Core workflow | No | Create, transition, forbidden transition, referral, notes |
| 8.4 Documents, reports, meetings | No | SharePoint attach/version, report exports, calendar import/export, attendance |
| 8.5 Notifications and background work | No | Alert row, email delivery, worker journal, timer, queue health |
| 8.6 API and integrations | Documentation endpoint only | Token issue, scoped call, `403`, `429`, webhook |
| 8.7 Data and audit | No | Register/report presence, timeline, audit log, outbound-email log, cleanup |

---

## 9. Evidence integrity and limitations

| Item | Value |
| --- | --- |
| Raw capture | [`evidence/live-verification-2026-12-10.txt`](./evidence/live-verification-2026-12-10.txt) |
| Raw capture size | 4,596 bytes |
| SHA-256 | `0c6fe663414d71af4004e8432a3d5a2fe4be37ced7dde868591e6ae6931c36b1` |
| CI evidence | [`evidence/ci-run-197-48537528013.txt`](./evidence/ci-run-197-48537528013.txt) — SHA-256 `f76d2213…0c74` |
| Final CI and CodeQL runs | [`evidence/ci-run-202-codeql-32-2026-12-10.txt`](./evidence/ci-run-202-codeql-32-2026-12-10.txt) — SHA-256 `ffcdd5fd…15ba6` |
| Capture window | 2026-12-10T09:33:32Z (single pass) |
| Authentication used | None |
| Data modified | None |
| Reproducibility | The commands in §4 can be re-run at any time; re-running may change timestamps, the edge cookie value and measured latency |

**Limitations.** This is a point-in-time external probe. It proves availability
at the stated time, not continuous availability. It cannot inspect server-side
configuration, logs, database state, background workers or backup integrity.
Those are covered by the internal records named in §7. The security-header
observations reflect the response at the edge; if headers are added or removed
at the proxy, the findings change.

---

## 10. Attestation

I confirm that the observations in this record were collected with the commands
described, that the raw capture is retained unaltered, and that the findings in
§6 are a fair representation of the production service at the stated time.

| Role | Name | Signature | Date |
| --- | --- | --- | --- |
| Verified by — Technical Lead |  |  |  |
| Reviewed by — ICT Operations |  |  |  |
| Reviewed by — Security / Information Officer |  |  |  |
| Accepted by — Business Owner (IRPD) |  |  |  |

---

## Appendix A — Observed response headers

```http
HTTP/1.1 302 Found
Server: nginx/1.20.1
Date: Thu, 10 Dec 2026 09:33:32 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 0
Connection: keep-alive
Location: /pwms/login/?next=/
X-Frame-Options: DENY
Vary: Cookie
Content-Security-Policy: manifest-src 'self'; script-src 'self'; default-src 'self'; frame-ancestors 'none'; style-src 'self' https://use.typekit.net https://p.typekit.net; font-src 'self' data: https://use.typekit.net; base-uri 'self'; script-src-attr 'unsafe-inline'; worker-src 'self'; object-src 'none'; style-src-attr 'unsafe-inline'; form-action 'self'; connect-src 'self'; img-src 'self' data: https://p.typekit.net
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin
Set-Cookie: cookiesession1=678A3E5DAB272425041F61325BDFA6CA;Expires=Fri, 10 Dec 2027 09:33:32 GMT;Path=/;HttpOnly
```

## Appendix B — Verification commands

```bash
# Timestamp and DNS
date -u "+%Y-%m-%dT%H:%M:%SZ"
getent hosts workflows.parliament.gov.za

# Redirect and headers
curl -sS -o /dev/null -D - --max-time 20 http://workflows.parliament.gov.za/
curl -sS -o /dev/null -D - --max-time 20 https://workflows.parliament.gov.za/

# Routes and assets
curl -sS -o /dev/null -w "%{http_code}\n" https://workflows.parliament.gov.za/pwms/login/
curl -sS -o /dev/null -w "%{http_code}\n" https://workflows.parliament.gov.za/static/admin/css/base.css
curl -sS -o /dev/null -w "%{http_code}\n" https://workflows.parliament.gov.za/admin/
curl -sS -o /dev/null -w "%{http_code}\n" https://workflows.parliament.gov.za/api/v1/docs

# TLS certificate
echo -n | openssl s_client -connect workflows.parliament.gov.za:443 \
  -servername workflows.parliament.gov.za 2>/dev/null \
  | openssl x509 -noout -issuer -subject -dates -serial -ext subjectAltName

# HSTS and protocol
curl -sSI --max-time 20 https://workflows.parliament.gov.za/pwms/login/ | grep -i strict-transport
curl -sS -o /dev/null -w "%{http_version}\n" --http2 https://workflows.parliament.gov.za/pwms/login/
```
