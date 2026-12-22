#!/usr/bin/env bash
set -euo pipefail
test -f .env || python3 scripts/init.py
docker build -t hms:local .
docker compose up -d
docker compose ps -a
