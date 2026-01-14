#!/usr/bin/env bash
set -e

RM_PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

docker compose run --rm \
  -v "$RM_PROJECT_ROOT:/repo" \
  trivy fs \
  --scanners vuln \
  --severity HIGH,CRITICAL \
  /repo | tee trivy-report.txt
