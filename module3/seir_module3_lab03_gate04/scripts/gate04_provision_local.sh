#!/usr/bin/env bash
set -euo pipefail
[[ "${ACK_MONITOR_ROLE:-}" == "yes" ]] || { echo "Set ACK_MONITOR_ROLE=yes to create the read-only login" >&2; exit 2; }
# Run in local classroom sandbox only; role creation requires permission.
docker compose run --rm --no-deps -e MONITOR_PASSWORD="${MONITOR_PASSWORD:?Export MONITOR_PASSWORD from .env}" api python -m monitor.provision
