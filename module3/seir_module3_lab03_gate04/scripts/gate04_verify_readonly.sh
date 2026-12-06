#!/usr/bin/env bash
set -euo pipefail
docker compose --profile monitor run --rm monitor python -m monitor.verify_permissions
