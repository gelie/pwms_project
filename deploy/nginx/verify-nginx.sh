#!/usr/bin/env bash
#
# PWMS reverse proxy verification
# -------------------------------
# Confirms that the nginx remediation in deploy/nginx/pwms.conf.example is live:
#
#   * Strict-Transport-Security is present (exactly once) with the expected
#     max-age, and does NOT include includeSubDomains/preload on the shared
#     *.parliament.gov.za wildcard.
#   * The nginx version token is no longer disclosed by the Server header.
#   * The edge's X-Forwarded-Proto: https reaches nginx and Django.
#
# The checks are layered so a failure shows which tier is responsible:
#
#   1. loaded nginx config      (needs root: nginx -t / nginx -T)
#   2. public HTTPS endpoint    (through the Parliament edge/ADC)
#   3. public static asset      (proves the /static/ add_header)
#   4. local nginx              (bypasses the edge)
#   5. Django / Gunicorn        (bypasses nginx)
#   6. edge -> nginx proto echo (optional temporary /_echo_proto location)
#
# Exit status: 0 = all executed checks passed, 1 = at least one failed,
#              2 = usage / missing dependency.
#
# Usage:
#   sudo ./deploy/nginx/verify-nginx.sh
#   ./deploy/nginx/verify-nginx.sh --report /tmp/nginx-verify-$(date +%F).txt
#
# Environment overrides (all optional):
#   PUBLIC_URL        public base URL       (default https://workflows.parliament.gov.za)
#   LOCAL_NGINX_URL   nginx base URL        (default http://127.0.0.1)
#   APP_URL           Gunicorn base URL     (default http://127.0.0.1:8000)
#   HOST_HEADER       Host header to send   (default workflows.parliament.gov.za)
#   LOGIN_PATH        path to probe         (default /pwms/login/)
#   STATIC_PATH       explicit static path  (default: discovered from the login page)
#   EXPECTED_MAX_AGE  HSTS max-age          (default 31536000)
#   PROTO_ECHO_PATH   edge proto echo path  (default /_echo_proto)
#   CURL_TIMEOUT      per-request timeout   (default 15 seconds)
#
set -uo pipefail

PUBLIC_URL="${PUBLIC_URL:-https://workflows.parliament.gov.za}"
LOCAL_NGINX_URL="${LOCAL_NGINX_URL:-http://127.0.0.1}"
APP_URL="${APP_URL:-http://127.0.0.1:8000}"
HOST_HEADER="${HOST_HEADER:-workflows.parliament.gov.za}"
LOGIN_PATH="${LOGIN_PATH:-/pwms/login/}"
STATIC_PATH="${STATIC_PATH:-}"
EXPECTED_MAX_AGE="${EXPECTED_MAX_AGE:-31536000}"
PROTO_ECHO_PATH="${PROTO_ECHO_PATH:-/_echo_proto}"
CURL_TIMEOUT="${CURL_TIMEOUT:-15}"
REPORT=""

PASSES=0
FAILURES=0
SKIPS=0

usage() {
  awk 'NR == 1 { next }
       /^#/ { sub(/^# ?/, ""); print; next }
       { exit }' "$0"
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --report)
      [ "$#" -ge 2 ] || { echo "--report needs a path" >&2; exit 2; }
      REPORT="$2"
      shift 2
      ;;
    --report=*)
      REPORT="${1#*=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ -n "$REPORT" ]; then
  rdir=$(dirname "$REPORT")
  if [ ! -d "$rdir" ] || [ ! -w "$rdir" ]; then
    echo "Cannot write report to $REPORT" >&2
    exit 2
  fi
  # Mirror all output to the report file while keeping it on the terminal.
  exec > >(tee "$REPORT") 2>&1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "curl is required but was not found" >&2
  exit 2
fi

# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

pass()  { PASSES=$((PASSES + 1)); printf 'PASS  %s\n' "$*"; }
fail()  { FAILURES=$((FAILURES + 1)); printf 'FAIL  %s\n' "$*"; }
skip()  { SKIPS=$((SKIPS + 1)); printf 'SKIP  %s\n' "$*"; }
info()  { printf '      %s\n' "$*"; }
head_() { printf '\n== %s ==\n' "$*"; }

# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

# Prints the response headers for a URL. Returns curl's exit status.
get_headers() {
  curl -sS --max-time "$CURL_TIMEOUT" -o /dev/null -D - "$@" 2>/dev/null
}

# Prints the numeric status code from a header block.
status_of() {
  printf '%s\n' "$1" | awk 'NR==1 { print $2; exit }'
}

