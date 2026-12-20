#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p evidence
python -m pytest -q tests --junitxml=evidence/b4-junit.xml
python -m b4.report --junit evidence/b4-junit.xml --output evidence/b4-local-evidence.json
printf '%s\n' 'Run docker run --rm seir-b3-opa test /policies -v after building the B3 OPA image.'
