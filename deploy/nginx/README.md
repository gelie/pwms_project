# PWMS — reverse proxy configuration

The host nginx config is not managed by this repository, but
[`pwms.conf.example`](./pwms.conf.example) is the reference configuration for
the production host. It fixes two live-verification findings:

| Finding | Control |
| --- | --- |
| O-01 — HSTS missing | `add_header Strict-Transport-Security ... always`, plus preservation of the edge's `X-Forwarded-Proto` so Django also emits it |
| O-02 — `Server: nginx/1.20.1` | `server_tokens off;` |

## Why the header was missing

TLS terminates at the Parliament edge/ADC. The edge forwards HTTP to nginx, and
the host config used:

```nginx
proxy_set_header X-Forwarded-Proto $scheme;
```

`$scheme` is `http` at that hop, so it overwrote the edge's `https` value.
Django therefore treated the request as insecure and did not send HSTS. The
reference config uses:

```nginx
map $http_x_forwarded_proto $pwms_forwarded_proto {
    default $http_x_forwarded_proto;
    ""      $scheme;
}
...
proxy_set_header X-Forwarded-Proto $pwms_forwarded_proto;
```

## Install

1. Back up the current config:

   ```bash
   sudo cp /etc/nginx/conf.d/pwms.conf /etc/nginx/conf.d/pwms.conf.bak
   ```

2. Copy the reference config and confirm the `server_name`, static/media paths
   and upstream port match the host. The template matches both
   `workflows.parliament.gov.za` and `workflows-dev.parliament.gov.za` because
   the edge may forward either `Host` value:

   ```bash
   sudo cp deploy/nginx/pwms.conf.example /etc/nginx/conf.d/pwms.conf
   sudo nginx -t
   ```

3. Confirm the edge/ADC sends `X-Forwarded-Proto: https` to nginx. If it does
   not, enable that header on the ADC; otherwise Django will still see HTTP and
   will continue to omit its copy of HSTS (the nginx copy still applies).

4. Reload:

   ```bash
   sudo systemctl reload nginx
   ```

## Verify

Run the bundled checker. It asserts each control, isolates the edge, nginx and
application tiers, and returns a non-zero exit status if any executed check
fails. Passing `--report` writes the output to a file for the evidence pack:

```bash
# On the host. Root enables the loaded-config and local-nginx checks.
sudo ./deploy/nginx/verify-nginx.sh --report /tmp/nginx-verify-$(date +%F).txt
```

A successful run ends with:

```text
Summary: 9 passed, 0 failed, 4 skipped
RESULT: PASS
```

A `SKIP` is not a failure: it means that tier was not reachable from where the
script ran (for example, running off-host, or the optional `/_echo_proto`
location not installed). Every `PASS`/`FAIL` line names the tier it refers to.
The script can be pointed at another host or port with the environment
overrides documented in `./deploy/nginx/verify-nginx.sh --help`.

To prove the edge sends `X-Forwarded-Proto: https` to nginx, add a temporary
location to the server block, reload, run the script, then remove it:

```nginx
location = /_echo_proto { return 200 "$http_x_forwarded_proto\n"; }
```

The script expects the echo endpoint to return `https`; otherwise it reports the
observed value or skips when the endpoint is absent.

### Manual spot checks

```bash
# HSTS present (expect exactly one, max-age=31536000, no includeSubDomains)
curl -sS -o /dev/null -D - https://workflows.parliament.gov.za/pwms/login/ \
  | grep -iE '^(HTTP/|strict-transport-security|server:)'

# Version token removed (expect "Server: nginx", not "nginx/1.20.1")
curl -sSI https://workflows.parliament.gov.za/pwms/login/ | grep -i '^server:'

# Local nginx, edge bypassed
curl -sS -o /dev/null -D - \
  -H 'Host: workflows.parliament.gov.za' -H 'X-Forwarded-Proto: https' \
  http://127.0.0.1/pwms/login/ | grep -iE '^(HTTP/|strict-transport-security|server:)'

# Django's own HSTS path, bypassing nginx
curl -sS -o /dev/null -D - \
  -H 'Host: workflows.parliament.gov.za' -H 'X-Forwarded-Proto: https' \
  http://127.0.0.1:8000/pwms/login/ | grep -i strict-transport-security
```

Record the result in the deployment checklist (§8.1.3) and re-issue the live
verification record (Document 10) after the reload.

## Scope and safety

- HSTS is issued **without** `includeSubDomains` or `preload`. `parliament.gov.za`
  is a shared wildcard; extending HSTS to every subdomain requires confirmation
  that all of them are HTTPS-only.
- Keep nginx's `max-age` aligned with `SECURE_HSTS_SECONDS` in
  `/etc/pwms/pwms.env` (default `31536000`).
- If a rollback is needed, restore the `.bak` file and reload nginx.
