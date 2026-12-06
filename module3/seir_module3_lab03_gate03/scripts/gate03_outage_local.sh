#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ "${ACK_LOCAL_OUTAGE:-}" == 'yes' ]] || { echo 'Set ACK_LOCAL_OUTAGE=yes after confirming this is a disposable local Compose database' >&2; exit 1; }
command -v docker >/dev/null
BASE="${BASE:-http://127.0.0.1:8080}"
curl -fsS "$BASE/db/ready" >/dev/null || { echo 'DB was not ready before exercise' >&2; exit 1; }
echo 'Before outage:'
curl -fsS "$BASE/v1/accounts/1001"; echo
restore() { docker compose start db >/dev/null || true; }
trap restore EXIT
docker compose stop db
echo 'PostgreSQL stopped (volume retained); expect HTTP 503 /db/ready.'
observed=0
for _ in 1 2 3 4 5; do
  status="$(curl --max-time 6 -s -o /dev/null -w '%{http_code}' "$BASE/db/ready" || true)"
  if [[ "$status" == 503 ]]; then observed=1; break; fi
  sleep 1
done
[[ "$observed" -eq 1 ]] || { echo 'Did not observe HTTP 503; investigate application restart/health.' >&2; exit 1; }
health="$(curl --max-time 5 -s -o /dev/null -w '%{http_code}' "$BASE/health" || true)"
[[ "$health" == 200 ]] || { echo "API /health unavailable ($health); note this in incident report" >&2; }
echo "During outage: /db/ready = 503, /health = $health"
docker compose start db
for n in $(seq 1 40); do
  if curl --max-time 3 -fsS "$BASE/db/ready" >/dev/null 2>&1; then
    trap - EXIT
    echo 'Postgres restored, /db/ready=200'
    curl -fsS "$BASE/v1/accounts/1001"; echo
    exit 0
  fi
  sleep 2
done
echo 'DB not recovered in test window; restart was attempted by EXIT trap.' >&2
exit 1
