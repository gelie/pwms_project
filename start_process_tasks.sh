#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/pwms/"
PYTHON_BIN="/opt/pwms/.venv/bin/python"
LOG_DIR="/var/log/pwms/process_tasks"

cd "${APP_DIR}" || exit 1
mkdir -p "${LOG_DIR}"

# Use venv python directly (avoid user-local uv path under SELinux)
exec "${PYTHON_BIN}" manage.py process_tasks
