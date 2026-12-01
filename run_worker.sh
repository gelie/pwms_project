#!/usr/bin/env bash
set -euo pipefail

# Simple supervisor for the Django background task worker.
# Mirrors start_process_tasks.sh but restarts the process if it crashes.
# Handles SIGTERM/SIGINT by forwarding the signal to the child process,
# waiting for it to shut down gracefully, and then exiting (no restart).

APP_DIR="/opt/pwms"
PYTHON_BIN="/opt/pwms/.venv/bin/python"
LOG_DIR="/var/log/pwms/process_tasks"
LOG_FILE="${LOG_DIR}/process_tasks.log"
RESTART_DELAY=5

cd "${APP_DIR}" || exit 1
mkdir -p "${LOG_DIR}"

CHILD_PID=""
STOPPING=0

# Forward termination signals to the running child and stop restarting it
forward_signal() {
    STOPPING=1
    if [[ -n "${CHILD_PID}" ]]; then
        kill -TERM "${CHILD_PID}" 2>/dev/null || true
    fi
}

trap forward_signal SIGTERM SIGINT

while (( STOPPING == 0 )); do
    "${PYTHON_BIN}" manage.py process_tasks >> "${LOG_FILE}" 2>&1 &
    CHILD_PID=$!

    # "|| ..." keeps `set -e` from killing this script when the worker crashes
    EXIT_CODE=0
    wait "${CHILD_PID}" || EXIT_CODE=$?

    if (( STOPPING )); then
        # A trapped signal makes the first wait return early;
        # wait again so the child can finish shutting down before we exit
        wait "${CHILD_PID}" 2>/dev/null || true
        break
    fi

    echo "$(date '+%Y-%m-%d %H:%M:%S') process_tasks exited with ${EXIT_CODE}, restarting in ${RESTART_DELAY}s..." >> "${LOG_FILE}"
    sleep "${RESTART_DELAY}"
done
