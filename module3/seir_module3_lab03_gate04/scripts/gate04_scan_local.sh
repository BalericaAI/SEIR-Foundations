#!/usr/bin/env bash
set -euo pipefail
# Docker Compose reads .env for monitor password interpolation; monitor has no published port.
docker compose --profile monitor run --rm monitor python -m monitor.cli --window-hours "${WINDOW_HOURS:-24}"