# Prints the value of the first header matching $1 (case-insensitive).
header_value() {
  printf '%s\n' "$2" | awk -v name="$1" '
    {
      line = $0
      sub(/\r$/, "", line)
      colon = index(line, ":")
      if (colon == 0) next
      h = substr(line, 1, colon - 1)
      if (tolower(h) == tolower(name)) {
        v = substr(line, colon + 1)
        sub(/^[[:space:]]+/, "", v)
        print v
        exit
      }
    }'
}

# Prints the number of headers matching $1 (case-insensitive).
header_count() {
  printf '%s\n' "$2" | awk -v name="$1" '
    {
      line = $0
      sub(/\r$/, "", line)
      colon = index(line, ":")
      if (colon == 0) next
      h = substr(line, 1, colon - 1)
      if (tolower(h) == tolower(name)) c++
    }
    END { print c + 0 }'
}

# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------

check_status() {
  local label="$1" headers="$2" expected="$3" code
  code=$(status_of "$headers")
  if [ "$code" = "$expected" ]; then
    pass "$label: HTTP $code"
  else
    fail "$label: expected HTTP $expected, got ${code:-<none>}"
  fi
}

check_hsts() {
  local label="$1" headers="$2" count value
  count=$(header_count "Strict-Transport-Security" "$headers")
  if [ "$count" -eq 0 ]; then
    fail "$label: Strict-Transport-Security is missing"
    return
  fi
  if [ "$count" -gt 1 ]; then
    fail "$label: Strict-Transport-Security appears $count times (expected 1)"
    return
  fi
  value=$(header_value "Strict-Transport-Security" "$headers")
  if ! printf '%s' "$value" | grep -qi "max-age=$EXPECTED_MAX_AGE"; then
    fail "$label: HSTS max-age is not $EXPECTED_MAX_AGE (got: $value)"
    return
  fi
  if printf '%s' "$value" | grep -qiE 'includeSubDomains|preload'; then
    fail "$label: HSTS must not include includeSubDomains/preload on the shared wildcard (got: $value)"
    return
  fi
  pass "$label: HSTS present, exactly once (max-age=$EXPECTED_MAX_AGE)"
}

check_server_token() {
  local label="$1" headers="$2" value
  value=$(header_value "Server" "$headers")
  if [ -z "$value" ]; then
    skip "$label: no Server header returned"
    return
  fi
  if printf '%s' "$value" | grep -qE '[0-9]+\.[0-9]'; then
    fail "$label: Server header discloses a version: $value"
    return
  fi
  pass "$label: Server header has no version token ($value)"
}

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

printf 'PWMS reverse proxy verification\n'
printf 'Date            : %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
printf 'Public URL      : %s%s\n' "$PUBLIC_URL" "$LOGIN_PATH"
printf 'Local nginx     : %s%s\n' "$LOCAL_NGINX_URL" "$LOGIN_PATH"
printf 'Application     : %s%s\n' "$APP_URL" "$LOGIN_PATH"
printf 'Host header     : %s\n' "$HOST_HEADER"
printf 'Expected max-age: %s\n' "$EXPECTED_MAX_AGE"
if command -v git >/dev/null 2>&1 && git rev-parse --git-dir >/dev/null 2>&1; then
  printf 'Commit          : %s\n' "$(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
fi

# ---------------------------------------------------------------------------
# 1. Loaded nginx configuration
# ---------------------------------------------------------------------------

head_ "1. Loaded nginx configuration"

if ! command -v nginx >/dev/null 2>&1; then
  skip "nginx binary not found on this host"
elif [ "$(id -u)" -ne 0 ]; then
  skip "config-level checks need root (re-run with sudo)"
else
  if nginx -t >/dev/null 2>&1; then
    pass "nginx config syntax is valid (nginx -t)"
  else
    fail "nginx -t reports a configuration error"
  fi

  cfg=$(nginx -T 2>/dev/null || true)
  if [ -z "$cfg" ]; then
    fail "could not dump the loaded configuration (nginx -T)"
  else
    if printf '%s' "$cfg" | grep -qE '^[[:space:]]*server_tokens[[:space:]]+off;'; then
      pass "server_tokens off is loaded"
    else
      fail "server_tokens off is not present in the loaded configuration"
    fi

    if printf '%s' "$cfg" | grep -q 'pwms_forwarded_proto'; then
      pass "X-Forwarded-Proto preservation map is loaded"
    else
      fail "pwms_forwarded_proto map is not present in the loaded configuration"
    fi

    hsts_lines=$(printf '%s' "$cfg" | grep -c 'Strict-Transport-Security' || true)
    if [ "${hsts_lines:-0}" -ge 1 ]; then
      pass "HSTS add_header directives are loaded ($hsts_lines line(s))"
    else
      fail "no HSTS add_header directive is present in the loaded configuration"
    fi
  fi
