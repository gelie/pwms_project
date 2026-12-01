#!/usr/bin/env bash
set -euo pipefail

# Simple supervisor for the Django background task worker.
# Mirrors start_process_tasks.sh but restarts the process if it crashes.
# Handles SIGTERM/SIGINT by forwarding the signal to the child process
# before exiting, ensuring a graceful shutdown.

APP_DIR="/opt/pwms/src/pwms"
PYTHON_BIN="/opt/pwms/.venv/bin/python"
LOG_DIR="/var/log/pwms/process_tasks"

cd "${APP_DIR}" || exit 1
mkdir -p "${LOG_DIR}"

# Function to forward termination signals to the running child process
forward_signal() {
    if [[ -n "${CHILD_PID:-}" ]]; then
        kill -TERM "${CHILD_PID}" 2>/dev/null || true
    fi
}

# Forward SIGTERM and SIGINT to the child before exiting the script
trap forward_signal SIGTERM SIGINT

while true; do
    "${PYTHON_BIN}" manage.py process_tasks >> "${LOG_DIR}/process_tasks.log" 2>&1 &
    CHILD_PID=$!
    # Wait for the child to finish; when it exits, the loop will restart it
    wait "${CHILD_PID}"
    EXIT_CODE=$?
    echo "process_tasks exited with ${EXIT_CODE}, restarting in 5s..."
    sleep 5
done