fi

# ---------------------------------------------------------------------------
# 2. Public HTTPS endpoint (through the edge)
# ---------------------------------------------------------------------------

head_ "2. Public endpoint (through the edge)"

if public_headers=$(get_headers "$PUBLIC_URL$LOGIN_PATH"); then
  check_status "Public login" "$public_headers" 200
  check_hsts "Public login" "$public_headers"
  check_server_token "Public login" "$public_headers"

  location=$(header_value "Location" "$public_headers")
  if [ -n "$location" ] && printf '%s' "$location" | grep -qi "$HOST_HEADER"; then
    fail "Public login: unexpected self-referential redirect ($location) — check X-Forwarded-Proto / SECURE_SSL_REDIRECT"
  fi
else
  fail "Public login: request failed (DNS, TLS or edge unreachable)"
fi

# ---------------------------------------------------------------------------
# 3. Public static asset (proves the /static/ add_header)
# ---------------------------------------------------------------------------

head_ "3. Public static asset"

asset="$STATIC_PATH"
if [ -z "$asset" ]; then
  asset=$(curl -sS --max-time "$CURL_TIMEOUT" "$PUBLIC_URL$LOGIN_PATH" 2>/dev/null \
    | grep -oE '/static/[^"?]+' | head -1 || true)
fi

if [ -z "$asset" ]; then
  skip "could not discover a static asset path (set STATIC_PATH to override)"
elif static_headers=$(get_headers "$PUBLIC_URL$asset"); then
  info "asset: $asset"
  check_status "Static asset" "$static_headers" 200
  check_hsts "Static asset" "$static_headers"
  check_server_token "Static asset" "$static_headers"
else
  fail "Static asset request failed: $asset"
fi

# ---------------------------------------------------------------------------
# 4. Local nginx (bypasses the edge)
# ---------------------------------------------------------------------------

head_ "4. Local nginx (edge bypassed)"

if local_headers=$(get_headers "$LOCAL_NGINX_URL$LOGIN_PATH" \
      -H "Host: $HOST_HEADER" -H "X-Forwarded-Proto: https"); then
  check_status "Local nginx" "$local_headers" 200
  check_hsts "Local nginx" "$local_headers"
  check_server_token "Local nginx" "$local_headers"
else
  skip "local nginx not reachable at $LOCAL_NGINX_URL (different host/port?)"
fi

# ---------------------------------------------------------------------------
# 5. Django / Gunicorn directly (bypasses nginx)
# ---------------------------------------------------------------------------

head_ "5. Application (Gunicorn, edge and nginx bypassed)"

if app_headers=$(get_headers "$APP_URL$LOGIN_PATH" \
      -H "Host: $HOST_HEADER" -H "X-Forwarded-Proto: https"); then
  if [ "$(header_count "Strict-Transport-Security" "$app_headers")" -ge 1 ]; then
    pass "Django emits HSTS when X-Forwarded-Proto is https"
  else
    fail "Django did not emit HSTS — check SECURE_PROXY_SSL_HEADER and SECURE_HSTS_SECONDS"
  fi
else
  skip "application not reachable at $APP_URL (different host/port?)"
fi

# ---------------------------------------------------------------------------
# 6. Edge -> nginx X-Forwarded-Proto (optional temporary echo location)
# ---------------------------------------------------------------------------

head_ "6. Edge X-Forwarded-Proto echo"

resp=$(curl -sS --max-time "$CURL_TIMEOUT" -w '\n%{http_code}' \
  "$PUBLIC_URL$PROTO_ECHO_PATH" 2>/dev/null) || resp=""
code=$(printf '%s' "$resp" | tail -n1)
body=$(printf '%s' "$resp" | sed '$d' | tr -d '\r\n')

if [ "$code" = "200" ]; then
  if [ "$body" = "https" ]; then
    pass "edge sends X-Forwarded-Proto: https to nginx"
  else
    fail "edge sends X-Forwarded-Proto: '${body:-<empty>}' (expected 'https')"
  fi
elif [ -z "$code" ]; then
  skip "echo endpoint unreachable at $PUBLIC_URL$PROTO_ECHO_PATH"
else
  skip "echo endpoint not installed (HTTP $code) — add a temporary /_echo_proto location to test the edge header"
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

printf '\nSummary: %d passed, %d failed, %d skipped\n' "$PASSES" "$FAILURES" "$SKIPS"
if [ "$FAILURES" -gt 0 ]; then
  printf 'RESULT: FAIL\n'
  exit 1
fi
printf 'RESULT: PASS\n'
exit 0
